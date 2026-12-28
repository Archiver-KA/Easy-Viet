import { authorizePro } from './membership'
import { version, decode } from './content'
import { answerInput, openInput, InvalidInput, type OpenInput } from '@easy-viet/contracts'
import { advance } from '@easy-viet/learning-core'
import { ApiError, type Tx } from './http'

export const published = { isPublished: true, releasePhase: 'v1.0', arc: { isPublished: true } } as const
const ordered = {
  orderBy: { orderIndex: 'asc' },
  select: {
    orderIndex: true,
    slideType: true,
    contentJson: true,
    maxPoints: true,
  },
} as const
export async function catalog(tx: Tx, userId: string) {
  const nodes = await tx.mapNode.findMany({
    where: published,
    orderBy: { id: 'asc' },
    select: {
      id: true,
      titleVi: true,
      accessTier: true,
      parentId: true,
      cefrLevel: true,
      passThresholdPct: true,
      maxScore: true,
      arcId: true,
      slides: ordered,
      userProgress: {
        where: { userId },
        select: { attempts: true, bestScorePct: true, isPassed: true },
      },
    },
  })
  return {
    nodes: nodes.map(({ slides, userProgress, maxScore, ...node }) => {
      const lesson = { id: node.id, slides, maxScore }
      return {
        ...node,
        version: version(lesson),
        slideCount: slides.length,
        progress: userProgress[0] ?? null,
      }
    }),
  }
}

async function eligible(tx: Tx, userId: string, input: OpenInput) {
  const { nodeId } = input
  // Fixed order for all writers. Serialize creation of the first progress row
  // too. Lock the published arc against concurrent withdrawal.
  const found = await tx.$queryRaw<{ id: string }[]>`
    SELECT n.id FROM easy_viet."MapNode" n JOIN easy_viet."StoryArc" a ON a.id=n."arcId"
    WHERE n.id=${nodeId} AND n."isPublished" AND a."isPublished" AND n."releasePhase"='v1.0'
    FOR UPDATE OF n FOR SHARE OF a`
  if (!found.length) throw new ApiError(404, 'NOT_FOUND')
  const node = await tx.mapNode.findUniqueOrThrow({
    where: { id: nodeId },
    include: { slides: ordered },
  })
  if (node.parentId) {
    const passed = await tx.$queryRaw<{ id: string }[]>`
      SELECT p.id FROM easy_viet."MapNode" parent
      JOIN easy_viet."UserNodeProgress" p ON p."nodeId"=parent.id
      WHERE parent.id=${node.parentId} AND p."userId"=${userId}
        AND p."bestScorePct">=parent."passThresholdPct" AND p."isPassed"
      FOR SHARE OF parent,p`
    if (!passed.length) throw new ApiError(403, 'PARENT_REQUIRED')
  }
  const progress = await tx.userNodeProgress.findUnique({ where: { userId_nodeId: { userId, nodeId } } })
  if (node.accessTier === 'PRO') await authorizePro(tx, userId, node.arcId, !progress)
  if (input.version !== version(node)) throw new ApiError(409, 'CONTENT_CHANGED')
  let steps
  try {
    steps = decode(node)
  } catch (e) {
    if (e instanceof InvalidInput) throw new ApiError(409, 'CONTENT_UNAVAILABLE')
    throw e
  }

  return { progress, steps, node }
}

export async function open(tx: Tx, userId: string, raw: unknown) {
  const input = openInput(raw)
  const { progress, steps, node } = await eligible(tx, userId, input)
  const { number, nodeId, version } = input
  if (number > (progress?.attempts ?? 0) + 1) throw new ApiError(409, 'OUT_OF_ORDER')
  const owner = progress ?? (await tx.userNodeProgress.create({ data: { userId, nodeId } }))
  const key = { progressId: owner.id, number }
  let run = await tx.learningAttempt.findUnique({ where: { progressId_number: key } })
  if (!run) {
    if (number !== owner.attempts + 1) throw new ApiError(409, 'OUT_OF_ORDER')
    run = await tx.learningAttempt.create({ data: { ...key, version } })
  }
  if (run.version !== version) throw new ApiError(409, 'CONTENT_CHANGED')
  const lastScorePct = Math.floor((run.units * 100) / node.maxScore)
  return {
    nodeId,
    version,
    number,
    attemptId: run.id,
    revision: run.revision,
    step: run.finishedAt ? null : steps[run.cursor].view,
    result: run.finishedAt
      ? {
          units: run.units,
          maxUnits: node.maxScore,
          lastScorePct,
          lastPassed: lastScorePct >= node.passThresholdPct,
          bestScorePct: owner.bestScorePct,
          threshold: node.passThresholdPct,
          isPassed: owner.isPassed,
        }
      : null,
  }
}

export async function submit(tx: Tx, userId: string, raw: unknown) {
  const input = answerInput(raw)
  const { progress, steps } = await eligible(tx, userId, input)
  if (!progress) throw new ApiError(409, 'NOT_STARTED')
  const { number, revision, slideId, optionId } = input
  const run = await tx.learningAttempt.findUnique({
    where: { progressId_number: { progressId: progress.id, number } },
  })
  if (!run || run.id !== input.attemptId || run.version !== input.version)
    throw new ApiError(409, 'STALE_ATTEMPT')
  if (revision < run.revision) {
    const prior = await tx.learningSubmission.findUnique({
      where: { attemptId_revision: { attemptId: run.id, revision } },
    })
    if (!prior || prior.slideId !== slideId || prior.optionId !== optionId) {
      throw new ApiError(409, 'REVISION_CONFLICT')
    }
    return {
      revision: revision + 1,
      correct: prior.correct,
      feedback: steps.find((s) => s.view.slideId === slideId)!.feedback,
    }
  }
  if (run.finishedAt || number !== progress.attempts + 1 || revision !== run.revision) {
    throw new ApiError(409, 'OUT_OF_ORDER')
  }
  const step = steps[run.cursor]
  if (step.view.slideId !== slideId) throw new ApiError(409, 'WRONG_STEP')
  if (step.answer === null ? optionId !== null : !step.view.choices.some((o) => o.id === optionId)) {
    throw new InvalidInput()
  }
  const correct = step.answer === null ? null : optionId === step.answer
  const next = advance(run, step.maxPoints, correct)
  const done = next.cursor === steps.length
  await tx.learningSubmission.create({
    data: { attemptId: run.id, revision, slideId, optionId, correct },
  })
  await tx.learningAttempt.update({
    where: { id: run.id, revision, finishedAt: null },
    data: { ...next, finishedAt: done ? new Date() : null },
  })
  if (done) {
    // Only approved runtime entries from this introduction node can create cards.
    const words = await tx.vocabItem.findMany({
      where: { introducedInNodeId: input.nodeId },
      select: { id: true },
    })
    if (words.length)
      await tx.userVocabCard.createMany({
        data: words.map(({ id }) => ({ userId, vocabId: id })),
        skipDuplicates: true,
      })
    // The DB trigger owns integer percent, mastery and completion timestamp.
    await tx.userNodeProgress.update({
      where: { id: progress.id, attempts: number - 1 },
      data: { attempts: number, bestScore: Math.max(progress.bestScore, next.units) },
    })
  }
  return { revision: next.revision, correct, feedback: step.feedback }
}
