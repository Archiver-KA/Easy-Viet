// Integer tenths throughout. On transport replay the caller returns the old
// receipt without invoking this transition.
export function advance(
  state: { cursor: number; mistakes: number; units: number; revision: number },
  maxPoints: number,
  correct: boolean | null,
) {
  if ((maxPoints !== 0 && maxPoints !== 10) || (correct === null && maxPoints !== 0)) {
    throw new RangeError('Unsupported scoring unit')
  }
  const revision = state.revision + 1
  if (correct === false) {
    return { revision, cursor: state.cursor, mistakes: state.mistakes + 1, units: state.units }
  }
  return {
    revision,
    cursor: state.cursor + 1,
    mistakes: 0,
    units: state.units + Math.max(0, maxPoints - state.mistakes),
  }
}

import { fsrs, Rating, State } from 'ts-fsrs'

const scheduler = fsrs({ enable_fuzz: false })
export function schedule(
  card: {
    dueDate: Date
    lastReviewAt: Date | null
    learningSteps: number
    stability: number
    difficulty: number
    scheduledDays: number
    reps: number
    lapses: number
    fsrsState: number
  },
  rating: 'again' | 'good',
  now: Date,
) {
  const { card: next } = scheduler.next(
    {
      due: card.dueDate,
      last_review: card.lastReviewAt ?? undefined,
      learning_steps: card.learningSteps,
      stability: card.stability,
      difficulty: card.difficulty,
      scheduled_days: card.scheduledDays,
      reps: card.reps,
      lapses: card.lapses,
      state: card.fsrsState as State,
    },
    now,
    rating === 'again' ? Rating.Again : Rating.Good,
  )
  return {
    learningSteps: next.learning_steps,
    lastReviewAt: now,
    dueDate: next.due,
    elapsedDays: card.lastReviewAt
      ? Math.floor((now.getTime() - card.lastReviewAt.getTime()) / 86400000)
      : 0,
    stability: next.stability,
    difficulty: next.difficulty,
    scheduledDays: next.scheduled_days,
    reps: next.reps,
    lapses: next.lapses,
    fsrsState: next.state,
  }
}
