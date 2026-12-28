// Deliberately limited to signed, compact, local fixtures. No provider calls.
import { createHash, createHmac, timingSafeEqual } from 'node:crypto'
import { check, object, InvalidInput } from '@easy-viet/contracts'
import { db } from '@easy-viet/db'
import { ApiError, type Tx } from './http'
import { simulatorSecret, lockLearner, resolveAccess } from './membership'

const provider = 'creem'
async function verify(req: Request) {
  const secret = simulatorSecret()
  const signature = req.headers.get('creem-signature') ?? ''
  const reader = req.body?.getReader()
  if (!reader || !/^[a-f0-9]{64}$/.test(signature)) throw new ApiError(401, 'INVALID_SIGNATURE')
  const bytes = Buffer.alloc(8192)
  let size = 0
  for (;;) {
    const chunk = await reader.read()
    if (chunk.done) break
    if (size + chunk.value.length > bytes.length) {
      await reader.cancel()
      throw new ApiError(413, 'TOO_LARGE')
    }
    bytes.set(chunk.value, size)
    size += chunk.value.length
  }
  const raw = bytes.subarray(0, size)
  const expected = createHmac('sha256', secret).update(raw).digest()
  if (!timingSafeEqual(expected, Buffer.from(signature, 'hex')))
    throw new ApiError(401, 'INVALID_SIGNATURE')
  try {
    const parsed = object(JSON.parse(new TextDecoder('utf8', { fatal: true }).decode(raw)))
    check(raw.equals(Buffer.from(JSON.stringify(parsed))))
    return { parsed, digest: createHash('sha256').update(raw).digest('hex') }
  } catch {
    throw new InvalidInput()
  }
}

function id(value: unknown, prefix: string) {
  check(
    typeof value === 'string' && value.startsWith(prefix + '_') && /^[a-z]+_[a-zA-Z0-9]+$/.test(value),
  )
  return value
}
function date(value: unknown) {
  check(
    typeof value === 'string' &&
      Number.isFinite(Date.parse(value)) &&
      new Date(value).toISOString() === value,
  )
  return new Date(value)
}
function positive(value: unknown) {
  check(typeof value === 'number' && Number.isSafeInteger(value) && value > 0)
  return value
}
const statusMap = new Map([
  ['subscription.paid', ['active', 'ACTIVE']],
  ['subscription.expired', ['expired', 'EXPIRED']],
  ['subscription.canceled', ['canceled', 'CANCELED']],
  ['subscription.past_due', ['past_due', 'PAST_DUE']],
])

function parse(raw: Record<string, unknown>) {
  const eventId = id(raw.id, 'evt')
  const eventType = raw.eventType
  const data = object(raw.object)
  check(typeof eventType === 'string' && data.mode === 'local')
  const providerTime = date(data.updated_at)
  const created = positive(raw.created_at)
  check(created >= providerTime.getTime() && created <= Date.now())
  const receipt = { provider, eventId, eventType, providerTime }
  if (eventType === 'refund.created') {
    const t = object(data.transaction)
    check(data.object === 'refund' && data.status === 'succeeded')
    return {
      ...receipt,
      refund: true as const,
      transactionId: id(t.id, 'tran'),
      customerId: id(t.customer, 'cust'),
      externalId: t.order != null ? id(t.order, 'ord') : id(t.subscription, 'sub'),
      full:
        t.status === 'refunded' &&
        positive(data.refund_amount) === positive(t.amount_paid) &&
        typeof t.currency === 'string' &&
        /^[A-Z]{3}$/.test(t.currency) &&
        t.currency === data.refund_currency,
    }
  }
  const reference = object(data.metadata).referenceId
  check(typeof reference === 'string' && /^[0-9a-f-]{36}$/.test(reference))
  const customerId = id(object(data.customer).id, 'cust')
  const productId = id(object(data.product).id, 'prod')
  const base = { ...receipt, reference, customerId, productId, refund: false as const }
  if (eventType === 'checkout.completed') {
    const order = object(data.order)
    check(
      data.object === 'checkout' &&
        data.status === 'completed' &&
        order.status === 'paid' &&
        order.customer === customerId &&
        order.product === productId,
    )
    positive(order.amount_paid)
    return {
      ...base,
      externalId: id(order.id, 'ord'),
      transactionId: id(order.transaction, 'tran'),
      state: 'ACTIVE',
      startsAt: null,
      endsAt: null,
    }
  }
  const mapping = statusMap.get(eventType)
  check(mapping && data.object === 'subscription' && data.status === mapping[0])
  const externalId = id(data.id, 'sub')
  const startsAt = date(data.current_period_start_date),
    endsAt = date(data.current_period_end_date)
  check(startsAt < endsAt)
  const t = object(data.last_transaction)
  check(t.subscription === externalId && t.status === 'paid')
  positive(t.amount_paid)
  return { ...base, externalId, transactionId: id(t.id, 'tran'), state: mapping[1], startsAt, endsAt }
}

