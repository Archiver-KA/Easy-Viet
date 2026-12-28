import { check, fields } from '@easy-viet/contracts'
import { ApiError, type Tx } from './http'
import { effective } from './entitlement'

// No credentials for real payments. The simulator is restricted to loopback.
export function simulatorSecret() {
  const secret = process.env.CREEM_TEST_WEBHOOK_SECRET
  if (
    !secret ||
    secret.length < 32 ||
    !process.env.DATABASE_URL ||
    !process.env.BETTER_AUTH_URL ||
    new URL(process.env.DATABASE_URL).pathname !== '/ev_b02_test' ||
    new URL(process.env.DATABASE_URL).hostname !== '127.0.0.1' ||
    !['127.0.0.1', 'localhost'].includes(new URL(process.env.BETTER_AUTH_URL).hostname)
  ) {
    throw new ApiError(503, 'SIMULATOR_DISABLED')
  }
  return secret
}

export async function lockLearner(tx: Tx, userId: string) {
  await tx.$queryRaw`SELECT id FROM easy_viet."User" WHERE id=${userId} FOR NO KEY UPDATE`
}

// Called only while holding the learner lock, including during first grant.
export async function resolveAccess(tx: Tx, userId: string, write: boolean) {
  const current = await tx.effectiveAccess.findUnique({
    where: { userId },
    select: {
      selectedId: true,
      cycleStart: true,
      cycleEnd: true,
      used: true,
    },
  })
  const contracts = await tx.billingContract.findMany({ where: { userId, state: 'ACTIVE' } })
  if (contracts.length) simulatorSecret()
  const { selected, cycle } = effective(contracts, current, new Date())
  if (
    write &&
    cycle &&
    (!current ||
      current.selectedId !== cycle.selectedId ||
      current.cycleStart.getTime() !== cycle.cycleStart.getTime())
  ) {
    await tx.effectiveAccess.upsert({ where: { userId }, create: { userId, ...cycle }, update: cycle })
  }
  const arcs = contracts.filter((c) => c.plan === 'ARC' && c.arcId).map((c) => c.arcId!)
  return { selected, cycle, arcs }
}

export async function membership(tx: Tx, userId: string) {
  await lockLearner(tx, userId)
  const { selected, cycle, arcs } = await resolveAccess(tx, userId, false)
  return {
    plan: selected?.plan ?? null,
    validUntil: selected?.endsAt ?? null,
    arcs,
    used: cycle?.used ?? 0,
    cycleEnd: cycle?.cycleEnd ?? null,
    remaining: selected?.plan === 'SIX' ? Math.max(0, 6 - cycle!.used) : null,
  }
}

export async function checkout(tx: Tx, userId: string, raw: unknown) {
  simulatorSecret()
  const { plan, arcId } = fields(raw, ['plan', 'arcId'])
  check(plan === 'SIX' || plan === 'UNLIMITED' || plan === 'ARC')
  check(plan === 'ARC' ? typeof arcId === 'string' && /^arc_[a-z0-9_]+$/.test(arcId) : arcId === null)
  const arc = typeof arcId === 'string' ? arcId : null
  const productId = arc
    ? (
        await tx.storyArc.findFirst({
          where: { id: arc, isPublished: true },
          select: { creemProductId: true },
        })
      )?.creemProductId
    : plan === 'SIX'
      ? process.env.CREEM_TEST_SIX
      : process.env.CREEM_TEST_UNLIMITED
  if (
    !productId ||
    !/^prod_[A-Za-z0-9]+$/.test(productId) ||
    process.env.CREEM_TEST_SIX === process.env.CREEM_TEST_UNLIMITED ||
    (arc && [process.env.CREEM_TEST_SIX, process.env.CREEM_TEST_UNLIMITED].includes(productId))
  ) {
    throw new ApiError(409, 'PRODUCT_UNAVAILABLE')
  }
  await lockLearner(tx, userId)
  const data = { provider: 'creem', userId, plan, arcId: arc, productId, state: 'PENDING' }
  const contract =
    (await tx.billingContract.findFirst({ where: data })) ?? (await tx.billingContract.create({ data }))
  return { reference: contract.id, productId, simulated: true }
}

export async function authorizePro(tx: Tx, userId: string, arcId: string, firstOpen: boolean) {
  await lockLearner(tx, userId)
  const { arcs, selected, cycle } = await resolveAccess(tx, userId, true)
  if (arcs.includes(arcId)) return
  if (!selected || !cycle) throw new ApiError(403, 'PRO_REQUIRED')
  if (!firstOpen || selected.plan === 'UNLIMITED') return
  const debit = await tx.effectiveAccess.updateMany({
    where: { userId, selectedId: selected.id, used: { lt: 6 } },
    data: { used: { increment: 1 } },
  })
  if (debit.count !== 1) throw new ApiError(403, 'QUOTA_EXHAUSTED')
}
