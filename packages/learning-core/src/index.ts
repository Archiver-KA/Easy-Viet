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

type Activity = {
  day: string
  stamp: Date
  midnight: Date
  kind: 'study' | 'review' | 'due'
  completed: boolean
  first: boolean
}
function emptyDay(day: string) {
  return { day, sessions: 0, studied: false, reviewed: 0, scheduled: 0, xp: 0, elapsed: 0 }
}

// Server timestamps sorted across devices. Calendar boundaries are resolved
// by PostgreSQL in the same IANA zone as the rest of the dashboard.
export function studyMetrics(events: Activity[], today: string, month: string) {
  const calendar = new Map<string, ReturnType<typeof emptyDay>>()
  let previous: Activity | undefined
  for (const event of events) {
    const current = calendar.get(event.day) ?? emptyDay(event.day)
    calendar.set(event.day, current)
    if (event.kind === 'due') {
      current.scheduled++
      continue
    }
    if (event.kind === 'review') {
      current.reviewed++
      if (event.first) current.xp += 2
    } else {
      current.studied = true
      if (event.completed) {
        current.sessions++
        if (event.first) current.xp += 10
      }
    }
    if (previous) {
      const gap = +event.stamp - +previous.stamp
      if (gap > 0 && gap <= 120000) {
        const before =
          previous.day === event.day ? 0 : Math.max(0, Math.min(gap, +event.midnight - +previous.stamp))
        calendar.get(previous.day)!.elapsed += before
        current.elapsed += gap - before
      }
    }
    previous = event
  }
  let xpTotal = 0,
    elapsed = 0,
    monthXp = 0,
    monthElapsed = 0
  const days = []
  for (const { elapsed: ms, ...day } of calendar.values()) {
    xpTotal += day.xp
    elapsed += ms
    if (day.day.startsWith(month + '-')) {
      monthXp += day.xp
      monthElapsed += ms
      days.push({ ...day, studyMinutes: Math.floor(ms / 60000) })
    }
  }
  const qualifies = (date: string) => {
    const day = calendar.get(date)
    return day && day.sessions + day.reviewed > 0
  }
  // Walk civil date labels in UTC, independent of 23/25-hour local days.
  let cursor = Date.parse(today + 'T00:00:00Z')
  if (!qualifies(today)) cursor -= 86400000
  let streakDays = 0
  while (qualifies(new Date(cursor).toISOString().slice(0, 10))) {
    streakDays++
    cursor -= 86400000
  }
  return {
    days: days.sort((a, b) => a.day.localeCompare(b.day)),
    xpTotal,
    streakDays,
    studyMinutes: Math.floor(elapsed / 60000),
    monthXp,
    monthStudyMinutes: Math.floor(monthElapsed / 60000),
  }
}
