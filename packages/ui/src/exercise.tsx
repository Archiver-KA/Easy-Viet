import { Action, Icon } from './controls'

type Choice = { id: string; textVi: string }
type Line = { speakerId: string; textVi: string }

// The host provides only the public step. There is no key or scoring state here.
export function ExerciseHeader({
  title,
  position,
  total,
  type,
}: {
  title: string
  position: number
  total: number
  type: string
}) {
  const session = Math.ceil(position / 6)
  const step = ((position - 1) % 6) + 1
  const activity =
    type === 'ToneVisualizerSlide'
      ? 'Tone marks'
      : type === 'PronounMapSlide'
        ? 'Forms of address'
        : type === 'SummaryScoreSlide'
          ? 'Summary'
          : type === 'IntroSceneSlide'
            ? 'Conversation'
            : 'Practice'
  return (
    <div className="task-head">
      <div className="between">
        <small>
          Session {session} of {total / 6}
        </small>
        <small>Step {step} of 6</small>
      </div>
      <div
        role="progressbar"
        aria-label="Lesson progress"
        aria-valuemin={0}
        aria-valuemax={total}
        aria-valuenow={position}
        aria-valuetext={position + ' of ' + total}
        className="task-meter"
      >
        {Array.from({ length: 6 }, (_, i) => (
          <span key={i} data-current={i + 1 === step} data-done={i + 1 < step} />
        ))}
      </div>
      <small>{activity}</small>
      <h2 lang="vi">{title}</h2>
    </div>
  )
}

export function Dialogue({
  lines,
  names,
}: {
  lines: readonly Line[]
  names?: ReadonlyMap<string, string>
}) {
  if (!lines.length) return null
  return (
    <section className="task-dialogue" aria-label="Dialogue" lang="vi">
      {lines.map((line, i) => (
        <div key={i} className={'speech' + (line.speakerId === lines[0].speakerId ? '' : ' mint')}>
          <small>{names?.get(line.speakerId) ?? line.speakerId.replaceAll('_', ' ')}</small>
          {line.textVi}
        </div>
      ))}
    </section>
  )
}

export function Options({
  prompt,
  choices,
  choose,
}: {
  prompt: string
  choices: readonly Choice[]
  choose: (id: string) => void
}) {
  const seen = new Set<string>()
  const visible = choices.filter((c) => {
    const text = c.textVi.normalize('NFC').trim().replace(/\s+/gu, ' ')
    if (seen.has(text)) return false
    seen.add(text)
    return true
  })
  return (
    <div className="stack" role="group" aria-label={prompt} lang="vi">
      <strong>{prompt}</strong>
      <div className="answers stack">
        {visible.map((c, i) => (
          <button type="button" key={c.id} onClick={() => choose(c.id)}>
            <b>{String.fromCharCode(65 + i)}</b>
            <span>{c.textVi}</span>
          </button>
        ))}
      </div>
    </div>
  )
}

export function SentenceCheck({
  prompt,
  sentence,
  submit,
  reset,
}: {
  prompt: string
  sentence: string
  submit: () => void
  reset: () => void
}) {
  return (
    <>
      <strong lang="vi">{prompt}</strong>
      <div className="card purple stack" aria-live="polite">
        <small>Your sentence</small>
        <strong lang="vi">{sentence}</strong>
      </div>
      <Action action={submit}>Check sentence</Action>
      <Action secondary action={reset}>
        Choose again
      </Action>
    </>
  )
}

export function Draft({ prompt }: { prompt: string }) {
  return (
    <label className="stack task-draft">
      <strong lang="vi">{prompt}</strong>
      <small>Optional practice · Your draft stays on this screen and is not graded.</small>
      <textarea lang="vi" rows={4} autoComplete="off" spellCheck={false} />
    </label>
  )
}

export function VerdictCard({
  ok,
  choice,
  message,
  proceed,
}: {
  ok: boolean
  choice: string
  message: string
  proceed: () => void
}) {
  return (
    <>
      <div role="status" className={'card stack task-verdict ' + (ok ? 'mint' : 'error')}>
        <h2>
          <Icon name={ok ? 'check' : 'repeat'} />
          {ok ? 'Correct' : 'Try again'}
        </h2>
        {choice && (
          <div>
            <small>Your answer</small>
            <p lang="vi">{choice}</p>
          </div>
        )}
        {message && <p lang="vi">{message}</p>}
      </div>
      <Action action={proceed}>{ok ? 'Continue' : 'Retry'}</Action>
    </>
  )
}