type Event = ReturnType<typeof parse>
async function apply(tx: Tx, e: Event) {
  const { customerId, transactionId, providerTime, externalId } = e
  const key = { provider, customerId }
  const owner = await tx.billingOwner.findUnique({ where: { provider_customerId: key } })
  const paid = await tx.billingContract.findUnique({
    where: { provider_transactionId: { provider, transactionId } },
  })
  if (e.refund) {
    if (
      !e.full ||
      !paid ||
      paid.customerId !== customerId ||
      paid.externalId !== externalId ||
      owner?.userId !== paid.userId ||
      !paid.providerTime ||
      providerTime <= paid.providerTime
    )
      return 'RECONCILE'
    if (paid.state === 'REFUNDED') return 'STALE'
    await lockLearner(tx, paid.userId)
    await tx.billingContract.update({
      where: { id: paid.id },
      data: { state: 'REFUNDED', providerTime },
    })
    await resolveAccess(tx, paid.userId, true)
    return 'APPLIED'
  }
  const { reference, productId, state, startsAt, endsAt } = e
  const c = await tx.billingContract.findUnique({ where: { id: reference } })
  if (
    !c ||
    c.provider !== provider ||
    c.productId !== productId ||
    (c.plan === 'ARC') !== (startsAt === null) ||
    (owner && c.userId !== owner.userId) ||
    (c.customerId && c.customerId !== customerId) ||
    (c.externalId && c.externalId !== externalId) ||
    (paid && paid.id !== c.id)
  )
    return 'RECONCILE'
  const bound = await tx.billingContract.findUnique({
    where: { provider_externalId: { provider, externalId } },
  })
  if (bound && bound.id !== reference) return 'RECONCILE'
  if (c.providerTime && providerTime < c.providerTime) return 'STALE'
  if (c.providerTime && +providerTime === +c.providerTime) return 'RECONCILE'
  if (startsAt && startsAt > providerTime) return 'RECONCILE'
  if (c.startsAt && startsAt && startsAt < c.startsAt) return 'STALE'
  const samePeriod = Number(c.startsAt) === Number(startsAt) && Number(c.endsAt) === Number(endsAt)
  if (c.externalId) {
    if (samePeriod && c.transactionId !== transactionId) return 'RECONCILE'
    if (
      !samePeriod &&
      (!startsAt || !c.endsAt || startsAt < c.endsAt || c.transactionId === transactionId)
    )
      return 'RECONCILE'
    if (samePeriod && (c.state === 'REFUNDED' || state === 'ACTIVE')) return 'STALE'
  }
  // Retain transaction identity across renewals. A refund arriving before its
  // payment, or an already consumed payment ID, cannot later establish access.
  if (
    !paid &&
    (await tx.billingEvent.findFirst({
      where: { provider, transactionId, OR: [{ eventType: 'refund.created' }, { outcome: 'APPLIED' }] },
    }))
  )
    return 'RECONCILE'
  await lockLearner(tx, c.userId)
  if (!owner) await tx.billingOwner.create({ data: { ...key, userId: c.userId } })
  await tx.billingContract.update({
    where: { id: c.id },
    data: {
      externalId,
      customerId,
      transactionId,
      state,
      startsAt,
      endsAt,
      providerTime,
    },
  })
  await resolveAccess(tx, c.userId, true)
  return 'APPLIED'
}

export async function ingest(req: Request) {
  const { parsed, digest } = await verify(req)
  const event = parse(parsed)
  const { eventId, eventType, transactionId, providerTime } = event
  const receipt = await db.$transaction(async (tx) => {
    // Single local writer across event, customer and payment identities.
    await tx.$executeRaw`LOCK TABLE easy_viet."BillingEvent" IN SHARE ROW EXCLUSIVE MODE`
    const prior = await tx.billingEvent.findUnique({
      where: { provider_eventId: { provider, eventId } },
    })
    if (prior) {
      if (prior.digest !== digest) {
        if (!prior.conflictingDigests.includes(digest)) {
          await tx.billingEvent.update({
            where: { provider_eventId: { provider, eventId } },
            data: { conflictingDigests: { push: digest } },
          })
        }
        return { outcome: 'EVENT_CONFLICT' }
      }
      return { outcome: 'DUPLICATE' }
    }
    const outcome = await apply(tx, event)
    await tx.billingEvent.create({
      data: { provider, eventId, eventType, digest, transactionId, providerTime, outcome },
    })
    return { outcome }
  })
  // Report the conflict only after the evidence has committed.
  if (receipt.outcome === 'EVENT_CONFLICT') throw new ApiError(409, 'EVENT_CONFLICT')
  return receipt
}
