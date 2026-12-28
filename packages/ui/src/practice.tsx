import { Action, Art, Icon, Row } from './controls'
import type { Screen, View } from './model'
export const steps = [
  ['dialogue', 'Dialogue'],
  ['tone', 'Tone marks'],
  ['menu', 'Menu'],
  ['request', 'Request'],
  ['order', 'Word order'],
  ['transfer', 'New request'],
] as const
const retries: Partial<Record<Screen, Screen>> = {
  retry: 'tone',
  menuRetry: 'menu',
  requestRetry: 'request',
  orderRetry: 'order',
  transferRetry: 'transfer',
}
export function Practice(v: View) {
  const { screen, go, lesson, choice, answer, feedback, placed, bank, clear, place } = v
  const retry = retries[screen]
  const node = retry ?? (screen === 'correct' ? 'tone' : screen === 'sentence' ? 'order' : screen)
  const index = steps.findIndex(([id]) => id === node)
  const task = lesson.tasks[index]
  const success = screen === 'correct'
  return (
    <div className="stack exercise">
      <div className="between">
        <progress aria-label="Practice step" max={steps.length} value={index + 1} />
        <b>
          {index + 1} / {steps.length}
        </b>
      </div>
      <section className="card purple stack" lang="vi">
        <small>{task.title}</small>
        {node === 'dialogue' ? (
          <>
            <Art scene="pho" />
            <button className="pill" onClick={() => go('word')}>
              {v.word}
            </button>
          </>
        ) : (
          <h2>{task.prompt}</h2>
        )}
        {node === 'tone' && <strong className="specimen">phở</strong>}
      </section>
      {node === 'dialogue' ? (
        <>
          {lesson.dialogue.map((text, i) => (
            <p className={i % 2 ? 'speech' : 'speech mint'} key={i} lang="vi">
              {text}
            </p>
          ))}
          <Action action={() => go('tone')}>Continue</Action>
        </>
      ) : retry || success ? (
        <>
          <div className={'card stack ' + (success ? 'mint' : 'error')} role="status">
            <h2>
              <Icon name={success ? 'check' : 'repeat'} />
              {success ? 'That’s right!' : 'Try again'}
            </h2>
            <strong lang="vi">{choice}</strong>
            <p lang="vi">{feedback}</p>
          </div>
          <Action action={() => go(retry ?? 'menu')}>{retry ? 'Try again' : 'Continue'}</Action>
        </>
      ) : node === 'order' ? (
        <>
          <div className="tray mint" aria-live="polite">
            {placed.length
              ? placed.map((w, i) => (
                  <button key={i} onClick={clear}>
                    {w}
                  </button>
                ))
              : 'Choose a phrase below.'}
          </div>
          <div className="bank">
            {bank.map((w, i) => (
              <button key={i} disabled={placed.includes(w)} onClick={() => place(w)}>
                {w}
              </button>
            ))}
          </div>
          {placed.length > 0 && <button onClick={clear}>Reset sentence</button>}
          {screen === 'sentence' && <Action action={() => go('transfer')}>Check sentence</Action>}
        </>
      ) : (
        <>
          <div className={node === 'tone' ? 'answers two' : 'answers'}>
            {task.choices.map((text, i) => (
              <button key={i} onClick={() => answer(text)} lang="vi">
                <b>{String.fromCharCode(65 + i)}</b>
                {text}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
export function Learning(v: View) {
  const { screen, go, lesson } = v
  if (screen === 'lesson')
    return (
      <>
        <div className="card mint">
          <span className="pill">
            {lesson.level} · {lesson.tier}
          </span>
          <Art scene="pho" />
        </div>
        <h2 lang="vi">{lesson.title}</h2>
        <Row
          title={lesson.sessions + ' sessions'}
          detail={lesson.slides + ' slides · ' + lesson.words + ' new words'}
          icon="list"
          action={() => go('sessions')}
        />
        <Row title="Vocabulary" icon="cards" action={() => go('review')} />
        <Action action={() => go('dialogue')}>Start session</Action>
      </>
    )
  if (screen === 'sessions')
    return (
      <>
        <h2 lang="vi">{lesson.theme}</h2>
        {steps.map(([id, s], i) => (
          <Row
            key={id}
            title={s}
            detail={lesson.tasks[i].title}
            icon="book"
            action={() => go(id)}
          />
        ))}
      </>
    )
  if (screen === 'again' || screen === 'passed') {
    const pass = screen === 'passed'
    return (
      <>
        <div className={'card center ' + (pass ? 'mint' : 'yellow')}>
          <Icon name={pass ? 'award' : 'repeat'} />
          <strong className="specimen">{v.lastScore}%</strong>
          <p>Target {lesson.threshold}%</p>
          <h2>{pass ? 'Passed' : 'Keep practicing'}</h2>
        </div>
        <Action action={() => go(pass ? 'review' : 'dialogue')}>
          {pass ? 'Review vocabulary' : 'Retry lesson'}
        </Action>
        <Action secondary action={() => go('lesson')}>
          Back to my learning
        </Action>
      </>
    )
  }
  if (screen === 'reviewResult')
    return (
      <>
        <div className="card center mint">
          <Icon name="check" />
          <h2>1 of {v.reviewTotal}</h2>Cards reviewed
        </div>
        <Action action={() => go('review')}>Review again</Action>
        <Action secondary action={() => go('today')}>
          Go home
        </Action>
      </>
    )
  if (['review', 'recall', 'word'].includes(screen)) {
    const reveal = screen !== 'review'
    return (
      <>
        <progress aria-label="Review progress" value={1} max={v.reviewTotal} />
        <button className="card center yellow" onClick={() => go(reveal ? 'review' : 'recall')}>
          <Art scene="pho" />
          <strong className="specimen" lang="vi">
            {v.word}
          </strong>
          <span>{reveal ? v.explanation : 'Tap to reveal'}</span>
        </button>
        {screen === 'word' ? (
          <Action action={() => go('dialogue')}>Return to dialogue</Action>
        ) : reveal ? (
          <div className="pair">
            <Action secondary action={() => go('review')}>
              Again
            </Action>
            <Action action={() => go('reviewResult')}>Got it</Action>
          </div>
        ) : (
          <Action action={() => go('recall')}>Show meaning</Action>
        )}
      </>
    )
  }
  return <Practice {...v} />
}
