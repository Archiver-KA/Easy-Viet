// Offline checks for detailed lesson authoring JSON. This validates authoring
// completeness and references; it does not imply the content is runtime-ready.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const contentPath = process.argv[2] ? resolve(process.argv[2]) : resolve(root, 'Content/node_sg_l1_cafe_intro.json');
const fail = (errors, at, message) => errors.push(`${at}: ${message}`);
const isObject = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const nonempty = x => typeof x === 'string' && x.trim().length > 0;

function csv(text) {
  text = text.replace(/^\uFEFF/, ''); const rows = []; let row = [], field = '', quote = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quote) { if (c === '"' && text[i + 1] === '"') { field += '"'; i++; } else if (c === '"') quote = false; else field += c; continue; }
    if (c === '"') { if (field) throw Error('Malformed CSV quote'); quote = true; }
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(field); rows.push(row); row = []; field = ''; }
    else field += c;
  }
  if (quote) throw Error('Unclosed CSV quote');
  if (field || row.length) { row.push(field); rows.push(row); }
  const head = rows.shift();
  if (!head || rows.some(r => r.length !== head.length)) throw Error('Invalid CSV shape');
  return rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
function collectUrls(value, path, errors) {
  if (Array.isArray(value)) return value.forEach((v, i) => collectUrls(v, `${path}[${i}]`, errors));
  if (!isObject(value)) return;
  for (const [key, v] of Object.entries(value)) {
    if (/url|uri/i.test(key) && v != null && v !== '') fail(errors, `${path}.${key}`, 'URL fields must be null/empty in this authoring draft');
    collectUrls(v, `${path}.${key}`, errors);
  }
}

