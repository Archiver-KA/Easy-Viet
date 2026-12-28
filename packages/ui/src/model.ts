// IDs follow the supplied 54-state UI reference. These are presentation states only.
export const screens = [
  'launch',
  'welcome',
  'vietnam',
  'practice',
  'start',
  'opening',
  'ready',
  'login',
  'register',
  'today',
  'search',
  'calendar',
  'journeys',
  'progress',
  'notifications',
  'saved',
  'profile',
  'lesson',
  'language',
  'voice',
  'explore',
  'hanoi',
  'dialogue',
  'tone',
  'correct',
  'retry',
  'menu',
  'request',
  'order',
  'sentence',
  'passed',
  'again',
  'locked',
  'limit',
  'membership',
  'review',
  'recall',
  'time',
  'pathway',
  'appearance',
  'edit',
  'support',
  'about',
  'signout',
  'offline',
  'filter',
  'sessions',
  'word',
  'menuRetry',
  'requestRetry',
  'orderRetry',
  'transfer',
  'reviewResult',
  'transferRetry',
] as const
export type Screen = (typeof screens)[number]
export type Theme = 'light' | 'dark'
export type LessonView = {
  title: string
  level: string
  tier: string
  sessions: number
  slides: number
  words: number
  threshold: number
  theme: string
  dialogue: readonly string[]
  tasks: readonly { title: string; prompt: string; choices: readonly string[] }[]
}
export interface View {
  screen: Screen
  theme: Theme
  go: (target: Screen) => void
  setTheme: (theme: Theme) => void
  lesson: LessonView
  minutes: readonly number[]
  best: number
  lastScore: number
  completed: number
  calendar: CalendarView
  day: number
  chooseDay: (day: number) => void
  search: string
  changeSearch: (value: string) => void
  topic: string
  selectTopic: (value: string) => void
  language: string
  selectLanguage: (value: string) => void
  voice: string
  selectVoice: (value: string) => void
  answer: (choice: string) => void
  choice: string
  feedback: string
  bank: readonly string[]
  placed: readonly string[]
  place: (word: string) => void
  clear: () => void
  explanation: string
  word: string
  reviewTotal: number
}
export interface CalendarView {
  year: number
  month: number
  marked: readonly number[]
  events: readonly { day: number; title: string; time: string; target: Screen }[]
}
