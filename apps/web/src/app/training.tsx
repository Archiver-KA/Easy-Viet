import {
  ExerciseHeader,
  Dialogue,
  Draft,
  Options,
  SentenceCheck,
  VerdictCard,
} from '@easy-viet/ui/exercise'
import { useState } from 'react'
import { request } from '@easy-viet/api-client'
import { Action, Art, Icon, Row } from '@easy-viet/ui/controls'
import type { Controller } from './student'
import { CafeMotion } from './cafe-motion'
import { index, scene, stage, wrong, type Lesson, type Run, type Verdict } from './data'

const cafeSpeakers = new Map([
  ['alex', 'Alex'],
  ['co_lan', 'Cô Lan'],
])

export function usePractice({ data, execute, go, screen, refresh }: Controller, node?: Lesson) {
  const [run, setRun] = useState<Run>()
  const [feedback, setFeedback] = useState('')
  const [note, setNote] = useState('')
  const [submitted, remember] = useState('')
  const [chosen, pick] = useState('')
  const [due, setDue] = useState('')
  const { card } = data.reviews
  if (screen === 'reviewResult')
    return (
      <>
        <section className="card mint center">
          <Icon name="check" />
          <h2>Review saved</h2>
          <p>Next review · {due}</p>
        </section>
        <Action action={() => go(card ? 'review' : 'today')}>{card ? 'Next card' : 'Go home'}</Action>
      </>
    )
  if (screen === 'word' || screen === 'review' || screen === 'recall') {
    if (!card)
      return (
        <>
          <p className="empty">No cards due. Complete lessons to collect available vocabulary.</p>
          <Action action={() => go('journeys')}>View lessons</Action>
        </>
      )
    const dict: unknown = card.word.meaningJson
    const key = data.profile.nativeLang.toLowerCase()
    const meanings =
      dict && typeof dict === 'object' && !Array.isArray(dict)
        ? (dict as Record<string, unknown>)
        : null
    const language = meanings?.[key] == null ? 'en' : key
    const meaning = meanings?.[language]
    function rate(rating: 'again' | 'good') {
      if (!card) return
      void execute(async () => {
        const saved = await request<{ dueAt: string }>('reviews', {
          cardId: card.cardId,
          revision: card.revision,
          rating,
        })
        setDue(new Date(saved.dueAt).toLocaleString())
        await refresh()
        go('reviewResult')
      })
    }
    return (
      <>
        <small>{data.reviews.due} due</small>
        <div className="card yellow center">
          <h1 lang="vi">{card.word.wordVi}</h1>
          {screen !== 'review' && (
            <p lang={typeof meaning === 'string' ? language : 'en'}>
              {typeof meaning === 'string' ? meaning : 'Translation unavailable'}
            </p>
          )}
          {screen === 'word' && (
            <>
              <p>{card.word.ipa}</p>
              <p>{card.word.tonePattern}</p>
            </>
          )}
        </div>
        {screen === 'review' ? (
          <Action action={() => go('recall')}>Show meaning</Action>
        ) : (
          <>
            {screen === 'recall' && <Row icon="book" title="Word detail" action={() => go('word')} />}
            <div className="pair">
              <Action secondary action={() => rate('again')}>
                Again
              </Action>
              <Action action={() => rate('good')}>Got it</Action>
            </div>
          </>
        )}
      </>
    )
  }
  if (!node) return <Action action={() => go('journeys')}>Browse lessons</Action>
  const saved = data.home.saved.some((s) => s.nodeId === node.id)
  const pending = data.home.progress.find((p) => p.nodeId === node.id)?.runs[0]
  const count = node.progress?.attempts ?? 0
  const open = (number: number) =>
    void execute(async () => {
      const next = await request<Run>('attempts', { nodeId: node.id, version: node.version, number })
      setRun(next)
      pick('')
      setFeedback('')
      setNote('')
      await refresh()
      go(stage(next))
    })
  if (screen === 'lesson' || screen === 'sessions') {
    const total = node.slideCount / 6
    return (
      <>
        {screen === 'lesson' && (
          <div className="card mint">
            <span className="pill">
              {node.cefrLevel} · {node.accessTier}
            </span>
            <Art scene={scene(node.id)} />
          </div>
        )}
        <h2 lang="vi">{node.titleVi}</h2>
        <small>
          Pass at {node.passThresholdPct}%{count ? ' · Best ' + node.progress?.bestScorePct + '%' : ''}
        </small>
        <Action action={() => open(pending?.number ?? count + 1)}>
          {pending ? 'Resume lesson' : count ? 'Practise again' : 'Start lesson'}
        </Action>
        {count > 0 && (
          <Action secondary action={() => open(count)}>
            Last result
          </Action>
        )}
        {screen === 'lesson' ? (
          <>
            <Row
              title={total + ' sessions'}
              detail={node.slideCount + ' slides'}
              icon="list"
              action={() => go('sessions')}
            />
            <Row
              title={saved ? 'Remove from saved' : 'Save lesson'}
              icon="bookmark"
              active={saved}
              action={() =>
                void execute(async () => {
                  await request('saved', { nodeId: node.id, saved: !saved })
                  await refresh()
                })
              }
            />
            <Row icon="cards" title="Vocabulary" action={() => go('review')} />
          </>
        ) : (
          Array.from({ length: total }, (_, i) => (
            <div key={i} className="card between">
              <strong>Session {i + 1}</strong>
              <span>
                {pending
                  ? pending.cursor >= (i + 1) * 6
                    ? 'Completed'
                    : Math.floor(pending.cursor / 6) === i
                      ? 'In progress'
                      : 'Upcoming'
                  : count
                    ? 'Completed'
                    : 'Upcoming'}
              </span>
            </div>
          ))
        )}
      </>
    )
  }
  if (!run || run.nodeId !== node.id)
    return <Action action={() => go('lesson')}>Return to lesson</Action>
  const { result, step, attemptId, version, number, revision, nodeId } = run
  const hint = note && (
    <aside className="card" lang="vi">
      {note}
    </aside>
  )
  if (result)
    return (
      <>
        {hint}
        <section className={'card center ' + (result.lastPassed ? 'mint' : 'yellow')}>
          <Icon name={result.lastPassed ? 'award' : 'repeat'} />
          <h2>{result.lastPassed ? 'Lesson passed' : 'Keep practising'}</h2>
          <h1>{result.lastScorePct}%</h1>
          <p>
            {result.units / 10} / {result.maxUnits / 10} points
          </p>
          <small>
            Best {result.bestScorePct}% · Pass at {result.threshold}%
          </small>
        </section>
        <Action action={() => go(result.lastPassed ? 'review' : 'lesson')}>
          {result.lastPassed ? 'Review vocabulary' : 'Back to lesson'}
        </Action>
        <Action secondary action={() => go('progress')}>
          View progress
        </Action>
      </>
    )
  if (!step) return null
  const cafeIntro =
    nodeId === 'node_sg_l1_cafe_intro' &&
    node.accessTier === 'FREE' &&
    step.slideId === 'P001-S01' &&
    step.type === 'IntroSceneSlide'
  const position = index(run)
  const offset = (Number(step.slideId.slice(1, 4)) - 1) * 6 + position
  const choice = step.choices.find((c) => c.id === chosen)
  const answer = (optionId: string | null) =>
    void execute(async () => {
      const identity = { nodeId, version, number }
      const verdict = await request<Verdict>('answers', {
        ...identity,
        attemptId,
        revision,
        slideId: step.slideId,
        optionId,
      })
      remember(step.choices.find((c) => c.id === optionId)?.textVi ?? '')
      setNote(verdict.correct === null ? (verdict.feedback ?? '') : '')
      if (verdict.correct === false) {
        setRun({ ...run, revision: verdict.revision })
        setFeedback(verdict.feedback ?? 'Try another answer.')
        go(wrong[position])
        return
      }
      const next = await request<Run>('attempts', identity)
      setRun(next)
      setFeedback(verdict.feedback ?? '')
      pick('')
      if (position === 5 || next.result) await refresh()
      go(verdict.correct === true ? 'correct' : stage(next))
    })
  if (screen === 'correct' || wrong.some((s) => s === screen)) {
    const ok = screen === 'correct'
    return (
      <VerdictCard
        ok={ok}
        choice={submitted}
        message={feedback}
        proceed={() => {
          pick('')
          go(stage(run))
        }}
      />
    )
  }
  return (
    <>
      <small lang="vi">{node.titleVi}</small>
      {hint}
      <ExerciseHeader
        title={step.titleVi}
        type={step.type}
        position={offset + 1}
        total={node.slideCount}
      />
      {cafeIntro && <CafeMotion />}
      <Dialogue lines={step.dialogue} names={cafeIntro ? cafeSpeakers : undefined} />
      {step.choices.length ? (
        screen === 'sentence' && choice ? (
          <SentenceCheck
            prompt={step.promptVi!}
            sentence={choice.textVi}
            submit={() => answer(choice.id)}
            reset={() => {
              pick('')
              go('order')
            }}
          />
        ) : (
          <Options
            prompt={step.promptVi!}
            choices={step.choices}
            choose={(id) => {
              if (position === 4) {
                pick(id)
                go('sentence')
              } else answer(id)
            }}
          />
        )
      ) : (
        <>
          {step.promptVi && <Draft key={step.slideId} prompt={step.promptVi} />}
          <Action action={() => answer(null)}>
            {offset + 1 === node.slideCount ? 'Finish lesson' : 'Continue'}
          </Action>
        </>
      )}
    </>
  )
}
