import { Action, Art, Icon, Navigation, Round, Row } from './controls'
import type { Glyph } from './controls'
import { Calendar, Header, Progress, Today, Tiles, Topics, destinations } from './dashboard'
import type { Screen, View } from './model'
import { Learning, steps } from './practice'

const intro = {
  welcome: ['Xin chào!', 'Learn Vietnamese through everyday conversations.', 'town', 'vietnam'],
  vietnam: ['Explore Vietnam', 'Discover a different place in each lesson.', 'bay', 'practice'],
  practice: ['Speak with ease', 'Practise one conversation at a time.', 'coffee', 'start'],
  start: ['Ready to learn?', 'Choose your account to get started.', 'pho', 'login'],
} as const
const launch = { launch: 'opening', opening: 'ready', ready: 'welcome' } as const
export function Welcome({ screen, go }: Pick<View, 'screen' | 'go'>) {
  if (screen === 'launch' || screen === 'opening' || screen === 'ready') {
    return (
      <button className="launch purple" onClick={() => go(launch[screen])}>
        <strong>Easy Viet</strong>
        <p>Tiếng Việt mỗi ngày</p>
        <span>{screen === 'launch' ? '01' : screen === 'opening' ? '02' : '03'} / 03</span>
      </button>
    )
  }
  const account = screen === 'login' || screen === 'register'
  const [title, desc, scene, next] =
    screen === 'welcome' || screen === 'vietnam' || screen === 'practice' || screen === 'start'
      ? intro[screen]
      : [
          screen === 'login' ? 'Welcome back' : 'Create your profile',
          'Use your Google account to continue.',
          'town' as const,
          screen === 'login' ? ('today' as const) : ('language' as const),
        ]
  return (
    <div className="onboard">
      <section className="card purple">
        <strong>Easy Viet</strong>
        <Art scene={scene} />
      </section>
      <section className="card stack">
        <h1>{title}</h1>
        <p>{desc}</p>
        <Action action={() => go(next)}>
          {account ? 'Continue with Google' : screen === 'start' ? 'Sign in' : 'Next'}
        </Action>
        {screen === 'start' && (
          <Action secondary action={() => go('register')}>
            Create account
          </Action>
        )}
        {account && (
          <Action secondary action={() => go('start')}>
            Back
          </Action>
        )}
      </section>
    </div>
  )
}
const profileRows: readonly [Screen, string, Glyph][] = [
  ['edit', 'Edit profile', 'edit'],
  ['appearance', 'Appearance', 'moon'],
  ['progress', 'My progress', 'chart'],
  ['membership', 'Membership', 'cards'],
  ['support', 'Support', 'help'],
  ['about', 'About Easy Viet', 'book'],
  ['signout', 'Sign out', 'exit'],
]
const messages = {
  locked: [
    'Finish the prior lesson',
    'Review your previous result before moving on.',
    'Previous lesson',
    'again',
  ],
  limit: [
    'Monthly limit reached',
    'You can still review open lessons.',
    'Already open',
    'sessions',
  ],
  membership: [
    'Your learning plan',
    'Access depends on your active plan or purchased journey.',
    'Monthly allowance',
    'limit',
  ],
  signout: ['Sign out of Easy Viet?', 'You can return with the same account.', 'Sign out', 'start'],
  about: ['Easy Viet', 'Vietnamese for everyday conversations.', 'Return to profile', 'profile'],
  support: [
    'Need help?',
    'Use the written dialogue if audio is unavailable.',
    'Connection help',
    'offline',
  ],
  offline: ['You’re offline', 'Reconnect before continuing.', 'Back to support', 'support'],
} as const
function Account(v: View) {
  const { screen, go, language, voice, theme, setTheme } = v
  if (screen === 'profile')
    return (
      <>
        <div className="center">
          <div className="avatar">A</div>
          <h2>Alex</h2>
          <small>
            {language} · {voice}
          </small>
        </div>
        {profileRows.map(([id, s, k]) => (
          <Row key={id} title={s} icon={k} action={() => go(id)} />
        ))}
      </>
    )
  if (screen === 'edit')
    return (
      <>
        <Row title="Language" detail={language} action={() => go('language')} icon="world" />
        <Row title="Listening preference" detail={voice} action={() => go('voice')} icon="head" />
      </>
    )
  if (screen === 'appearance')
    return (
      <>
        <div className="pair">
          {(['light', 'dark'] as const).map((mode) => (
            <button
              key={mode}
              className="card center preview"
              data-preview={mode}
              aria-pressed={theme === mode}
              onClick={() => setTheme(mode)}
            >
              <Art scene="town" />
              {mode === 'dark' ? 'Dark' : 'Light'} {mode === theme && <Icon name="check" />}
            </button>
          ))}
        </div>
        <Action action={() => go('profile')}>Done</Action>
      </>
    )
  if (screen === 'language' || screen === 'voice') {
    const lang = screen === 'language'
    return (
      <>
        {(lang
          ? ['English', '日本語', '한국어', '中文']
          : ['Northern Vietnamese', 'Southern Vietnamese']
        ).map((s) => (
          <Row
            key={s}
            title={s}
            icon={lang ? 'world' : 'head'}
            active={s === (lang ? language : voice)}
            action={() => (lang ? v.selectLanguage(s) : v.selectVoice(s))}
          />
        ))}
        <Action action={() => go(lang ? 'voice' : 'today')}>Continue</Action>
      </>
    )
  }
  const [title, body, label, target] = messages[screen as keyof typeof messages]
  return (
    <>
      <div className="card purple stack">
        <Art scene="coffee" />
        <h2>{title}</h2>
        <p>{body}</p>
      </div>
      <Action action={() => go(target)}>{label}</Action>
    </>
  )
}
function Discovery(v: View) {
  const { go, screen, search, changeSearch, lesson } = v
  if (screen === 'notifications')
    return (
      <>
        <Row
          title="Pick up where you left off"
          detail={lesson.title}
          icon="bell"
          action={() => go('lesson')}
        />
        <Row title="Review time" icon="cards" action={() => go('review')} />
      </>
    )
  if (screen === 'hanoi' || screen === 'explore') {
    const city = screen === 'hanoi'
    return (
      <>
        <div className="card blue">
          <Art scene={city ? 'town' : 'bay'} />
        </div>
        <Row
          title={city ? lesson.title : 'Hà Nội'}
          icon="pin"
          action={() => go(city ? 'lesson' : 'hanoi')}
        />
        <Row
          title={city ? 'Đi chợ' : 'Sài Gòn'}
          detail="Finish the previous lesson"
          icon="lock"
          action={() => go('locked')}
        />
        {!city && (
          <Row title="Hạ Long" detail="Monthly limit" icon="clock" action={() => go('limit')} />
        )}
      </>
    )
  }
  if (screen === 'search' || screen === 'filter') {
    const fold = (s: string) => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim()
    const items = [
      { name: lesson.title, place: 'Hà Nội', topic: 'Food', target: 'lesson' as const },
      ...destinations,
    ]
    const matches = items.filter(
      (i) =>
        (v.topic === 'All' || i.topic === v.topic) &&
        fold([i.name, i.place, i.topic].join(' ')).includes(fold(search)),
    )
    return (
      <>
        <div className="between">
          <input
            type="search"
            aria-label="Search lessons"
            placeholder="Places, lessons or words"
            value={search}
            onChange={(e) => changeSearch(e.currentTarget.value)}
          />
          <Round
            name="filter"
            label="Filters"
            action={() => go(screen === 'filter' ? 'search' : 'filter')}
          />
        </div>
        <Topics {...v} />
        <h2>Lessons</h2>
        {matches.map((d) => (
          <Row
            key={d.name}
            title={d.name}
            icon="book"
            detail={d.place}
            action={() => go(d.target)}
          />
        ))}
        {!matches.length && <p role="status">No lessons found.</p>}
        <Row title="Saved lessons" icon="bookmark" action={() => go('saved')} />
      </>
    )
  }
  return (
    <>
      <Row title="Phố cổ Hà Nội" detail="A1 · Hà Nội" icon="pin" action={() => go('hanoi')} />
      <Row title={lesson.title} icon="book" action={() => go('lesson')} />
      <Tiles {...v} topic="All" />
      <Action action={() => go(screen === 'saved' ? 'search' : 'saved')}>
        {screen === 'saved' ? 'Search' : 'Saved lessons'}
      </Action>
    </>
  )
}
export const titles: Partial<Record<Screen, string>> = {
  search: 'Search',
  filter: 'Search filters',
  saved: 'Saved',
  journeys: 'Journeys',
  explore: 'Explore Vietnam',
  hanoi: 'Hà Nội',
  calendar: 'Study calendar',
  notifications: 'Notifications',
  profile: 'My profile',
  progress: 'My progress',
  time: 'Study time',
  pathway: 'My pathway',
  lesson: 'My learning',
  sessions: 'Sessions',
  review: 'Vocabulary',
  recall: 'Vocabulary',
  word: 'Word detail',
  reviewResult: 'Review',
  passed: 'Lesson result',
  again: 'Lesson result',
  language: 'Language',
  voice: 'Listening preference',
  edit: 'Edit profile',
  appearance: 'Appearance',
  about: 'About',
  support: 'Support',
  membership: 'Membership',
  signout: 'Sign out',
  offline: 'Connection',
  locked: 'Lesson locked',
  limit: 'Monthly limit',
}
export const back: Partial<Record<Screen, Screen>> = {
  search: 'today',
  filter: 'search',
  explore: 'journeys',
  hanoi: 'explore',
  saved: 'search',
  progress: 'profile',
  time: 'progress',
  pathway: 'progress',
  edit: 'profile',
  appearance: 'profile',
  membership: 'profile',
  signout: 'profile',
  about: 'profile',
  support: 'profile',
  offline: 'support',
  locked: 'journeys',
  limit: 'membership',
  sessions: 'lesson',
  word: 'dialogue',
  passed: 'lesson',
  again: 'lesson',
  language: 'register',
  voice: 'language',
  recall: 'review',
  reviewResult: 'review',
}
function Body(v: View) {
  const { screen } = v
  if (screen === 'calendar') return <Calendar {...v} />
  if (screen === 'progress' || screen === 'pathway' || screen === 'time') return <Progress {...v} />
  if (
    Object.hasOwn(messages, screen) ||
    ['profile', 'language', 'voice', 'edit', 'appearance'].includes(screen)
  )
    return <Account {...v} />
  if (
    ['search', 'filter', 'journeys', 'explore', 'hanoi', 'notifications', 'saved'].includes(screen)
  )
    return <Discovery {...v} />
  return <Learning {...v} />
}
function Workspace(v: View) {
  const { screen, go } = v
  const study = !titles[screen]
  const shortcuts = study
    ? steps
    : ([
        ['today', 'Dashboard'],
        ['journeys', 'Journeys'],
        ['lesson', 'My learning'],
        ['review', 'Vocabulary'],
        ['progress', 'My progress'],
        ['appearance', 'Appearance'],
      ] as const)
  return (
    <div className="workspace">
      <aside className="wide stack">
        <h1>{study ? 'Lesson workspace' : 'Learn Vietnamese'}</h1>
        <div className="card blue">
          <Art scene={study ? 'pho' : 'town'} />
          <h2>{study ? v.lesson.theme : 'Explore Vietnam'}</h2>
        </div>
        <Row title="Study calendar" icon="calendar" action={() => go('calendar')} />
        <Row title="Study time" icon="clock" action={() => go('time')} />
      </aside>
      <main className="stack panel">
        <div className="between">
          <Round
            name="back"
            label="Back"
            action={() => go(back[screen] ?? (study ? 'lesson' : 'today'))}
          />
          <h2>{titles[screen] ?? 'Practice'}</h2>
          {screen === 'calendar' ? (
            <Round name="clock" label="Study time" action={() => go('time')} />
          ) : (
            <Round name="bookmark" label="Saved lessons" action={() => go('saved')} />
          )}
        </div>
        <Body {...v} />
      </main>
      <aside className="wide stack card">
        <h2>{study ? 'In this session' : 'Quick access'}</h2>
        {shortcuts.map(([id, s]) => (
          <Row title={s} key={id} icon="book" active={id === screen} action={() => go(id)} />
        ))}
      </aside>
    </div>
  )
}
export function LearningView(v: View) {
  const { screen } = v
  const welcome =
    Object.hasOwn(launch, screen) ||
    Object.hasOwn(intro, screen) ||
    screen === 'login' ||
    screen === 'register'
  const root = [
    'today',
    'calendar',
    'journeys',
    'profile',
    'search',
    'progress',
    'review',
    'explore',
    'pathway',
    'time',
  ].includes(screen)
  return (
    <div className="ev" data-theme={v.theme} data-screen={screen} data-root={root}>
      <div className={welcome ? 'access' : 'shell'}>
        {welcome ? (
          <Welcome {...v} />
        ) : (
          <>
            <Header {...v} />
            <Navigation {...v} />
            {screen === 'today' ? (
              <main className="stack">
                <Today {...v} />
              </main>
            ) : (
              <Workspace {...v} />
            )}
          </>
        )}
      </div>
    </div>
  )
}
