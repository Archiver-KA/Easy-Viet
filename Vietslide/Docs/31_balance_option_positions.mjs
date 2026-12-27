// Deterministically distribute correct answer positions in authoring drafts.
// Usage: node Vietslide/Docs/31_balance_option_positions.mjs [--apply] [file.json ...]
// Without --apply this is read-only. Applying invalidates any content-hash review.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
import { resolve, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const contentDir = resolve(fileURLToPath(new URL('../Content/', import.meta.url)));
const apply = process.argv.includes('--apply');
const passedFiles = process.argv.slice(2).filter(a => a !== '--apply');
const files = passedFiles.length ? passedFiles.map(f => resolve(f)) : readdirSync(contentDir)
  .filter(f => /^node_.*\.json$/.test(f)).map(f => resolve(contentDir, f));
const result = [];
for (const file of files) {
  const original = readFileSync(file, 'utf8');
  const data = JSON.parse(original);
  const before = createHash('sha256').update(original).digest('hex');
  let changed = 0, keyed = 0;
  const beforePositions = {}, afterPositions = {};
  for (const session of data.sessions ?? []) for (const slide of session.slides ?? []) {
    const interaction = slide.interaction;
    const options = interaction?.options;
    if (!Array.isArray(options) || options.length < 2 || !interaction.correctOptionId) continue;
    const correct = options.find(o => o.id === interaction.correctOptionId);
    if (!correct || correct.textVi !== interaction.answerVi) throw Error(`${file}: ${slide.id} has a mismatched correct option`);
    const oldPosition = options.findIndex(o => o.id === interaction.correctOptionId);
    beforePositions[oldPosition + 1] = (beforePositions[oldPosition + 1] ?? 0) + 1;
    const targetPosition = keyed % options.length;
    const reordered = options.filter(o => o !== correct);
    reordered.splice(targetPosition, 0, correct);
    reordered.forEach((o, index) => { o.id = `o${index + 1}`; });
    if (oldPosition !== targetPosition) changed++;
    interaction.options = reordered;
    interaction.correctOptionId = `o${targetPosition + 1}`;
    afterPositions[targetPosition + 1] = (afterPositions[targetPosition + 1] ?? 0) + 1;
    keyed++;
  }
  let after = before;
  if (apply && changed) {
    if (data.status === 'pedagogy_approved') data.status = 'validated_unreviewed';
    const serialized = JSON.stringify(data, null, 2) + '\n';
    writeFileSync(file, serialized);
    after = createHash('sha256').update(serialized).digest('hex');
  }
  result.push({ file: basename(file), keyed, changed_if_applied: changed, before_positions: beforePositions, target_positions: afterPositions, old_sha256: before, new_sha256: after });
}
console.log(JSON.stringify({ applied: apply, files: result }, null, 2));