const errors = [], warnings = [];
let content;
try { content = JSON.parse(readFileSync(contentPath, 'utf8')); }
catch (e) { console.error(JSON.stringify({ ok: false, errors: [`Cannot read/parse ${contentPath}: ${e.message}`] }, null, 2)); process.exit(1); }
const nodeId = content?.node?.id;
const matrix = csv(readFileSync(resolve(root, 'Docs/04_MVP_Content_and_Asset_Matrix.csv'), 'utf8'));
const master = csv(readFileSync(resolve(root, 'Docs/07_Master_Curriculum_Nodes_A1_to_C2.csv'), 'utf8'));
const masterById = new Map(master.map(r => [r.node_id, r]));
const cefrRank = new Map(['PRE_A1', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'].map((level, index) => [level, index]));
const phaseRank = new Map(['v1.0', 'v1.1', 'v2.0'].map((phase, index) => [phase, index]));
const catalog = csv(readFileSync(resolve(root, 'Docs/27_vocabulary_catalog.csv'), 'utf8'));
const catalogById = new Map(catalog.map(r => [r.vocab_id, r]));
const syllabus = readFileSync(resolve(root, 'Docs/13b_curriculum_syllabus_full.md'), 'utf8');
const spec = matrix.find(r => r.node_id === nodeId), masterNode = master.find(r => r.node_id === nodeId);
const errorsAt = (path, msg) => fail(errors, path, msg);

if (!isObject(content) || !isObject(content.node) || !Array.isArray(content.sessions)) {
  errorsAt('$', 'expected { node, sessions }');
} else {
  if (!nonempty(nodeId)) errorsAt('node.id', 'required nonempty node ID');
  if (!['draft_unreviewed', 'validated_unreviewed', 'ready_for_review', 'pedagogy_approved', 'production_ready', 'published'].includes(content.status)) errorsAt('status', 'unknown production stage');
  if (!spec || !masterNode) errorsAt('sources', `node missing from curriculum CSVs`);
  if (spec && masterNode) for (const [field, expected] of Object.entries({arcId: masterNode.arc_id, parentId: masterNode.parent_node_id || null, layer: Number(masterNode.layer), cefrLevel: masterNode.cefr_level, accessTier: masterNode.access_tier, passThresholdPct: Number(masterNode.pass_threshold_pct), titleVi: masterNode.title_vi})) {
    if (content.node[field] !== expected) errorsAt(`node.${field}`, `expected ${JSON.stringify(expected)}`);
  }
  if (Number(content.node.plannedSessions) !== Number(spec?.session_count) || Number(content.node.plannedSlides) !== Number(spec?.slide_count) || Number(content.node.plannedNewVocabulary) !== Number(masterNode?.vocab_target_count)) errorsAt('node', 'planned counts must match curriculum matrix/master CSV');
  if (content.sessions.length !== Number(spec?.session_count ?? 0)) errorsAt('sessions', `expected ${spec?.session_count ?? '?'} sessions`);
  const syllabusBlock = syllabus.split(`- **ID:** \`${nodeId}\``)[1]?.split(/\n### /)[0] ?? '';
  const sessionPlan = new Map([...syllabusBlock.matchAll(/^\| (P\d{3}) \|.*\| (\d+) \|$/gm)].map(m => [m[1], Number(m[2])]));
  const sessionThemes = new Map([...syllabusBlock.matchAll(/^\| (P\d{3}) \| ([^|]+) \|.*\| \d+ \|$/gm)].map(m => [m[1], m[2].trim()]));
  const expectedIds = [...sessionPlan.keys()];
  if (content.sessions.map(s => s?.id).join(',') !== expectedIds.join(',')) errorsAt('sessions', 'session order must match syllabus P### order');
  const catalogRows = catalog.filter(r => r.introduced_in_node_id === nodeId);
  const byId = new Map(catalogRows.map(r => [r.vocab_id, r]));
  const sessionOrder = new Map(expectedIds.map((id, i) => [id, i]));
  const vocabOrder = new Map(catalogRows.map(r => [r.vocab_id, sessionOrder.get(r.session_plan_id.split('/').at(-1))]));
  const seenSessionIds = new Set(), seenSlideIds = new Set(), introduced = new Set();
  let slideCount = 0;
  for (const [si, session] of content.sessions.entries()) {
    const p = `sessions[${si}]`;
    if (!isObject(session)) { errorsAt(p, 'must be an object'); continue; }
    if (!/^P\d{3}$/.test(session.id ?? '') || !sessionPlan.has(session.id)) errorsAt(`${p}.id`, 'must reference a planned P### session');
    if (sessionThemes.has(session.id) && session.theme?.trim() !== sessionThemes.get(session.id)) errorsAt(`${p}.theme`, `expected syllabus theme ${JSON.stringify(sessionThemes.get(session.id))}`);
    if (seenSessionIds.has(session.id)) errorsAt(`${p}.id`, 'duplicate session ID'); seenSessionIds.add(session.id);
    if (session.planId !== `${nodeId}/${session.id}`) errorsAt(`${p}.planId`, `must equal ${nodeId}/${session.id}`);
    if (!Array.isArray(session.slides) || session.slides.length !== 6) errorsAt(`${p}.slides`, 'expected exactly 6 slides');
    if (Array.isArray(session.slides)) for (const [index, slide] of session.slides.entries()) {
      const finalSlide = si === content.sessions.length - 1 && index === session.slides.length - 1;
      if (finalSlide && slide?.type !== 'SummaryScoreSlide') errorsAt(`${p}.slides[${index}].type`, 'final node slide must be SummaryScoreSlide');
      if (!finalSlide && slide?.type === 'SummaryScoreSlide') errorsAt(`${p}.slides[${index}].type`, 'SummaryScoreSlide is only for the final node slide');
    }
    if (!Array.isArray(session.newVocabIds)) errorsAt(`${p}.newVocabIds`, 'must be an array');
    const newIds = Array.isArray(session.newVocabIds) ? session.newVocabIds : [];
    if (newIds.length !== sessionPlan.get(session.id)) errorsAt(`${p}.newVocabIds`, `expected ${sessionPlan.get(session.id) ?? '?'} IDs from syllabus`);
    const localNew = new Set();
    for (const id of newIds) {
      if (localNew.has(id)) errorsAt(`${p}.newVocabIds`, `duplicate ${id}`); localNew.add(id);
      if (introduced.has(id)) errorsAt(`${p}.newVocabIds`, `${id} introduced more than once`); introduced.add(id);
      const row = byId.get(id);
      if (!row) errorsAt(`${p}.newVocabIds`, `${id} is not cataloged for ${nodeId}`);
      else if (row.session_plan_id !== `${nodeId}/${session.id}`) errorsAt(`${p}.newVocabIds`, `${id} catalog session is ${row.session_plan_id}`);
    }
    if (Array.isArray(session.slides)) for (const [li, slide] of session.slides.entries()) {
      slideCount++; const q = `${p}.slides[${li}]`;
      if (!isObject(slide)) { errorsAt(q, 'must be an object'); continue; }
      if (!nonempty(slide.id)) errorsAt(`${q}.id`, 'required');
      else if (seenSlideIds.has(slide.id)) errorsAt(`${q}.id`, 'duplicate slide ID'); else seenSlideIds.add(slide.id);
      if (!['IntroSceneSlide', 'ToneVisualizerSlide', 'PronounMapSlide', 'SentenceBuilderSlide', 'SummaryScoreSlide'].includes(slide.type)) errorsAt(`${q}.type`, 'unknown slide type');
      if (!nonempty(slide.titleVi) || !nonempty(slide.learningOutcome)) errorsAt(q, 'titleVi and learningOutcome are required');
      if (!isObject(slide.visual)) errorsAt(`${q}.visual`, 'required object');
      else {
        if (!nonempty(slide.visual.description)) errorsAt(`${q}.visual.description`, 'required authoring description');
        if (!Array.isArray(slide.visual.characters) || !slide.visual.characters.length) errorsAt(`${q}.visual.characters`, 'expected character references');
        if (slide.visual.sceneAssetId && !/^[a-z0-9_]+$/.test(slide.visual.sceneAssetId)) errorsAt(`${q}.visual.sceneAssetId`, 'expected an asset ID, not a URL');
      }
      if (!Array.isArray(slide.dialogue)) errorsAt(`${q}.dialogue`, 'expected dialogue utterance array');
      else for (const [di, utterance] of slide.dialogue.entries()) {
        const chars = Array.isArray(slide.visual?.characters) ? slide.visual.characters.map(c => typeof c === 'string' ? c : c?.id) : [];
        if (!isObject(utterance) || !nonempty(utterance.speakerId) || !nonempty(utterance.textVi)) errorsAt(`${q}.dialogue[${di}]`, 'each utterance needs speakerId and textVi');
        else if (!chars.includes(utterance.speakerId)) errorsAt(`${q}.dialogue[${di}].speakerId`, 'speaker must reference a visual character ID');
        else {
          const text = ` ${utterance.textVi.normalize('NFC').toLocaleLowerCase('vi').replace(/[^\p{L}\p{N}]+/gu, ' ').trim()} `;
          for (const row of catalogRows) if ((vocabOrder.get(row.vocab_id) ?? 0) > (sessionOrder.get(session.id) ?? 0)) {
            const word = ` ${row.word_vi.normalize('NFC').toLocaleLowerCase('vi').replace(/[^\p{L}\p{N}]+/gu, ' ').trim()} `;
            if (word.trim() && text.includes(word)) warnings.push(`${q}.dialogue[${di}]: includes catalog phrase “${row.word_vi}” before its planned introduction; incidental/receptive use is allowed, review lesson sequencing`);
          }
        }
      }
      if (!['IntroSceneSlide', 'SummaryScoreSlide'].includes(slide.type) && !isObject(slide.interaction)) errorsAt(`${q}.interaction`, 'required object');
      else if (slide.interaction?.options != null) {
        const options = slide.interaction.options;
        if (!Array.isArray(options) || options.length < 2) errorsAt(`${q}.interaction.options`, 'expected at least two options');
        else {
          const ids = options.map(o => o?.id);
          if (ids.some(x => !nonempty(x)) || new Set(ids).size !== ids.length) errorsAt(`${q}.interaction.options`, 'option IDs must be present and unique');
          const correct = options.find(o => o.id === slide.interaction.correctOptionId);
          if (!correct) errorsAt(`${q}.interaction.correctOptionId`, 'must match an option ID');
          else if (!nonempty(slide.interaction.answerVi) || slide.interaction.answerVi.normalize('NFC').trim() !== correct.textVi?.normalize('NFC').trim()) errorsAt(`${q}.interaction.answerVi`, 'must equal the selected option text');
        }
        if (!nonempty(slide.interaction.promptVi) || !nonempty(slide.interaction.feedbackVi)) errorsAt(`${q}.interaction`, 'promptVi and feedbackVi are required');
        const barePrompt = slide.interaction.promptVi?.replace(/\s*\(Hoạt động \d+:.*?\)\.?$/u, '').trim().replace(/[.?!]+$/u, '').trim().toLocaleLowerCase('vi');
        const bareAnswer = slide.interaction.answerVi?.trim().replace(/[.?!]+$/u, '').trim().toLocaleLowerCase('vi');
        if (barePrompt && bareAnswer && barePrompt === bareAnswer) errorsAt(`${q}.interaction.promptVi`, 'prompt must ask a task, not reveal the answer verbatim');
        if (/^Đổi thông tin trong tình huống\b/u.test(slide.interaction.promptVi ?? '')) errorsAt(`${q}.interaction.promptVi`, 'transfer prompt needs a concrete changed situation');
        if (slide.interaction.promptVi?.includes('xuất hiện nguyên văn')) {
          const quoted = slide.interaction.promptVi.match(/“([^”]+)”/)?.[1];
          if (quoted) {
            const matching = options.filter(o => {
              const word = o?.textVi?.trim();
              return word && new RegExp(`(?<![\\p{L}\\p{N}])${word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}\\p{N}])`, 'iu').test(quoted);
            });
            if (matching.length !== 1 || matching[0]?.id !== slide.interaction.correctOptionId) errorsAt(`${q}.interaction.options`, 'exactly the correct option must appear in the quoted sentence');
          }
        }
        const insideSentence = slide.interaction.promptVi?.match(/^Trong câu “([^”]+)”/);
        if (insideSentence && slide.interaction.answerVi) {
          const word = slide.interaction.answerVi.trim();
          const found = new RegExp(`(?<![\\p{L}\\p{N}])${word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}\\p{N}])`, 'iu').test(insideSentence[1]);
          if (!found) errorsAt(`${q}.interaction.answerVi`, 'answer must appear in the quoted sentence');
        }
        const nextTurn = slide.interaction.promptVi?.match(/^Sau lượt “([^”]+)”/);
        if (nextTurn) {
          const sceneLines = session.slides?.[0]?.dialogue?.map(d => d.textVi) ?? [];
          const pos = sceneLines.indexOf(nextTurn[1]);
          if (pos < 0 || sceneLines[pos + 1] !== slide.interaction.answerVi) errorsAt(`${q}.interaction.answerVi`, 'next-turn answer must immediately follow the quoted line in the scene');
        }
        const sceneInference = slide.interaction.promptVi?.match(/^Dựa vào lượt[^“]*“([^”]+)”/);
        if (sceneInference && !slide.dialogue?.some(d => d.textVi === sceneInference[1])) errorsAt(`${q}.interaction.promptVi`, 'quoted dialogue line must appear in this slide');
      }
      if (!Array.isArray(slide.vocabRefs)) errorsAt(`${q}.vocabRefs`, 'must be an array');
      else for (const id of slide.vocabRefs) {
        if (!catalogById.has(id)) errorsAt(`${q}.vocabRefs`, `${id} not found in vocabulary catalog`);
        else if (byId.has(id) && (vocabOrder.get(id) ?? 0) > (sessionOrder.get(session.id) ?? 0)) errorsAt(`${q}.vocabRefs`, `${id} is referenced before its introduction in ${byId.get(id).session_plan_id}`);
        else if (!byId.has(id)) {
          const sourceNode = masterById.get(catalogById.get(id).introduced_in_node_id);
          if (!sourceNode) errorsAt(`${q}.vocabRefs`, `${id} has no source node in master curriculum`);
          else if ((cefrRank.get(sourceNode.cefr_level) ?? 99) > (cefrRank.get(masterNode?.cefr_level) ?? -1) || (phaseRank.get(sourceNode.release_phase) ?? 99) > (phaseRank.get(masterNode?.release_phase) ?? -1)) errorsAt(`${q}.vocabRefs`, `${id} comes from a higher-level or later-release node`);
        }
      }
      if (slide.type === 'SummaryScoreSlide') {
        if (slide.maxPoints !== 0) errorsAt(`${q}.maxPoints`, 'SummaryScoreSlide must have maxPoints 0');
        if (slide.interaction) errorsAt(`${q}.interaction`, 'SummaryScoreSlide must not carry a scoring interaction');
      }
      if (slide.type === 'IntroSceneSlide' && slide.maxPoints !== 0) errorsAt(`${q}.maxPoints`, 'IntroSceneSlide must have maxPoints 0');
      if (!['IntroSceneSlide', 'SummaryScoreSlide'].includes(slide.type) && slide.interaction?.correctOptionId && !(slide.maxPoints > 0)) errorsAt(`${q}.maxPoints`, 'keyed activity must have positive planned maxPoints');
      if (slide.audio !== null && slide.audio !== undefined && slide.audio !== '') errorsAt(`${q}.audio`, 'must remain null/empty; audio is not authored here');
    }
    const referenced = new Set((session.slides ?? []).flatMap(slide => slide.vocabRefs ?? []));
    for (const id of newIds) if (!referenced.has(id)) errorsAt(`${p}.newVocabIds`, `${id} never appears in this session's vocabRefs`);
  }
  for (const id of expectedIds) if (!seenSessionIds.has(id)) errorsAt('sessions', `missing planned session ${id}`);
  for (const session of content.sessions) {
    const fingerprints = new Set(), promptFingerprints = new Set();
    const genericFrames = new Map();
    const answerCounts = new Map();
    for (const slide of session.slides ?? []) if (slide.interaction) {
      const fingerprint = JSON.stringify(slide.interaction);
      if (fingerprints.has(fingerprint)) errorsAt(`sessions.${session.id}`, 'duplicate identical interaction repeated within session');
      fingerprints.add(fingerprint);
      const prompt = slide.interaction.promptVi?.normalize('NFC').toLocaleLowerCase('vi')
        .replace(/\(bước\s*\d+\.?\)/g, '').replace(/\s+/g, ' ').trim();
      if (prompt) {
        if (promptFingerprints.has(prompt)) errorsAt(`sessions.${session.id}`, 'repeated prompt with only a step number changed');
        promptFingerprints.add(prompt);
        const frame = prompt.replace(/“[^”]+”/gu, '“…”');
        if (frame.startsWith('trong tình huống')) genericFrames.set(frame, (genericFrames.get(frame) ?? 0) + 1);
      }
      const answer = slide.interaction.answerVi?.normalize('NFC').trim().toLocaleLowerCase('vi');
      if (answer) answerCounts.set(answer, (answerCounts.get(answer) ?? 0) + 1);
    }
    for (const [frame, count] of genericFrames) if (count >= 3) errorsAt(`sessions.${session.id}`, `${count} slides repeat the same generic situation prompt frame: ${frame}`);
    for (const [answer, count] of answerCounts) if (count >= 3) errorsAt(`sessions.${session.id}`, `${count} slides repeat the same answer: ${answer}`);
  }
  for (const row of catalogRows) if (!introduced.has(row.vocab_id)) errorsAt('sessions.newVocabIds', `catalog ID not introduced: ${row.vocab_id}`);
  for (const id of introduced) if (!byId.has(id)) errorsAt('sessions.newVocabIds', `unknown ID ${id}`);
  if (introduced.size !== Number(masterNode?.vocab_target_count)) errorsAt('sessions.newVocabIds', `expected ${masterNode?.vocab_target_count} total vocabulary IDs, got ${introduced.size}`);
  if (slideCount !== Number(spec?.slide_count ?? 0)) errorsAt('sessions', `expected ${spec?.slide_count ?? '?'} total slides, got ${slideCount}`);
  collectUrls(content, '$', errors);
}

const result = { ok: errors.length === 0, file: contentPath, node_id: nodeId, errors,
  warnings: warnings.slice(0, 10), warningCount: warnings.length, warningsOmitted: Math.max(0, warnings.length - 10),
  summary: { sessions: content?.sessions?.length ?? 0, slides: content?.sessions?.reduce((n, s) => n + (s.slides?.length ?? 0), 0) ?? 0,
    catalog_vocab_ids: catalog.filter(r => r.introduced_in_node_id === nodeId).length,
    introduced_vocab_ids: new Set((content?.sessions ?? []).flatMap(s => s.newVocabIds ?? [])).size } };
console.log(JSON.stringify(result, null, 2));
if (!result.ok) process.exitCode = 1;
