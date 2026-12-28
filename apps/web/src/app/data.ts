import { request } from '@easy-viet/api-client'
import type { catalog, open, submit } from '@/server/learning'
import type { dashboard, due } from '@/server/study'
import type { membership } from '@/server/membership'
import type { profileInput } from '@easy-viet/contracts'

type Wire<T> = T extends Date ? string : T extends object ? { [K in keyof T]: Wire<T[K]> } : T
type Result<F extends (...args: never[]) => unknown> = Wire<Awaited<ReturnType<F>>>
export type Profile = ReturnType<typeof profileInput> & {
  id: string
  name: string
  image: string | null
}
export type Lesson = Result<typeof catalog>['nodes'][number]
export type Run = Result<typeof open>
export type Verdict = Result<typeof submit>
export type Home = Result<typeof dashboard>
export type Due = Result<typeof due>
export type Plan = Result<typeof membership>
export type Snapshot = { profile: Profile; nodes: Lesson[]; home: Home; plan: Plan; reviews: Due }
export function localMonth(date = new Date()) {
  return date.getFullYear() + '-' + String(date.getMonth() + 1).padStart(2, '0')
}
export function calendarRequest(month: string) {
  return request<Home>(
    'dashboard',
    undefined,
    new URLSearchParams({ month, timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC' }),
  )
}
export async function loadStudent() {
  const profile = await request<Profile>('profile')
  const [{ nodes }, home, plan, reviews] = await Promise.all([
    request<Result<typeof catalog>>('catalog'),
    calendarRequest(localMonth()),
    request<Plan>('membership'),
    request<Due>('reviews'),
  ])
  return { profile, nodes, home, plan, reviews }
}
export const tasks = ['dialogue', 'tone', 'menu', 'request', 'order', 'transfer'] as const
export const wrong = [
  'retry',
  'retry',
  'menuRetry',
  'requestRetry',
  'orderRetry',
  'transferRetry',
] as const
export function index(run: Run) {
  return Number(run.step?.slideId.slice(-2)) - 1
}
export function stage(run: Run) {
  if (run.result) return run.result.lastPassed ? ('passed' as const) : ('again' as const)
  return tasks[index(run)]
}
export const scene = (id: string) =>
  id.includes('pho')
    ? 'pho'
    : id.startsWith('node_sg_')
      ? 'coffee'
      : /^node_(mt|hl)_/.test(id)
        ? 'bay'
        : 'town'
export const languages = { EN: 'English', JA: '日本語', ZH: '中文', KO: '한국어' }
