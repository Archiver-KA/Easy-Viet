// Browser-only design fixture. No token, grant, score or unlock is persisted.
import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { LearningView } from '../../packages/ui/src/view'
import { screens, type View, type Screen, type Theme } from '../../packages/ui/src/model'
import source from '../../content/lessons/nodes/node_hn_l2_order_pho.json'

const session = source.sessions[0]
const { node } = source
const lesson = {
  title: node.titleVi,
  level: node.cefrLevel,
  tier: node.accessTier,
  threshold: node.passThresholdPct,
  sessions: source.sessions.length,
  words: node.plannedNewVocabulary,
  slides: node.plannedSlides,
  theme: session.theme,
  dialogue: session.slides[0].dialogue.map((s) => s.textVi),
  tasks: session.slides.map((slide) => ({
    title: slide.titleVi,
    prompt: slide.interaction?.promptVi ?? '',
    choices: slide.interaction?.options.map((o) => o.textVi) ?? [],
  })),
}
const calendar: View['calendar'] = {
  year: 2025,
  month: 7,
  marked: [9, 12, 28, 29, 30, 31],
  events: [
    { day: 16, time: '09:30', title: 'Gọi tô phở bò', target: 'lesson' },
    { day: 16, time: '16:00', title: 'Review vocabulary', target: 'review' },
  ],
}
const questions = {
  tone: [1, 'correct', 'retry'],
  menu: [2, 'request', 'menuRetry'],
  request: [3, 'order', 'requestRetry'],
  transfer: [5, 'passed', 'transferRetry'],
} as const
// The fifth authored interaction is a choice in the source data. Its response is
// split into tokens for this UI demonstration only. This is not a grading rule.
const phrase = session.slides[4].interaction!.answerVi.split(' ')
const start = new URLSearchParams(location.search)
const initial = screens.find((s) => s === start.get('screen')) ?? 'today'
function Fixture() {
  const [screen, switchScreen] = useState<Screen>(initial)
  const [theme, setTheme] = useState<Theme>(start.get('theme') === 'dark' ? 'dark' : 'light')
  const [language, selectLanguage] = useState('English')
  const [voice, selectVoice] = useState('Northern Vietnamese')
  const [day, chooseDay] = useState(16)
  const [topic, selectTopic] = useState('All')
  const [search, changeSearch] = useState('')
  const [choice, setChoice] = useState('')
  const [feedback, setFeedback] = useState('')
  const [placed, setPlaced] = useState<string[]>(initial === 'sentence' ? phrase : [])
  function go(target: Screen) {
    if (!screens.includes(target) || target === screen) return
    if (target === 'order') setPlaced([])
    switchScreen(target)
    window.scrollTo(0, 0)
  }
  function answer(text: string) {
    const question = questions[screen as keyof typeof questions]
    if (!question) return
    const [index, right, wrong] = question,
      task = session.slides[index].interaction!
    const selected = task.options.find((o) => o.textVi === text)
    if (!selected) return
    setChoice(text)
    setFeedback(task.feedbackVi)
    go(selected.id === task.correctOptionId ? right : wrong)
  }
  function place(token: string) {
    if (screen !== 'order' || !phrase.includes(token) || placed.includes(token)) return
    if (token !== phrase[placed.length]) {
      setFeedback(session.slides[4].interaction!.feedbackVi)
      setChoice(token)
      go('orderRetry')
      return
    }
    const next = [...placed, token]
    setPlaced(next)
    if (next.length === phrase.length) go('sentence')
  }
  const view: View = {
    screen,
    theme,
    go,
    setTheme,
    lesson,
    day,
    chooseDay,
    calendar,
    search,
    changeSearch,
    topic,
    selectTopic,
    language,
    selectLanguage,
    voice,
    selectVoice,
    minutes: [25, 42, 32, 56, 35, 46, 34],
    best: 85,
    completed: 12,
    lastScore: screen === 'again' ? 65 : 85,
    answer,
    choice,
    feedback,
    placed,
    bank: [...phrase].reverse(),
    place,
    clear: () => {
      setPlaced([])
      go('order')
    },
    word: 'phở bò',
    explanation: 'beef noodle soup',
    reviewTotal: session.newVocabIds.length,
  }
  return <LearningView {...view} />
}
createRoot(document.getElementById('root')!).render(<Fixture />)
