import { bookmarkInput, calendarInput, reviewInput, check } from '@easy-viet/contracts'
import { schedule, studyMetrics } from '@easy-viet/learning-core'
import { ApiError, type Tx } from './http'
import { published } from './learning'

export async function save(tx: Tx, userId: string, raw: unknown) {
  const { nodeId, saved } = bookmarkInput(raw)
  if (saved) {
    // Keep publication stable until the bookmark commits.
    const visible = await tx.$queryRaw<{ id: string }[]>`
      SELECT n.id FROM easy_viet."MapNode" n JOIN easy_viet."StoryArc" a ON a.id=n."arcId"
      WHERE n.id=${nodeId} AND n."isPublished" AND a."isPublished" AND n."releasePhase"='v1.0'
      FOR SHARE OF n,a`
    if (!visible.length) throw new ApiError(404, 'NOT_FOUND')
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
  const zones = await tx.$queryRaw<{ today: string }[]>`
    SELECT to_char(statement_timestamp() AT TIME ZONE name,'YYYY-MM-DD') AS today
    FROM pg_timezone_names WHERE name=${tz}`
  check(zones.length === 1)
  const activity = await tx.$queryRaw<Parameters<typeof studyMetrics>[0]>`
   WITH activity AS (
    SELECT s."submittedAt" AS stamp,'study' AS kind,
     (s."slideId" LIKE '%-S06' AND s.correct IS NOT FALSE) AS completed,
     a.number=1 AS first
    FROM easy_viet."LearningSubmission" s
    JOIN easy_viet."LearningAttempt" a ON a.id=s."attemptId"
    JOIN easy_viet."UserNodeProgress" p ON p.id=a."progressId"
    WHERE p."userId"=${userId} AND s."submittedAt" IS NOT NULL
    UNION ALL SELECT r."reviewedAt",'review',false,r.revision=0 FROM easy_viet."CardReview" r
    JOIN easy_viet."UserVocabCard" c ON c.id=r."cardId" WHERE c."userId"=${userId}
    UNION ALL SELECT "dueDate",'due',false,false FROM easy_viet."UserVocabCard" WHERE "userId"=${userId}
   ), localized AS (
    SELECT *, (stamp AT TIME ZONE 'UTC' AT TIME ZONE ${tz})::date AS local_date FROM activity
   )
   SELECT stamp,kind,completed,first,to_char(local_date,'YYYY-MM-DD') AS day,
     local_date::timestamp AT TIME ZONE ${tz} AS midnight
   FROM localized ORDER BY stamp`
  const metrics = studyMetrics(activity, zones[0].today, month)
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
  return { month, timeZone: tz, ...metrics, saved, progress, dueCount, notifications }
}
