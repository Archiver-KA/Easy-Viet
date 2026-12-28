import { glyphs } from './glyphs'
import type { Screen, View } from './model'

export type Glyph = keyof typeof glyphs
// Filled tab variants are derived from the stroke paths. Cuts match the active surface.
const fills: Partial<Record<Glyph, number[]>> = {
  home: [0],
  search: [1],
  calendar: [1],
  map: [0],
  user: [0, 1],
}
const cuts: Partial<Record<Glyph, number[]>> = { home: [1], calendar: [2, 3], map: [1, 2] }
export function Icon({ name, solid = false }: { name: Glyph; solid?: boolean }) {
  return (
    <svg
      aria-hidden="true"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.65}
      strokeLinecap="round"
      strokeLinejoin="round"
      data-variant={solid ? 'solid' : 'stroke'}
    >
      {glyphs[name].map((node, i) => {
        const attrs = {
          fill: solid && fills[name]?.includes(i) ? 'currentColor' : 'none',
          stroke: solid && cuts[name]?.includes(i) ? 'var(--ev-active)' : 'currentColor',
        }
        return 'd' in node ? (
          <path key={i} {...attrs} d={node.d} />
        ) : (
          <circle key={i} {...attrs} {...node} />
        )
      })}
      {solid && name === 'search' && (
        <path stroke="var(--ev-active)" d="M6.8 11a4.2 4.2 0 0 1 4.2-4.2" />
      )}
    </svg>
  )
}
export function Round({ name, label, action }: { name: Glyph; label: string; action: () => void }) {
  return (
    <button className="round" type="button" aria-label={label} onClick={action}>
      <Icon name={name} />
    </button>
  )
}
export function Row({
  title,
  detail,
  icon,
  action,
  active,
}: {
  title: string
  detail?: string
  icon: Glyph
  action: () => void
  active?: boolean
}) {
  return (
    <button type="button" className="row" aria-pressed={active} onClick={action}>
      <span className="badge">
        <Icon name={icon} />
      </span>
      <span>
        {title}
        {detail && <small>{detail}</small>}
      </span>
      <Icon name={active ? 'check' : 'forward'} />
    </button>
  )
}
export function Action({
  children,
  action,
  secondary = false,
}: {
  children: string
  action: () => void
  secondary?: boolean
}) {
  return (
    <button type="button" className={secondary ? 'action secondary' : 'action'} onClick={action}>
      {children}
      <Icon name="next" />
    </button>
  )
}
export const tabs = [
  ['today', 'home', 'Home'],
  ['search', 'search', 'Search'],
  ['calendar', 'calendar', 'Plan'],
  ['journeys', 'map', 'Explore'],
  ['profile', 'user', 'Profile'],
] as const
function currentTab(screen: Screen) {
  switch (screen) {
    case 'filter':
    case 'saved':
      return 'search'
    case 'explore':
    case 'hanoi':
    case 'locked':
    case 'limit':
      return 'journeys'
    case 'progress':
    case 'time':
    case 'pathway':
    case 'appearance':
    case 'edit':
    case 'membership':
    case 'support':
    case 'about':
    case 'signout':
    case 'language':
    case 'voice':
    case 'offline':
      return 'profile'
    default:
      return tabs.find(([id]) => screen === id)?.[0] ?? 'today'
  }
}
export function Navigation({ screen, go }: Pick<View, 'screen' | 'go'>) {
  return (
    <nav className="rail" aria-label="Main">
      {tabs.map(([id, icon, label]) => (
        <button
          key={id}
          aria-label={label}
          type="button"
          aria-current={currentTab(screen) === id ? 'page' : undefined}
          onClick={() => go(id)}
        >
          <Icon name={icon} />
          <Icon name={icon} solid />
        </button>
      ))}
    </nav>
  )
}
export function Art({ scene }: { scene: 'pho' | 'coffee' | 'town' | 'bay' }) {
  return <div aria-hidden="true" className={'art ' + scene} />
}
