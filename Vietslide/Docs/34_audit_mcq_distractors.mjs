// Read-only audit of repeated MCQ prompts, repeated wrong options and obvious
// absolute-word pairs. These are review signals, not automatic pedagogy failures.
// Usage: node Vietslide/Docs/34_audit_mcq_distractors.mjs [--markdown]
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const contentDir = resolve(fileURLToPath(new URL('../Content/', import.meta.url)));
const markdown = process.argv.includes('--markdown');
const absolute = /(mọi|luôn|chắc chắn|không bao giờ|bất kỳ|tất cả|hoàn toàn|đương nhiên|không cần)/iu;

function repeated(items, minimum) {
  const groups = new Map();
  for (const item of items) {
    if (!groups.has(item.text)) groups.set(item.text, []);
    groups.get(item.text).push(item.slide_id);
  }
  return [...groups].filter(([, ids]) => ids.length >= minimum)
    .map(([text, slide_ids]) => ({ text, count: slide_ids.length, slide_ids }))
    .sort((a, b) => b.count - a.count || a.text.localeCompare(b.text, 'vi'));
}

const nodes = [];
for (const file of readdirSync(contentDir).filter(f => /^node_.*\.json$/.test(f)).sort()) {
  const data = JSON.parse(readFileSync(resolve(contentDir, file), 'utf8'));
  const prompts = [], distractors = [], absolutePairs = [];
  let keyedQuestions = 0;
  for (const session of data.sessions ?? []) for (const slide of session.slides ?? []) {
    const interaction = slide.interaction;
    const options = interaction?.options;
    if (!Array.isArray(options) || !interaction.correctOptionId) continue;
    const wrong = options.filter(o => o.id !== interaction.correctOptionId);
    keyedQuestions++;
    prompts.push({ text: interaction.promptVi ?? '', slide_id: slide.id });
    distractors.push(...wrong.map(o => ({ text: o.textVi ?? '', slide_id: slide.id })));
    if (wrong.length >= 2 && wrong.every(o => absolute.test(o.textVi ?? ''))) {
      absolutePairs.push({ slide_id: slide.id, prompt: interaction.promptVi ?? '',
        correct: options.find(o => o.id === interaction.correctOptionId)?.textVi ?? '',
        distractors: wrong.map(o => o.textVi ?? '') });
    }
  }
  const repeatedPrompts = repeated(prompts, 3);
  const repeatedDistractors = repeated(distractors, 3);
  const repeatedPromptInstances = repeatedPrompts.reduce((n, x) => n + x.count, 0);
  const repeatedDistractorInstances = repeatedDistractors.reduce((n, x) => n + x.count, 0);
  nodes.push({ node_id: data.node.id, cefr_level: data.node.cefrLevel,
    keyed_questions: keyedQuestions, distractor_instances: distractors.length,
    repeated_prompt_instances_ge3: repeatedPromptInstances,
    repeated_distractor_instances_ge3: repeatedDistractorInstances,
    repeated_distractor_pct_ge3: distractors.length
      ? Math.round(100 * repeatedDistractorInstances / distractors.length) : 0,
    absolute_pair_questions: absolutePairs.length,
    repeated_prompts: repeatedPrompts, repeated_distractors: repeatedDistractors,
    absolute_pairs: absolutePairs });
}

if (markdown) {
  console.log('| Node | CEFR | Câu chọn | Nhiễu lặp ≥3 | Câu hỏi lặp ≥3 | Cả hai nhiễu tuyệt đối |');
  console.log('|---|---:|---:|---:|---:|---:|');
  for (const n of [...nodes].sort((a, b) =>
    b.repeated_distractor_pct_ge3 - a.repeated_distractor_pct_ge3 ||
    b.absolute_pair_questions - a.absolute_pair_questions ||
    a.node_id.localeCompare(b.node_id))) {
    console.log(`| ${n.node_id} | ${n.cefr_level} | ${n.keyed_questions} | ` +
      `${n.repeated_distractor_instances_ge3}/${n.distractor_instances} ` +
      `(${n.repeated_distractor_pct_ge3}%) | ${n.repeated_prompt_instances_ge3} | ` +
      `${n.absolute_pair_questions} |`);
  }
} else {
  console.log(JSON.stringify({ node_count: nodes.length, nodes }, null, 2));
}
