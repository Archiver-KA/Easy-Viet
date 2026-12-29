import assert from 'node:assert/strict'
import { createHmac } from 'node:crypto'
import { db } from '@easy-viet/db'
import { effective } from '../src/server/entitlement.ts'

const base = process.env.BETTER_AUTH_URL
const now = Date.now()
const iso = (offset) => new Date(now + offset).toISOString()
function event(id, eventType, data, offset = -10000) {
  return {
    id: 'evt_' + id,
    eventType,
    created_at: now + offset,
    object: { mode: 'local', updated_at: iso(offset), ...data },
  }
}
function subscription(ref, id = 'one', status = 'active', offset = -10000) {
  return event(
    id,
    'subscription.' + (status === 'active' ? 'paid' : status),
    {
      object: 'subscription',
      id: 'sub_one',
      status,
      metadata: { referenceId: ref.reference },
      product: { id: ref.productId },
      customer: { id: 'cust_a' },
      current_period_start_date: iso(-100000),
      current_period_end_date: iso(86400000),
      last_transaction: { id: 'tran_one', subscription: 'sub_one', amount_paid: 100, status: 'paid' },
    },
    offset,
  )
}
async function send(input, status = 200, invalid = false) {
  const body = typeof input === 'string' ? input : JSON.stringify(input)
  const signature = createHmac('sha256', process.env.CREEM_TEST_WEBHOOK_SECRET)
    .update(body)
    .digest('hex')
  const response = await fetch(base + '/api/creem/webhook', {
    method: 'POST',
    body,
    headers: {
      'creem-signature': invalid ? '0'.repeat(64) : signature,
      'content-type': 'application/json',
    },
  })
  const result = await response.json()
  assert.equal(response.status, status, JSON.stringify(result))
  return result.outcome
}

export function selectionChecks() {
  const sub = {
    id: 'a',
    provider: 'p',
    externalId: 'sub_b',
    state: 'ACTIVE',
    plan: 'SIX',
    startsAt: new Date(0),
    endsAt: new Date(100),
  }
  const plus = { ...sub, id: 'b', plan: 'UNLIMITED', startsAt: new Date(50), endsAt: new Date(150) }
  const cycle = { selectedId: 'a', used: 6, cycleStart: sub.startsAt, cycleEnd: sub.endsAt }
  const both = [plus, sub]
  assert.equal(effective(both, null, new Date(50)).selected.id, 'b')
  assert.equal(effective(both, cycle, new Date(99)).selected.id, 'a')
  assert.equal(effective(both, cycle, new Date(100)).selected.id, 'b')
  assert.equal(effective(both, cycle, new Date(100)).cycle.used, 6)
  assert.equal(effective(both, cycle, new Date(150)).selected, null)
  assert.equal(effective([{ ...plus, startsAt: new Date(100) }], cycle, new Date(100)).cycle.used, 0)
  assert.equal(
    effective([sub, { ...sub, id: 'z', externalId: 'sub_a' }], null, new Date(0)).selected.id,
    'z',
  )
  assert.equal(effective([sub, { ...sub, id: 'c', provider: 'a' }], null, new Date(0)).selected.id, 'c')
}

