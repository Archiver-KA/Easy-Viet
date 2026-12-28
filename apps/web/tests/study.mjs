import assert from 'node:assert/strict'
import { db } from '@easy-viet/db'

export async function studyChecks(request, other, nodeId) {
  const bookmark = { nodeId, saved: true }
  await Promise.all([request('v1/saved', bookmark), request('v1/saved', bookmark)])
  const now = new Date()
  const ym = now.toISOString().slice(0, 7)
  const summary = 'v1/dashboard?month=' + ym + '&timeZone=UTC'
  const home = await request(summary)
  assert.equal(home.xpTotal, 80)
  assert.equal(home.streakDays, 1)
  assert.equal(home.monthXp, 80)
  assert.deepEqual(home.saved, [{ nodeId }])
  assert.equal(home.dueCount, 1)
  assert.deepEqual(home.notifications, [{ kind: 'review', count: 1 }])
  assert.equal(
    home.days.reduce((n, d) => n + d.sessions, 0),
    16,
  )
  const second = await request(summary, undefined, 200, other)
  assert.equal(second.xpTotal, 0)
  assert.equal(second.streakDays, 0)
  assert.deepEqual(second.saved, [])
  assert.equal(second.dueCount, 0)
  assert.equal(second.notifications[0].kind, 'resume')
  await request('v1/dashboard?month=' + ym + '&timeZone=Invalid/Zone', undefined, 400)
  await request('v1/saved', { ...bookmark, saved: false })
  assert.deepEqual((await request(summary)).saved, [])
  const { card } = await request('v1/reviews')
  assert.equal(card.revision, 0)
  assert.equal(await db.userVocabCard.count(), 1)
  const input = { cardId: card.cardId, revision: 0, rating: 'good' }
  await request('v1/reviews', input, 404, other)
  await request('v1/reviews', { ...input, rating: 'easy' }, 400)
  const [a, b] = await Promise.all([request('v1/reviews', input), request('v1/reviews', input)])
  assert.deepEqual(a, b)
  assert.equal(a.revision, 1)
  assert.ok(new Date(a.dueAt) > now)
  await request('v1/reviews', { ...input, rating: 'again' }, 409)
  await request('v1/reviews', { ...input, revision: 1 }, 409)
  assert.equal((await request('v1/reviews')).card, null)
  await db.userVocabCard.update({ where: { id: card.cardId }, data: { dueDate: new Date(0) } })
  const next = await request('v1/reviews', { ...input, revision: 1, rating: 'again' })
  assert.equal(next.revision, 2)
  assert.equal(await db.cardReview.count(), 2)
  assert.equal(
    (await request(summary)).days.reduce((n, d) => n + d.reviewed, 0),
    2,
  )
  await db.userVocabCard.update({
    where: { id: card.cardId },
    data: { dueDate: new Date('2025-12-31T18:00:00Z') },
  })
  const local = await request('v1/dashboard?month=2026-01&timeZone=Asia/Ho_Chi_Minh')
  assert.equal(local.days.find((d) => d.day === '2026-01-01').scheduled, 1)
  assert.equal(local.xpTotal, 82)
  await db.cardReview.updateMany({
    where: { revision: 0 },
    data: { reviewedAt: new Date('2025-12-31T16:59:00Z') },
  })
  await db.cardReview.updateMany({
    where: { revision: 1 },
    data: { reviewedAt: new Date('2025-12-31T17:01:00Z') },
  })
  const jan = await request('v1/dashboard?month=2026-01&timeZone=Asia/Ho_Chi_Minh')
  const dec = await request('v1/dashboard?month=2025-12&timeZone=Asia/Ho_Chi_Minh')
  assert.equal(jan.days.find((d) => d.day === '2026-01-01').studyMinutes, 1)
  assert.equal(dec.days.find((d) => d.day === '2025-12-31').studyMinutes, 1)
  assert.equal(dec.xpTotal, 82)
}

import { studyMetrics } from '@easy-viet/learning-core'
import { test } from 'node:test'

test('One timeline, midnight split, inactivity cutoff and grace day', () => {
  function event(stamp, kind, first = true, completed = false) {
    const day = stamp.slice(0, 10)
    return {
      day,
      stamp: new Date(stamp),
      midnight: new Date(day + 'T00:00:00Z'),
      kind,
      first,
      completed,
    }
  }
  const history = [
    event('2025-12-31T23:59:00Z', 'study', true, true),
    event('2026-01-01T00:00:00Z', 'due'),
    event('2026-01-01T00:01:00Z', 'review'),
    event('2026-01-01T00:01:00Z', 'study', false, true),
    event('2026-01-01T00:03:00.001Z', 'study'),
    event('2026-01-01T00:03:30Z', 'study'),
    event('2026-01-01T00:04:01Z', 'review', false),
    event('2026-01-02T08:00:00Z', 'due'),
    event('2026-01-02T10:00:00Z', 'study'),
  ]
  const a = studyMetrics(history, '2026-01-02', '2026-01')
  assert.equal(a.studyMinutes, 3)
  assert.equal(a.monthStudyMinutes, 2)
  assert.equal(a.days[0].studyMinutes, 2)
  assert.equal(a.xpTotal, 12)
  assert.equal(a.monthXp, 2)
  assert.equal(a.streakDays, 2)
  assert.equal(studyMetrics(history, '2026-01-03', '2025-12').streakDays, 0)
  assert.equal(studyMetrics(history, '2026-01-02', '2025-12').monthStudyMinutes, 1)
  assert.equal(studyMetrics([], '2026-01-02', '2025-12').streakDays, 0)
})
