// Read-only audit of exact vocabulary exposure in authored lesson sessions.
// `node .../32_audit_vocab_exposure.mjs` prints a JSON report; `--markdown` prints a short table.
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const docs = fileURLToPath(new URL('.', import.meta.url));
const contentDir = resolve(docs, '../Content');

function csv(source) {
  const rows = []; let row = [], field = '', quoted = false;
  source = source.replace(/^\uFEFF/, '');
  for (let i = 0; i < source.length; i++) {
    const c = source[i];
    if (quoted) {
      if (c === '"' && source[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && source[i + 1] === '\n') i++;
      row.push(field); rows.push(row); row = []; field = '';
    } else field += c;
  }
  if (field || row.length) { row.push(field); rows.push(row); }
  const headers = rows.shift() ?? [];
  return rows.filter(r => r.some(Boolean)).map(r => Object.fromEntries(headers.map((h, i) => [h, r[i] ?? ''])));
}

function strings(value) {
  if (typeof value === 'string') return [value];
  if (Array.isArray(value)) return value.flatMap(strings);
  if (value && typeof value === 'object') return Object.values(value).flatMap(strings);
  return [];
}

function exactPhrase(text, phrase) {
  if (!phrase) return false;
  const haystack = text.normalize('NFC').toLocaleLowerCase('vi');
  const needle = phrase.normalize('NFC').toLocaleLowerCase('vi');
  let at = haystack.indexOf(needle);
  while (at >= 0) {
    const before = at ? haystack[at - 1] : '';
    const after = haystack[at + needle.length] ?? '';
    if (!/[\p{L}\p{N}_]/u.test(before) && !/[\p{L}\p{N}_]/u.test(after)) return true;
    at = haystack.indexOf(needle, at + 1);
  }
  return false;
}

const catalog = csv(readFileSync(resolve(docs, '27_vocabulary_catalog.csv'), 'utf8'));
const words = new Map(catalog.map(row => [row.vocab_id, row.word_vi]));
const nodes = [];
for (const file of readdirSync(contentDir).filter(f => /^node_.*\.json$/.test(f)).sort()) {
  const node = JSON.parse(readFileSync(resolve(contentDir, file), 'utf8'));
  const sessions = [];
  for (const session of node.sessions ?? []) {
    const slides = session.slides ?? [];
    // This is what the learner reads or answers, excluding titles, visual briefs,
    // teaching notes, status fields, and IDs.
    const practiceText = slides.flatMap(slide => strings([slide.dialogue ?? [], slide.interaction ?? {}])).join(' ');
    // Broader diagnostic: every string-valued field anywhere in a slide JSON.
    // A hit here alone does not establish that a learner encounters the word.
    const anySlideText = strings(slides).join(' ');
    const missingInPractice = [], missingInAnySlide = [];
    for (const vocabId of session.newVocabIds ?? []) {
      const wordVi = words.get(vocabId);
      if (!wordVi) continue;
      const item = { vocab_id: vocabId, word_vi: wordVi };
      if (!exactPhrase(practiceText, wordVi)) missingInPractice.push(item);
      if (!exactPhrase(anySlideText, wordVi)) missingInAnySlide.push(item);
    }
    if (missingInPractice.length || missingInAnySlide.length) {
      sessions.push({ session_id: session.id, new_vocabulary: session.newVocabIds?.length ?? 0,
        missing_in_dialogue_or_interaction: missingInPractice,
        missing_in_any_slide_text: missingInAnySlide });
    }
  }
  nodes.push({ node_id: node.node?.id ?? file.replace(/\.json$/, ''), file,
    new_vocabulary: (node.sessions ?? []).reduce((n, s) => n + (s.newVocabIds?.length ?? 0), 0),
    missing_in_dialogue_or_interaction: sessions.reduce((n, s) => n + s.missing_in_dialogue_or_interaction.length, 0),
    missing_in_any_slide_text: sessions.reduce((n, s) => n + s.missing_in_any_slide_text.length, 0),
    sessions });
}

const totals = { nodes: nodes.length,
  new_vocabulary: nodes.reduce((n, x) => n + x.new_vocabulary, 0),
  nodes_with_missing_dialogue_or_interaction: nodes.filter(x => x.missing_in_dialogue_or_interaction).length,
  nodes_with_missing_any_slide_text: nodes.filter(x => x.missing_in_any_slide_text).length,
  missing_in_dialogue_or_interaction: nodes.reduce((n, x) => n + x.missing_in_dialogue_or_interaction, 0),
  missing_in_any_slide_text: nodes.reduce((n, x) => n + x.missing_in_any_slide_text, 0) };
const report = { method: 'NFC, case-insensitive exact phrase with letter/number boundaries; same planned session only',
  caveat: 'A lexical miss can be an acceptable synonym, paraphrase, variant spelling, or deliberate receptive introduction; review examples before editing. A hit can still be superficial.',
  totals, nodes };
if (process.argv.includes('--markdown')) {
  console.log(`# Vocabulary exposure audit\n\n${totals.missing_in_dialogue_or_interaction}/${totals.new_vocabulary} new terms absent from dialogue/interaction in their planned session; ${totals.missing_in_any_slide_text} absent from every string field in those slides.\n\n| Node | Terms | Missing from dialogue/interaction | Missing from all slide text |\n|---|---:|---:|---:|\n${nodes.filter(x => x.sessions.length).map(x => `| ${x.node_id} | ${x.new_vocabulary} | ${x.missing_in_dialogue_or_interaction} | ${x.missing_in_any_slide_text} |`).join('\n')}`);
} else console.log(JSON.stringify(report, null, 2));
