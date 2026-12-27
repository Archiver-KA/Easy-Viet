// Read-only inventory for the planned NVIDIA TTS production pass.
// Counts dialogue groups and individual sentences; emits a manifest with --manifest.
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const docs = fileURLToPath(new URL('.', import.meta.url));
const contentDir = resolve(docs, '../Content');
const hash = value => createHash('sha256').update(value).digest('hex').slice(0, 20);
const normalize = text => text.normalize('NFC').replace(/\r\n?/gu, '\n').trim()
  .replace(/[^\S\n]+/gu, ' ').replace(/ *\n */gu, '\n');

// Split at written sentence stops. All splits remain provisional until voice review;
// initials and abbreviations may need a human-readable segmentation override.
function sentences(text) {
  return normalize(text).split(/\n+|(?<=[.!?…]) +(?=[\p{L}\p{N}“"'‘])|(?<=[.!?…][”"’']) +(?=[\p{Lu}“"‘])/u)
    .map(x => x.trim()).filter(Boolean);
}

const groupMap = new Map(), sentenceMap = new Map();
const interactionTexts = new Set(), interactionSentences = new Set();
const interactionByField = { promptVi: 0, optionTextVi: 0, feedbackVi: 0, sampleResponseVi: 0 };
let interactionSentenceOccurrences = 0;
const nodes = [];
for (const file of readdirSync(contentDir).filter(x => /^node_.*\.json$/.test(x)).sort()) {
  const data = JSON.parse(readFileSync(resolve(contentDir, file), 'utf8'));
  const nodeId = data.node?.id ?? file.replace(/\.json$/, '');
  const n = { node_id: nodeId, sessions: data.sessions?.length ?? 0, slides: 0,
    dialogue_blocks: 0, group_occurrences: 0, sentence_occurrences: 0,
    unique_groups_within_node: 0, unique_sentences_within_node: 0 };
  const nodeGroups = new Set(), nodeSentences = new Set();
  for (const session of data.sessions ?? []) for (const slide of session.slides ?? []) {
    n.slides++;
    const interaction = slide.interaction ?? {};
    const candidateTexts = [
      ['promptVi', interaction.promptVi],
      ...((interaction.options ?? []).map(option => ['optionTextVi', option.textVi])),
      ['feedbackVi', interaction.feedbackVi],
      ['sampleResponseVi', interaction.sampleResponseVi],
    ];
    for (const [field, value] of candidateTexts) {
      if (typeof value !== 'string' || !value.trim()) continue;
      interactionByField[field]++;
      const normalized = normalize(value);
      interactionTexts.add(JSON.stringify([nodeId, normalized]));
      for (const sentence of sentences(normalized)) {
        interactionSentenceOccurrences++;
        interactionSentences.add(JSON.stringify([nodeId, sentence]));
      }
    }
    const turns = (slide.dialogue ?? []).filter(t => typeof t.textVi === 'string' && t.textVi.trim())
      .map(t => ({ speaker_id: t.speakerId, text_vi: normalize(t.textVi) }));
    if (!turns.length) continue;
    n.dialogue_blocks++;
    const parts = turns.flatMap(t => sentences(t.text_vi).map(sentence => ({ speaker_id: t.speaker_id, text_vi: sentence })));
    const source = { node_id: nodeId, session_id: session.id, slide_id: slide.id };
    if (parts.length > 1) {
      // Keep node scope until the voice profile, accent and delivery are assigned.
      const key = JSON.stringify([nodeId, turns]);
      const id = `grp_${hash(key)}`;
      if (!groupMap.has(key)) groupMap.set(key, { id, node_id: nodeId, turns, sentence_count: parts.length, sources: [] });
      groupMap.get(key).sources.push(source);
      n.group_occurrences++;
      nodeGroups.add(id);
    }
    for (const part of parts) {
      const key = JSON.stringify([nodeId, part.speaker_id, part.text_vi]);
      const id = `sent_${hash(key)}`;
      if (!sentenceMap.has(key)) sentenceMap.set(key, { id, node_id: nodeId, ...part, sources: [] });
      sentenceMap.get(key).sources.push(source);
      n.sentence_occurrences++;
      nodeSentences.add(id);
    }
  }
  n.unique_groups_within_node = nodeGroups.size;
  n.unique_sentences_within_node = nodeSentences.size;
  nodes.push(n);
}
const sum = key => nodes.reduce((count, node) => count + node[key], 0);
const totals = { nodes: nodes.length, sessions: sum('sessions'), slides: sum('slides'),
  dialogue_blocks: sum('dialogue_blocks'), group_occurrences: sum('group_occurrences'),
  sentence_occurrences: sum('sentence_occurrences'),
  unique_groups: groupMap.size, unique_sentences: sentenceMap.size,
  proposed_audio_files: groupMap.size + sentenceMap.size };
const scope = 'Only slide.dialogue; interaction prompts, feedback, standalone vocabulary, and visual briefs are excluded.';
const caveat = 'Counts are a production estimate. Verify sentence boundaries and assign NVIDIA voice, region and delivery before final deduplication or synthesis. Multi-speaker groups require per-turn synthesis and assembly.';
const optionalInteractionAudio = { scope: 'Potential spoken interaction prompts, option labels, feedback and sample responses; excludes answer keys and rubrics.',
  occurrences_by_field: interactionByField,
  text_occurrences: Object.values(interactionByField).reduce((a, b) => a + b, 0),
  unique_texts_by_node: interactionTexts.size,
  sentence_occurrences: interactionSentenceOccurrences,
  unique_sentences_by_node: interactionSentences.size };
const report = { scope, caveat, totals, optional_interaction_audio: optionalInteractionAudio, nodes };
if (process.argv.includes('--manifest')) {
  report.manifest = { groups: [...groupMap.values()], sentences: [...sentenceMap.values()] };
}
console.log(JSON.stringify(report, null, 2));
