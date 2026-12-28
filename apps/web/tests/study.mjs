import assert from 'node:assert/strict'
import { db } from '@easy-viet/db'

export async function studyChecks(request, other, nodeId) {
  const bookmark = { nodeId, saved: true }
  await Promise.all([request('v1/saved', bookmark), request('v1/saved', bookmark)])
  const now = new Date()
  const ym = now.toISOString().slice(0, 7)
  const summary = 'v1/dashboard?month=' + ym + '&timeZone=UTC'
  const home = await request(summary)
  assert.deepEqual(home.saved, [{ nodeId }])
  assert.equal(home.dueCount, 1)
  assert.deepEqual(home.notifications, [{ kind: 'review', count: 1 }])
  assert.equal(
    home.days.reduce((n, d) => n + d.sessions, 0),
    16,
  )
  const second = await request(summary, undefined, 200, other)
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
}
