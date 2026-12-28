import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { resolve } from 'node:path'
import { curriculumToolsDir } from '../workspace/paths.mjs'

const run = (...args) =>
  execFileSync(process.execPath, [resolve(curriculumToolsDir, '27_validate_vocabulary.mjs'), ...args], {
    encoding: 'utf8',
    maxBuffer: 8 * 1024 * 1024,
    stdio: ['ignore', 'pipe', 'pipe'],
  })

test('One traceable editorial item per authored ID without publishing or exposing option text', () => {
  const { summary } = JSON.parse(run('--complete'))
  const items = run('--review-queue')
    .trim()
    .split('\n')
    .map((line) => JSON.parse(line))
  assert.equal(items.length, summary.target)
  assert.equal(new Set(items.map((item) => item.vocab_id)).size, summary.target)
  assert.equal(items.filter((item) => item.blockers.includes('lexical')).length, summary.pendingSenses)
  for (const item of items) {
    assert.match(item.rowSha256, /^[0-9a-f]{64}$/)
    assert.match(item.lessonSha256, /^[0-9a-f]{64}$/)
    assert.equal(item.session.split('/')[1], item.context.slide.split('-')[0])
    if (item.context.source !== 'dialogue')
      assert.deepEqual(Object.keys(item.context), ['slide', 'source'])
  }
  assert.throws(() => run('--review-queue', '--publish-ready'), /by itself/)
})
