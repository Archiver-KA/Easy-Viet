import type { View } from './model'
import { Art, Icon, Row, Round } from './controls'
export function Header({ go, theme, setTheme, calendar, day }: View) {
  const count = calendar.events.filter((e) => e.day === day).length
  return (
    <header className="app-head">
      <button className="brand" onClick={() => go('today')}>
        <Icon name="book" />
        Easy Viet
      </button>
      <button aria-label="My profile" className="avatar" onClick={() => go('profile')}>
        A
      </button>
      <div className="greeting">
        <strong>Hello, Alex</strong>
        <small>
          {count} sessions on{' '}
          {new Date(calendar.year, calendar.month - 1, day).toLocaleDateString('en-GB', {
            day: 'numeric',
            month: 'short',
          })}
        </small>
      </div>
      <button className="wide search-link" onClick={() => go('search')}>
        <Icon name="search" />
        Search lessons and words
      </button>
      <div className="wide">
        <Round name="bookmark" label="Saved" action={() => go('saved')} />
      </div>
      <Round name="bell" label="Notifications" action={() => go('notifications')} />
      <div className="wide">
        <Round
          name={theme === 'light' ? 'moon' : 'sun'}
          label="Change appearance"
          action={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
        />
      </div>
    </header>
  )
}
export const topics = ['All', 'Food', 'Travel', 'Daily life']
export function Topics({ topic, selectTopic }: View) {
  return (
    <div className="chips" aria-label="Topics">
      {topics.map((t) => (
        <button key={t} aria-pressed={t === topic} onClick={() => selectTopic(t)}>
          {t}
        </button>
      ))}
    </div>
  )
}
export const destinations = [
  {
    name: 'Cà phê sữa đá',
    topic: 'Food',
    place: 'Sài Gòn',
    scene: 'coffee',
    color: 'purple',
    target: 'explore',
  },
  {
    name: 'Phố cổ',
    topic: 'Daily life',
    place: 'Hà Nội',
    scene: 'town',
    color: 'mint',
    target: 'hanoi',
  },
  {
    name: 'Vịnh Hạ Long',
    topic: 'Travel',
    place: 'Quảng Ninh',
    scene: 'bay',
    color: 'yellow',
    target: 'explore',
  },
] as const
export function Tiles({ go, topic }: View) {
  return (
    <div className="tiles">
      {destinations
        .filter((d) => topic === 'All' || d.topic === topic)
        .map((d) => (
          <button key={d.name} className={'tile ' + d.color} onClick={() => go(d.target)}>
            <small>{d.place}</small>
            <strong>{d.name}</strong>
            <Art scene={d.scene} />
            <Icon name="up" />
          </button>
        ))}
    </div>
  )
}
export function Stats({ go, minutes, completed, best, screen }: View) {
  const hours = Number((minutes.reduce((a, b) => a + b, 0) / 60).toFixed(1))
  const home = screen === 'today'
  return (
    <div className="pair">
      {(['pathway', 'time'] as const).map((id, i) => (
        <button key={id} className={'stat ' + (i ? 'yellow' : 'mint')} onClick={() => go(id)}>
          <span>
            <Icon name={i ? 'clock' : 'book'} />
            {i ? 'Hours' : home ? 'Hà Nội' : 'Sessions'}
          </span>
          <strong>{i ? hours : home ? best + '%' : completed}</strong>
          {home ? (
            <>
              {i ? (
                <span className="spark" aria-hidden="true">
                  {minutes.map((m, day) => (
                    <i key={day} style={{ height: (100 * m) / Math.max(1, ...minutes) + '%' }} />
                  ))}
                </span>
              ) : (
                <progress aria-label="Best lesson score" value={best} max={100} />
              )}
              <small>{i ? 'This week' : 'Best lesson score'}</small>
            </>
          ) : (
            <Icon name="up" />
          )}
        </button>
      ))}
    </div>
  )
}
export function Schedule({ calendar, day, go }: Pick<View, 'calendar' | 'day' | 'go'>) {
  const list = calendar.events.filter((e) => e.day === day)
  return (
    <div className="stack">
      {list.length ? (
        list.map((e) => (
          <Row
            key={e.time}
            icon={e.target === 'review' ? 'cards' : 'book'}
            title={e.title}
            detail={e.time}
            action={() => go(e.target)}
          />
        ))
      ) : (
        <p className="empty">No sessions scheduled.</p>
      )}
    </div>
  )
}
export function Today(view: View) {
  const { go, lesson, reviewTotal } = view
  return (
    <>
      <div className="page-title">
        <h1>
          <span className="wide">Dashboard</span>
          <span className="compact">Your learning</span>
        </h1>
        <Topics {...view} />
      </div>
      <div className="dashboard">
        <section className="discover stack">
          <div className="card wide stack">
            <div className="between">
              <h2>Learning progress</h2>
              <Round label="My progress" name="up" action={() => go('progress')} />
            </div>
            <Stats {...view} />
          </div>
          <div className="between">
            <h2>Explore next</h2>
            <button onClick={() => go('journeys')}>See all</button>
          </div>
          <Tiles {...view} />
          <Row
            title="Vocabulary review"
            detail={reviewTotal + ' cards ready'}
            icon="cards"
            action={() => go('review')}
          />
        </section>
        <section className="card plan stack">
          <h2>Your study plan</h2>
          {(
            [
              ['dialogue', 'Dialogue', 'The phở stall', 'chat', 'mint'],
              ['tone', 'Tones', 'Recognise dấu hỏi', 'sound', 'purple'],
              ['order', 'Word order', 'Make a request', 'cards', 'yellow'],
            ] as const
          ).map(([to, title, detail, icon, color]) => (
            <button className={'plan-item ' + color} key={to} onClick={() => go(to)}>
              <Icon name={icon} />
              {title}
              <Icon name="up" />
              <small>{detail}</small>
            </button>
          ))}
          <div className="between">
            <h2>Schedule</h2>
            <Round name="calendar" label="Calendar" action={() => go('calendar')} />
          </div>
          <Schedule {...view} />
        </section>
        <button className="feature card" onClick={() => go('lesson')}>
          <span className="pill">HÀ NỘI　/　{lesson.level}</span>
          <Art scene="pho" />
          <strong>{lesson.title}</strong>
          <span className="wide">Read the menu and order a bowl of phở in the Old Quarter.</span>
          <small>
            {lesson.sessions} sessions　·　{lesson.words} new words
          </small>
          <span className="action">
            Continue lesson <Icon name="next" />
          </span>
        </button>
      </div>
    </>
  )
}
export function Calendar(view: Pick<View, 'calendar' | 'day' | 'go' | 'chooseDay'>) {
  const {
    calendar: { month, year, marked, events },
    day,
    chooseDay,
  } = view
  const date = new Date(year, month - 1, day)
  const offset = (new Date(year, month - 1, 1).getDay() + 6) % 7
  const days = new Date(year, month, 0).getDate()
  return (
    <>
      <section className="card mint stack">
        <h2>
          <Icon name="calendar" />
          {date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}
        </h2>
        <div className="calendar">
          {Array.from('MTWTFSS', (s, i) => (
            <span key={i}>{s}</span>
          ))}
          {Array.from({ length: Math.ceil((offset + days) / 7) * 7 }, (_, i) => {
            const d = i - offset + 1
            if (d < 1 || d > days)
              return (
                <span key={i} className="outside">
                  {new Date(year, month - 1, d).getDate()}
                </span>
              )
            return (
              <button
                key={i}
                aria-label={String(d)}
                aria-description={new Date(year, month - 1, d).toLocaleDateString('en-GB', {
                  dateStyle: 'full',
                })}
                aria-pressed={day === d}
                data-mark={marked.includes(d) || events.some((e) => e.day === d)}
                onClick={() => chooseDay(d)}
              >
                {d}
              </button>
            )
          })}
        </div>
      </section>
      <section className="stack" aria-live="polite">
        <h2>
          {date.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' })}
        </h2>
        <Schedule {...view} />
      </section>
    </>
  )
}
export function Progress(view: View) {
  const { minutes, screen, go, best } = view
  return (
    <>
      <div className="chips">
        {(
          [
            ['progress', 'Overview'],
            ['pathway', 'Pathway'],
            ['time', 'Time'],
          ] as const
        ).map(([id, text]) => (
          <button key={id} aria-pressed={id === screen} onClick={() => go(id)}>
            {text}
          </button>
        ))}
      </div>
      <Stats {...view} />
      <section className="card purple stack">
        {screen === 'pathway' ? (
          <>
            <h2>Hà Nội</h2>
            <div className="dial">
              <svg viewBox="0 0 200 200" aria-hidden="true">
                {[100, best].map((v, i) => (
                  <circle
                    key={i}
                    cx="100"
                    cy="100"
                    r="84"
                    pathLength={100}
                    fill="none"
                    stroke={i ? 'var(--ev-note)' : 'var(--ev-cell)'}
                    strokeWidth="18"
                    strokeLinecap="round"
                    strokeDasharray={v * 0.72 + ' 100'}
                    transform="rotate(140 100 100)"
                  />
                ))}
              </svg>
              <strong>
                {best}%<small>Best score</small>
              </strong>
            </div>
            <Row title="View lesson" icon="book" action={() => go('lesson')} />
          </>
        ) : (
          <>
            <h2>Daily minutes</h2>
            <div className="bars">
              {minutes.map((n, i) => (
                <div key={i}>
                  <b>{n}</b>
                  <div>
                    <i style={{ height: (100 * n) / Math.max(60, ...minutes) + '%' }} />
                  </div>
                  <span>{'MTWTFSS'[i]}</span>
                </div>
              ))}
            </div>
          </>
        )}
      </section>
    </>
  )
}
