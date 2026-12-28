import { bookmarkInput, calendarInput, reviewInput, check } from '@easy-viet/contracts'
import { schedule } from '@easy-viet/learning-core'
import { ApiError, type Tx } from './http'
import { published } from './learning'

export async function save(tx: Tx, userId: string, raw: unknown) {
  const { nodeId, saved } = bookmarkInput(raw)
  if (saved) {
    if (!(await tx.mapNode.findFirst({ where: { id: nodeId, ...published }, select: { id: true } })))
      throw new ApiError(404, 'NOT_FOUND')
    await tx.savedNode.createMany({ data: [{ nodeId, userId }], skipDuplicates: true })
  } else await tx.savedNode.deleteMany({ where: { userId, nodeId } })
  return { nodeId, saved }
}

export async function due(tx: Tx, userId: string) {
  const where = { userId, dueDate: { lte: new Date() } }
  const card = await tx.userVocabCard.findFirst({
    where,
    orderBy: [{ dueDate: 'asc' }, { id: 'asc' }],
    select: {
      id: true,
      reps: true,
      dueDate: true,
      vocab: {
        select: { wordVi: true, ipa: true, tonePattern: true, meaningJson: true, audioUrl: true },
      },
    },
  })
  return {
    due: await tx.userVocabCard.count({ where }),
    card: card && { cardId: card.id, revision: card.reps, dueAt: card.dueDate, word: card.vocab },
  }
}

export async function review(tx: Tx, userId: string, raw: unknown) {
  const { cardId, revision, rating } = reviewInput(raw)
  const rows = await tx.$queryRaw<{ id: string }[]>`SELECT id FROM easy_viet."UserVocabCard"
   WHERE id=${cardId} AND "userId"=${userId} FOR UPDATE`
  if (!rows.length) throw new ApiError(404, 'NOT_FOUND')
  const card = await tx.userVocabCard.findUniqueOrThrow({ where: { id: cardId } })
  const prior = await tx.cardReview.findUnique({ where: { cardId_revision: { cardId, revision } } })
  if (prior) {
    if (prior.rating !== rating) throw new ApiError(409, 'REVISION_CONFLICT')
    return { cardId, revision: revision + 1, dueAt: prior.dueAt }
  }
  if (card.reps !== revision) throw new ApiError(409, 'STALE_REVIEW')
  const now = new Date()
  if (card.dueDate > now) throw new ApiError(409, 'NOT_DUE')
  if (card.reps > 0 && !card.lastReviewAt) throw new ApiError(409, 'REVIEW_HISTORY_REQUIRED')
  const next = schedule(card, rating, now)
  await tx.cardReview.create({
    data: { cardId, revision, rating, reviewedAt: now, dueAt: next.dueDate },
  })
  await tx.userVocabCard.update({ where: { id: cardId, reps: revision, userId }, data: next })
  return { cardId, revision: next.reps, dueAt: next.dueDate }
}

export async function dashboard(tx: Tx, userId: string, params: URLSearchParams) {
  const { tz, month } = calendarInput(params)
  const zones = await tx.$queryRaw<
    { name: string }[]
  >`SELECT name FROM pg_timezone_names WHERE name=${tz}`
  check(zones.length === 1)
  // Read successful session boundaries, not HTTP calls, as completed sessions.
  // Timestamp(3) values in this schema are stored in UTC.
  const days = await tx.$queryRaw`
 WITH activity AS (
  SELECT s."submittedAt" AS stamp, 'study' AS kind,
    (s."slideId" LIKE '%-S06' AND s.correct IS NOT FALSE)::int AS completed
  FROM easy_viet."LearningSubmission" s
  JOIN easy_viet."LearningAttempt" a ON a.id=s."attemptId"
  JOIN easy_viet."UserNodeProgress" p ON p.id=a."progressId"
  WHERE p."userId"=${userId}
  UNION ALL SELECT r."reviewedAt",'review',0 FROM easy_viet."CardReview" r
  JOIN easy_viet."UserVocabCard" c ON c.id=r."cardId" WHERE c."userId"=${userId}
  UNION ALL SELECT "dueDate",'due',0 FROM easy_viet."UserVocabCard" WHERE "userId"=${userId}
 ), local_days AS (
  SELECT to_char(stamp AT TIME ZONE 'UTC' AT TIME ZONE ${tz},'YYYY-MM-DD') AS day,kind,completed FROM activity
 )
 SELECT day, sum(completed)::int AS sessions, bool_or(kind='study') AS studied,
   (count(*) FILTER (WHERE kind='review'))::int AS reviewed,
   (count(*) FILTER (WHERE kind='due'))::int AS scheduled
 FROM local_days WHERE left(day,7)=${month} GROUP BY day ORDER BY day`
  const saved = await tx.savedNode.findMany({
    where: { userId, node: published },
    orderBy: { nodeId: 'asc' },
    select: { nodeId: true },
  })
  const progress = await tx.userNodeProgress.findMany({
    where: { userId, node: published },
    orderBy: { nodeId: 'asc' },
    select: {
      nodeId: true,
      bestScorePct: true,
      attempts: true,
      isPassed: true,
      runs: { where: { finishedAt: null }, select: { number: true, cursor: true } },
    },
  })
  const dueCount = await tx.userVocabCard.count({ where: { userId, dueDate: { lte: new Date() } } })
  const notifications = [
    ...(dueCount ? [{ kind: 'review', count: dueCount }] : []),
    ...progress.filter((p) => p.runs.length).map((p) => ({ kind: 'resume', nodeId: p.nodeId })),
  ]
  return { month, timeZone: tz, days, saved, progress, dueCount, notifications }
}
