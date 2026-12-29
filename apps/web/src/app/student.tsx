import { useState } from 'react'
import { request } from '@easy-viet/api-client'
import { Action, Art, Icon, Navigation, Round, Row } from '@easy-viet/ui/controls'
import { Calendar } from '@easy-viet/ui/dashboard'
import { back, titles } from '@easy-viet/ui/view'
import type { View, Screen, CalendarView } from '@easy-viet/ui/model'
import {
  calendarRequest,
  scene,
  languages,
  localMonth,
  type Snapshot,
  type Home,
  type Lesson,
  type Profile,
} from './data'
import { usePractice } from './training'

export type Controller = Pick<View, 'screen' | 'theme' | 'go' | 'setTheme'> & {
  data: Snapshot
  refresh: () => Promise<void>
  signOut: () => Promise<void>
  execute: (work: () => Promise<void>) => Promise<void>
}
const normalized = (s: string) =>
  s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replaceAll('đ', 'd').trim()
function Stats({ home, go }: Pick<View, 'go'> & { home: Home }) {
  return (
    <div className="pair">
      <button className="stat mint" onClick={() => go('pathway')}>
        <span>
          <Icon name="award" />
          Experience
        </span>
        <strong>{home.xpTotal} XP</strong>
        <small>{home.streakDays} day streak</small>
      </button>
      <button className="stat yellow" onClick={() => go('time')}>
        <span>
          <Icon name="clock" />
          Study time
        </span>
        <strong>{home.monthStudyMinutes} min</strong>
        <small>This month</small>
      </button>
    </div>
  )
}