export async function billingChecks(request, other, cookie, pho) {
  const path = 'v1/membership',
    get = () => request(path)
  await send('{', 401, true)
  await send('{', 400)
  await send('a'.repeat(8193), 413)
  assert.equal(await db.billingEvent.count(), 0)
  const order = { plan: 'SIX', arcId: null }
  await request(path, { ...order, userId: 'other' }, 400)
  const ref = await request(path, order)
  assert.deepEqual(await request(path, order), ref)
  assert.equal((await get()).plan, null)
  const paid = subscription(ref)
  assert.deepEqual((await Promise.all([send(paid), send(paid)])).sort(), ['APPLIED', 'DUPLICATE'])
  assert.equal((await get()).remaining, 6)
  await send(subscription(ref, 'one', 'canceled'), 409)
  await send(subscription(ref, 'one', 'canceled'), 409)
  assert.equal(
    (await db.billingEvent.findFirstOrThrow({ where: { eventId: 'evt_one' } })).conflictingDigests
      .length,
    1,
  )
  assert.equal(await send(subscription(ref, 'stale', 'canceled', -20000)), 'STALE')
  const wrong = subscription(ref, 'wrong')
  wrong.object.product.id = 'prod_unlimited'
  assert.equal(await send(wrong), 'RECONCILE')
  const otherRef = await request(path, order, 200, other)
  const mismatch = subscription(otherRef, 'mismatch')
  mismatch.object.id = mismatch.object.last_transaction.subscription = 'sub_another'
  mismatch.object.last_transaction.id = 'tran_another'
  assert.equal(await send(mismatch), 'RECONCILE')
  assert.equal((await request(path, undefined, 200, other)).plan, null)
  const { slides, ...source } = await db.mapNode.findUniqueOrThrow({
    where: { id: pho },
    include: { slides: true },
  })
  const ids = [pho]
  for (let i = 0; i < 6; i++) {
    const id = 'node_test_' + i
    ids.push(id)
    await db.mapNode.create({
      data: {
        ...source,
        id,
        slides: {
          create: slides.map(({ id: old, nodeId, ...s }) => ({
            ...s,
            contentJson: { ...s.contentJson, planId: s.contentJson.planId.replace(pho, id) },
          })),
        },
      },
    })
  }
  const catalog = (await request('v1/catalog')).nodes
  const inputs = ids.map((nodeId) => ({
    nodeId,
    version: catalog.find((n) => n.id === nodeId).version,
    number: 1,
  }))
  const open = (input) => request('v1/attempts', input)
  await request('v1/attempts', { ...inputs[0], version: '0'.repeat(64) }, 409)
  assert.equal((await get()).used, 0)
  await request('v1/attempts', { ...inputs[0], number: 2 }, 409)
  assert.equal((await get()).used, 0)
  const concurrent = await Promise.all([open(inputs[0]), open(inputs[0])])
  assert.deepEqual(concurrent[0], concurrent[1])
  assert.equal((await get()).used, 1)
  // Exercise a genuine content change with an open PRO attempt, mastery
  // and an existing FSRS schedule. The original bytes must resume exactly.
  const original = concurrent[0]
  const probe = {
    ...inputs[0],
    attemptId: original.attemptId,
    revision: original.revision,
    slideId: original.step.slideId,
    optionId: null,
  }
  const snapshot = async () => ({
    access: await db.effectiveAccess.findMany({ orderBy: { userId: 'asc' } }),
    progress: await db.userNodeProgress.findMany({ orderBy: { id: 'asc' } }),
    attempts: await db.learningAttempt.findMany({ orderBy: { id: 'asc' } }),
    receipts: await db.learningSubmission.findMany({
      orderBy: [{ attemptId: 'asc' }, { revision: 'asc' }],
    }),
    cards: await db.userVocabCard.findMany({
      orderBy: { id: 'asc' },
      include: { reviews: { orderBy: { revision: 'asc' } } },
    }),
  })
  const before = await snapshot()
  assert.ok(before.progress.some((p) => p.isPassed && p.bestScorePct === 99))
  assert.ok(before.cards.some((c) => c.reviews.length))
  const first = slides.find((s) => s.orderIndex === 0)
  const replace = (contentJson) =>
    db.lessonSlide.update({ where: { id: first.id }, data: { contentJson } })
  try {
    await replace({ ...first.contentJson, titleVi: first.contentJson.titleVi + ' changed' })
    const changed = (await request('v1/catalog')).nodes.find((n) => n.id === pho).version
    assert.notEqual(changed, inputs[0].version)
    for (const version of [inputs[0].version, changed]) {
      const rejected = await request('v1/attempts', { ...inputs[0], version }, 409)
      assert.equal(rejected.error, 'CONTENT_CHANGED')
    }
    assert.equal((await request('v1/answers', probe, 409)).error, 'CONTENT_CHANGED')
    const stale = await request('v1/answers', { ...probe, version: changed }, 409)
    assert.equal(stale.error, 'STALE_ATTEMPT')
    assert.deepEqual(await snapshot(), before)
  } finally {
    await replace(first.contentJson)
  }
  assert.deepEqual(await open(inputs[0]), original)
  assert.deepEqual(await snapshot(), before)
  assert.equal((await get()).used, 1)
  for (const input of inputs.slice(1, 5)) await open(input)
  assert.equal((await get()).remaining, 1)
  const race = await Promise.all(
    inputs.slice(5).map(async (input) => {
      const response = await fetch(base + '/api/v1/attempts', {
        method: 'POST',
        headers: { cookie, origin: base, 'content-type': 'application/json' },
        body: JSON.stringify(input),
      })
      return { input, status: response.status, result: await response.json() }
    }),
  )
  assert.deepEqual(race.map((r) => r.status).sort(), [200, 403])
  const loser = race.find((r) => r.status === 403),
    winner = race.find((r) => r.status === 200)
  assert.equal(loser.result.error, 'QUOTA_EXHAUSTED')
  assert.equal(await db.userNodeProgress.count({ where: { nodeId: loser.input.nodeId } }), 0)
  assert.deepEqual(await open(winner.input), winner.result)
  assert.equal(await send(paid), 'DUPLICATE')
  assert.equal((await get()).used, 6)
  const arcId = source.arcId
  await db.storyArc.update({ where: { id: arcId }, data: { creemProductId: 'prod_arc' } })
  const arc = await request(path, { plan: 'ARC', arcId })
  const purchase = event('arc', 'checkout.completed', {
    object: 'checkout',
    status: 'completed',
    metadata: { referenceId: arc.reference },
    customer: { id: 'cust_a' },
    product: { id: 'prod_arc' },
    order: {
      id: 'ord_a',
      transaction: 'tran_arc',
      customer: 'cust_a',
      product: 'prod_arc',
      amount_paid: 100,
      status: 'paid',
    },
  })
  assert.equal(await send(purchase), 'APPLIED')
  assert.deepEqual((await get()).arcs, [arcId])
  const run = await open(loser.input)
  assert.equal((await get()).used, 6)
  assert.equal(await send(subscription(ref, 'cancel', 'canceled', -5000)), 'APPLIED')
  assert.equal((await get()).plan, null)
  assert.equal((await open(loser.input)).attemptId, run.attemptId)
  const refund = event(
    'refund',
    'refund.created',
    {
      object: 'refund',
      status: 'succeeded',
      refund_amount: 100,
      refund_currency: 'USD',
      transaction: {
        id: 'tran_arc',
        customer: 'cust_a',
        status: 'refunded',
        currency: 'USD',
        amount_paid: 100,
        order: 'ord_a',
      },
    },
    -2000,
  )
  assert.equal(await send(refund), 'APPLIED')
  assert.deepEqual((await get()).arcs, [])
  assert.equal(await send({ ...purchase, id: 'evt_late' }), 'STALE')
  await request('v1/attempts', loser.input, 403)
  await request(
    'v1/answers',
    { ...loser.input, attemptId: run.attemptId, revision: 0, slideId: 'P001-S01', optionId: null },
    403,
  )
  assert.equal(await db.userNodeProgress.count({ where: { nodeId: loser.input.nodeId } }), 1)
  assert.equal((await get()).used, 6)
  const reversed = structuredClone(refund)
  reversed.id = 'evt_reverse'
  reversed.object.transaction.id = 'tran_reverse'
  reversed.object.transaction.order = 'ord_reverse'
  assert.equal(await send(reversed), 'RECONCILE')
  const second = await request(path, { plan: 'ARC', arcId })
  purchase.id = 'evt_reversepaid'
  purchase.object.metadata.referenceId = second.reference
  purchase.object.order.id = 'ord_reverse'
  purchase.object.order.transaction = 'tran_reverse'
  assert.equal(await send(purchase), 'RECONCILE')
  assert.deepEqual((await get()).arcs, [])

  // A replacement with overlapping dates cannot clear historical consumption.
  const plus = await request(path, { plan: 'UNLIMITED', arcId: null })
  const upgrade = subscription(plus, 'upgrade', 'active', -1000)
  upgrade.object.id = upgrade.object.last_transaction.subscription = 'sub_plus'
  upgrade.object.last_transaction.id = 'tran_plus'
  assert.equal(await send(upgrade), 'APPLIED')
  assert.equal((await get()).plan, 'UNLIMITED')
  assert.equal((await get()).used, 6)
  assert.equal((await open(loser.input)).attemptId, run.attemptId)
  // Second learner. Simulate a fully used, elapsed cycle before the renewal.
  const old = subscription(otherRef, 'old', 'active', -80000)
  old.object.customer.id = 'cust_b'
  old.object.id = old.object.last_transaction.subscription = 'sub_two'
  old.object.last_transaction.id = 'tran_old'
  old.object.current_period_end_date = iso(-50000)
  assert.equal(await send(old), 'APPLIED')
  const userId = (await request('v1/profile', undefined, 200, other)).id
  const otherState = () => request(path, undefined, 200, other)
  await db.effectiveAccess.create({
    data: {
      userId,
      selectedId: otherRef.reference,
      cycleStart: new Date(iso(-100000)),
      cycleEnd: new Date(iso(-50000)),
      used: 6,
    },
  })
  assert.equal((await otherState()).plan, null)
  const renewal = structuredClone(old)
  renewal.id = 'evt_renewal'
  renewal.created_at = now - 40000
  renewal.object.updated_at = iso(-40000)
  renewal.object.current_period_start_date = iso(-50000)
  renewal.object.current_period_end_date = iso(86400000)
  renewal.object.last_transaction.id = 'tran_new'
  assert.equal(await send(renewal), 'APPLIED')
  assert.equal((await otherState()).remaining, 6)
  assert.equal(await send(renewal), 'DUPLICATE')
  assert.equal(await send({ ...old, id: 'evt_oldagain' }), 'STALE')
  assert.equal((await otherState()).cycleEnd, iso(86400000))
  assert.equal((await request('v1/attempts', inputs[0], 403, other)).error, 'PARENT_REQUIRED')
}