export function Student(props: Controller) {
  const {
    data: { profile, nodes, home, reviews, plan },
    go,
    theme,
    setTheme,
    screen,
    execute,
    refresh,
    signOut,
  } = props
  const [id, select] = useState(''),
    [query, search] = useState(''),
    [filter, choose] = useState('All')
  const [day, chooseDay] = useState(new Date().getDate())
  const [archive, changeMonth] = useState<Home | null>(null)
  const monthData = archive?.month === home.month ? home : (archive ?? home)
  const [year, month] = monthData.month.split('-').map(Number)
  const calendar: CalendarView = {
    year,
    month,
    marked: monthData.days.map((d) => Number(d.day.slice(-2))),
    events: monthData.days.flatMap((d) => {
      const day = Number(d.day.slice(-2))
      const events: CalendarView['events'][number][] = []
      if (d.studied || d.reviewed)
        events.push({
          day,
          title: d.sessions + ' sessions · ' + d.reviewed + ' reviews',
          time: d.studyMinutes + ' min · ' + d.xp + ' XP',
          target: 'progress',
        })
      if (d.scheduled)
        events.push({
          day,
          title: d.scheduled + ' cards scheduled',
          time: 'Vocabulary',
          target: 'review',
        })
      return events
    }),
  }
  function shift(n: number) {
    void execute(async () => {
      const next = await calendarRequest(localMonth(new Date(year, month - 1 + n, 1)))
      changeMonth(next)
      chooseDay(1)
    })
  }
  const resume = home.progress.filter((p) => p.runs.length)
  const featured =
    nodes.find((n) => resume.some((p) => p.nodeId === n.id)) ??
    nodes.find((n) => !n.progress?.isPassed && n.accessTier === 'FREE' && !n.parentId) ??
    nodes[0]
  const selected = nodes.find((n) => n.id === id) ?? featured
  const practice = usePractice(props, selected)
  function show(node: Lesson) {
    select(node.id)
    go('lesson')
  }
  function row(n: Lesson) {
    return (
      <Row
        key={n.id}
        title={n.titleVi}
        icon={n.progress?.isPassed ? 'check' : 'book'}
        detail={[
          n.cefrLevel,
          n.accessTier,
          n.progress ? n.progress.bestScorePct + '% best' : n.slideCount / 6 + ' sessions',
        ].join(' · ')}
        action={() => show(n)}
      />
    )
  }
  function list(items: Lesson[], empty = 'No published lessons yet.') {
    return items.length ? items.map(row) : <p className="empty">{empty}</p>
  }
  const pick = nodes.filter(
    (n) =>
      normalized(n.titleVi + ' ' + n.arcId.replaceAll('_', ' ') + ' ' + n.cefrLevel).includes(
        normalized(query),
      ) &&
      (filter === 'All' || n.cefrLevel === filter || n.accessTier === filter),
  )
  const chips = (
    <div className="chips">
      {['All', 'FREE', 'PRO', ...new Set(nodes.map((n) => n.cefrLevel))].map((t) => (
        <button key={t} aria-pressed={filter === t} onClick={() => choose(t)}>
          {t}
        </button>
      ))}
    </div>
  )
  const notify = resume.map((p) => nodes.find((n) => n.id === p.nodeId)).filter((n): n is Lesson => !!n)
  const review = (
    <Row
      title="Vocabulary review"
      detail={reviews.due + ' cards ready'}
      icon="cards"
      action={() => go('review')}
    />
  )
  const stats = <Stats home={home} go={go} />
  const profileLink = <Row title="My progress" icon="chart" action={() => go('progress')} />
  const dateLink = <Row title="Study calendar" icon="calendar" action={() => go('calendar')} />
  const initials = Array.from(profile.name.trim())[0]?.toUpperCase() || '•'
  function today() {
    const next = nodes.filter((n) => n !== featured).slice(0, 3)
    return (
      <main className="stack">
        <div className="page-title">
          <h1>Your learning</h1>
          <button className="pill" onClick={() => go('journeys')}>
            All lessons <Icon name="up" />
          </button>
        </div>
        <div className="dashboard">
          <section className="discover stack">
            <div className="card stack">
              <div className="between">
                <h2>Learning progress</h2>
                <Round name="up" label="My progress" action={() => go('progress')} />
              </div>
              {stats}
            </div>
            {!!next.length && (
              <>
                <h2>Explore next</h2>
                <div className="tiles">
                  {next.map((n, i) => (
                    <button
                      className={'tile ' + ['purple', 'mint', 'yellow'][i]}
                      key={n.id}
                      onClick={() => show(n)}
                    >
                      <small>
                        {n.cefrLevel} · {n.accessTier}
                      </small>
                      <strong>{n.titleVi}</strong>
                      <Art scene={scene(n.id)} />
                      <Icon name="up" />
                    </button>
                  ))}
                </div>
              </>
            )}
            {review}
          </section>
          <section className="card plan stack">
            <h2>Your study plan</h2>
            {notify.length > 0 ? (
              notify.slice(0, 3).map(row)
            ) : (
              <p>
                {featured
                  ? 'Choose a lesson to begin.'
                  : 'New lessons will appear here after publication.'}
              </p>
            )}
            {dateLink}
            <Row
              title="Saved lessons"
              detail={home.saved.length + ' saved'}
              icon="bookmark"
              action={() => go('saved')}
            />
            <Row
              title="Notifications"
              icon="bell"
              detail={home.notifications.length + ' updates'}
              action={() => go('notifications')}
            />
          </section>
          {featured ? (
            <button className="feature card" onClick={() => show(featured)}>
              <span className="pill">
                {featured.cefrLevel} · {featured.accessTier}
              </span>
              <Art scene={scene(featured.id)} />
              <strong lang="vi">{featured.titleVi}</strong>
              <small>
                {featured.slideCount / 6} sessions · {featured.slideCount} slides
              </small>
              <span className="action">
                {featured.progress ? 'Continue learning' : 'View lesson'} <Icon name="next" />
              </span>
            </button>
          ) : (
            <div className="feature card">
              <Art scene="town" />
              <strong>Explore Vietnam</strong>
              <p>No lessons have been published yet.</p>
            </div>
          )}
        </div>
      </main>
    )
  }
  function progress() {
    const days = home.days.filter((d) => d.studied || d.reviewed)
    const max = Math.max(1, ...days.map((d) => d.studyMinutes))
    return (
      <>
        <div className="chips">
          {(['progress', 'pathway', 'time'] as const).map((t) => (
            <button key={t} aria-pressed={screen === t} onClick={() => go(t)}>
              {titles[t]}
            </button>
          ))}
        </div>
        {stats}
        <div className="card purple stack">
          <h2>
            {screen === 'time'
              ? 'Study time'
              : screen === 'pathway'
                ? 'Completed lessons'
                : 'Monthly progress'}
          </h2>
          {screen === 'pathway' ? (
            <>
              <strong>
                {nodes.filter((n) => n.progress?.isPassed).length} / {nodes.length}
              </strong>
              {list(
                nodes.filter((n) => n.progress?.isPassed),
                'No lessons passed yet.',
              )}
            </>
          ) : (
            <>
              <strong>
                {screen === 'time' ? home.studyMinutes + ' min total' : home.monthXp + ' XP this month'}
              </strong>
              {days.length === 0 && <p>No activity this month.</p>}
              {days.map((d) => (
                <div key={d.day}>
                  <div className="between">
                    <strong>{d.day.slice(5)}</strong>
                    <small>
                      {d.studyMinutes} min · {d.sessions} sessions · {d.xp} XP
                    </small>
                  </div>
                  <progress
                    aria-label={d.day}
                    aria-valuetext={d.studyMinutes + ' min · ' + d.sessions + ' sessions · ' + d.xp + ' XP'}
                    value={d.studyMinutes}
                    max={max}
                  />
                </div>
              ))}
              <small>Time is estimated from activity up to two minutes apart.</small>
            </>
          )}
        </div>
        {dateLink}
      </>
    )
  }
  function body() {
    switch (screen) {
      case 'search':
      case 'filter':
        return (
          <>
            <div className="between">
              <input
                type="search"
                placeholder="Search lessons"
                aria-label="Search lessons"
                value={query}
                onChange={(e) => search(e.target.value)}
              />
              <Round
                name="filter"
                label="Filters"
                action={() => go(screen === 'filter' ? 'search' : 'filter')}
              />
            </div>
            {(screen === 'filter' || filter !== 'All') && chips}
            {list(pick, 'No matching lessons.')}
            <Row title="Saved lessons" icon="bookmark" action={() => go('saved')} />
          </>
        )
      case 'saved':
        return (
          <>
            {list(
              nodes.filter((n) => home.saved.some((s) => s.nodeId === n.id)),
              'No saved lessons yet.',
            )}
            <Action action={() => go('search')}>Search lessons</Action>
          </>
        )
      case 'journeys':
        return (
          <>
            <Action action={() => go('explore')}>Explore Vietnam</Action>
            {list(nodes)}
          </>
        )
      case 'explore':
        return (
          <>
            <div className="card blue">
              <Art scene="bay" />
            </div>
            {nodes.some((n) => n.id.startsWith('node_hn_')) && (
              <Row title="Hà Nội" icon="pin" action={() => go('hanoi')} />
            )}
            {nodes.filter((n) => !n.id.startsWith('node_hn_')).map(row)}
            {!nodes.length && list([])}
          </>
        )
      case 'hanoi':
        return (
          <>
            <Art scene="town" />
            {list(nodes.filter((n) => n.id.startsWith('node_hn_')))}
          </>
        )
      case 'notifications':
        return (
          <>
            {notify.map(row)}
            {reviews.due > 0 && review}
            {!notify.length && !reviews.due && <p className="empty">You’re all caught up.</p>}
          </>
        )
      case 'calendar':
        return (
          <>
            <div className="between">
              <Round name="back" label="Previous month" action={() => shift(-1)} />
              <strong>{monthData.month}</strong>
              <Round name="next" label="Next month" action={() => shift(1)} />
            </div>
            <Calendar {...{ calendar, chooseDay, day, go }} />
          </>
        )
      case 'time':
      case 'pathway':
      case 'progress':
        return progress()
      case 'profile':
        return (
          <>
            <section className="center">
              <span className="avatar">{initials}</span>
              <h2>{profile.name}</h2>
              <small>{languages[profile.nativeLang]} · Northern</small>
            </section>
            <Row title="Edit profile" icon="edit" action={() => go('edit')} />
            <Row title="Appearance" icon="moon" action={() => go('appearance')} />
            {profileLink}
            {review}
            <Row title="Membership" icon="cards" action={() => go('membership')} />
            <Row title="Support" icon="help" action={() => go('support')} />
            <Row title="About Easy Viet" icon="book" action={() => go('about')} />
            <Row title="Sign out" icon="exit" action={() => go('signout')} />
          </>
        )
      case 'appearance':
        return (
          <>
            {(['light', 'dark'] as const).map((t) => (
              <Row
                key={t}
                title={t === 'light' ? 'Light' : 'Dark'}
                icon={t === 'light' ? 'sun' : 'moon'}
                active={t === theme}
                action={() => setTheme(t)}
              />
            ))}
          </>
        )
      case 'edit':
        return (
          <>
            <Row
              title="Language"
              detail={languages[profile.nativeLang]}
              icon="world"
              action={() => go('language')}
            />
            <Row title="Listening preference" detail="Northern" icon="head" action={() => go('voice')} />
          </>
        )
      case 'language':
        return (
          <>
            <p>Choose the language for word meanings.</p>
            {(Object.keys(languages) as Profile['nativeLang'][]).map((k) => (
              <Row
                key={k}
                icon="world"
                title={languages[k]}
                active={profile.nativeLang === k}
                action={() =>
                  void execute(async () => {
                    await request('profile', { nativeLang: k, targetDialect: 'NORTHERN' })
                    await refresh()
                  })
                }
              />
            ))}
            <Action action={() => go('voice')}>Continue</Action>
          </>
        )
      case 'voice':
        return (
          <>
            <Row
              title="Northern"
              detail="Reference dialect"
              icon="head"
              active
              action={() => go('today')}
            />
            <p>Audio lessons are not available yet.</p>
            <Action action={() => go('today')}>Continue</Action>
          </>
        )
      case 'signout':
        return (
          <>
            <h2>Sign out of Easy Viet?</h2>
            <Action action={() => void execute(props.signOut)}>Sign out</Action>
            <Action secondary action={() => go('profile')}>
              Cancel
            </Action>
          </>
        )
      case 'support':
        return (
          <>
            <p>
              Open the same lesson to resume from your last saved step. Answers require a connection.
            </p>
            <Action action={() => go('offline')}>Connection help</Action>
          </>
        )
      case 'offline':
        return (
          <>
            <p>Reconnect before continuing. Check the current step before answering again.</p>
            <Action action={() => location.reload()}>Reload</Action>
          </>
        )
      case 'about':
        return (
          <>
            <div className="card purple">
              <Art scene="town" />
            </div>
            <h2>Easy Viet</h2>
            <p>Learn Vietnamese through everyday conversations.</p>
          </>
        )
      case 'membership':
        return (
          <>
            <section className="card purple stack">
              <h2>
                {plan.plan === 'SIX'
                  ? 'Six lessons per cycle'
                  : plan.plan === 'UNLIMITED'
                    ? 'Unlimited'
                    : 'Free plan'}
              </h2>
              {plan.remaining !== null && <p>{plan.remaining} new lessons remaining</p>}
              {plan.validUntil && <p>Valid until {new Date(plan.validUntil).toLocaleDateString()}</p>}
              <p>{plan.arcs.length} purchased journeys</p>
            </section>
            <p>Purchases are currently unavailable.</p>
            <Action action={() => go('journeys')}>View lessons</Action>
          </>
        )
      case 'locked':
        return (
          <>
            <p>Pass the previous lesson first.</p>
            {nodes.filter((n) => n.id === selected?.parentId).map(row)}
            <Action action={() => go('journeys')}>View journeys</Action>
          </>
        )
      case 'limit':
        return (
          <>
            <p>Your monthly allowance has been used. You can revisit open lessons.</p>
            {list(
              nodes.filter((n) => n.progress),
              'No open lessons.',
            )}
          </>
        )
      default:
        return practice
    }
  }
  const backTo =
    screen === 'language'
      ? 'edit'
      : screen === 'word'
        ? 'recall'
        : (back[screen] ?? (titles[screen] ? 'today' : 'lesson'))
  return (
    <div className="shell">
      <header className="app-head">
        <button className="brand" onClick={() => go('today')}>
          <Icon name="book" />
          Easy Viet
        </button>
        <button className="avatar" aria-label="My profile" onClick={() => go('profile')}>
          {initials}
        </button>
        <div className="greeting">
          <strong>Hello, {profile.name}</strong>
          <small>
            {home.streakDays} day streak · {home.xpTotal} XP
          </small>
        </div>
        <button className="wide search-link" onClick={() => go('search')}>
          <Icon name="search" />
          Search lessons
        </button>
        <div className="wide">
          <Round name="bookmark" label="Saved" action={() => go('saved')} />
        </div>
        <Round name="bell" label="Notifications" action={() => go('notifications')} />
        <Round
          name={theme === 'light' ? 'moon' : 'sun'}
          label="Change appearance"
          action={() => setTheme(theme === 'light' ? 'dark' : 'light')}
        />
      </header>
      <Navigation screen={screen} go={go} />
      {screen === 'today' ? (
        today()
      ) : (
        <div className="workspace">
          <aside className="wide stack">
            <h1>Learn Vietnamese</h1>
            <div className="card blue">
              <Art scene={selected ? scene(selected.id) : 'town'} />
            </div>
            {stats}
            {dateLink}
          </aside>
          <main className="stack panel">
            <div className="between">
              <Round name="back" label="Back" action={() => go(backTo)} />
              <h2>{titles[screen] ?? 'Practice'}</h2>
              <Round name="bookmark" label="Saved lessons" action={() => go('saved')} />
            </div>
            {body()}
          </main>
          <aside className="wide stack card">
            <h2>Quick access</h2>
            <Row title="Dashboard" icon="home" action={() => go('today')} />
            <Row title="Journeys" icon="map" action={() => go('journeys')} />
            {review}
            {profileLink}
            <Row title="Appearance" icon="moon" action={() => go('appearance')} />
          </aside>
        </div>
      )}
    </div>
  )
}
