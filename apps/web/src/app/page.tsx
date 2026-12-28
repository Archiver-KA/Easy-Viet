'use client'
import { useEffect, useState, useRef } from 'react'
import { ApiFailure, request } from '@easy-viet/api-client'
import { Welcome } from '@easy-viet/ui/view'
import { Action } from '@easy-viet/ui/controls'
import type { Screen, Theme } from '@easy-viet/ui/model'
import { loadStudent, type Snapshot } from './data'
import { Student } from './student'

export default function Page() {
  const [student, setStudent] = useState<Snapshot | null>(null)
  const [screen, screenTo] = useState<Screen>('welcome')
  const [theme, set] = useState<Theme>('light')
  const [busy, setBusy] = useState(true),
    [error, issue] = useState('')
  const lock = useRef(false)
  function setTheme(next: Theme) {
    set(next)
    try {
      localStorage.setItem('easy-viet.theme', next)
    } catch {}
  }
  function go(next: Screen) {
    screenTo(next)
    issue('')
    window.scrollTo(0, 0)
  }
  function clear() {
    setStudent(null)
    go('login')
  }
  async function execute(work: () => Promise<void>) {
    if (lock.current) return
    lock.current = true
    setBusy(true)
    issue('')
    try {
      await work()
    } catch (e) {
      if (e instanceof ApiFailure && e.status === 401) {
        clear()
        issue('Your session ended. Sign in again.')
      } else if (
        e instanceof ApiFailure &&
        ['PARENT_REQUIRED', 'QUOTA_EXHAUSTED', 'PRO_REQUIRED'].includes(e.message)
      )
        go(
          e.message === 'PARENT_REQUIRED'
            ? 'locked'
            : e.message === 'QUOTA_EXHAUSTED'
              ? 'limit'
              : 'membership',
        )
      else if (e instanceof ApiFailure && [404, 409].includes(e.status))
        issue('Your learning record has changed. Reload to continue.')
      else
        issue(
          navigator.onLine
            ? 'Unable to load your learning record. Check the service and try again.'
            : 'You’re offline. Reconnect and reload to check your progress.',
        )
    } finally {
      lock.current = false
      setBusy(false)
    }
  }
  useEffect(() => {
    if (lock.current) return
    try {
      const t = localStorage.getItem('easy-viet.theme')
      set(
        t === 'light' || t === 'dark'
          ? t
          : matchMedia('(prefers-color-scheme: dark)').matches
            ? 'dark'
            : 'light',
      )
    } catch {}
    const params = new URLSearchParams(location.search)
    if (params.has('login') || params.has('onboard')) history.replaceState(null, '', '/')
    void execute(async () => {
      try {
        const data = await loadStudent()
        setStudent(data)
        go(params.has('onboard') ? 'language' : 'today')
      } catch (e) {
        if (!(e instanceof ApiFailure) || e.status !== 401) throw e
        if (params.has('login')) {
          go('login')
          issue('Google sign-in was not completed. Please try again.')
        } else go('launch')
      }
    })
  }, [])
  useEffect(() => {
    const restore = (event: PageTransitionEvent) => {
      if (event.persisted) location.reload()
    }
    const logout = (e: StorageEvent) => {
      if (e.key === 'easy-viet.signout') location.reload()
    }
    window.addEventListener('pageshow', restore)
    window.addEventListener('storage', logout)
    return () => {
      window.removeEventListener('pageshow', restore)
      window.removeEventListener('storage', logout)
    }
  }, [])
  function intro(next: Screen) {
    if (next !== 'today' && next !== 'language') {
      go(next)
      return
    }
    void execute(async () => {
      const { url } = await request<{ url: string }>('sign-in/social', { provider: 'google' })
      const target = new URL(url)
      if (
        target.origin !== 'https://accounts.google.com' ||
        target.pathname !== '/o/oauth2/v2/auth' ||
        !target.searchParams.get('state')
      )
        throw Error('Invalid provider')
      location.assign(target.href)
    })
  }
  async function refresh() {
    const next = await loadStudent()
    if (student && student.profile.id !== next.profile.id) {
      location.reload()
      return
    }
    setStudent(next)
  }
  return (
    <div
      className="ev live"
      data-theme={theme}
      data-screen={screen}
      data-root={!!student}
      aria-busy={busy}
    >
      {error && (
        <div role="alert" className="card error between">
          <p>{error}</p>
          <button onClick={() => location.reload()}>Reload</button>
        </div>
      )}
      {busy && (
        <span role="status" className="loading">
          Loading…
        </span>
      )}
      <div inert={busy || Boolean(student && error)}>
        {student ? (
          <Student
            key={student.profile.id}
            {...{ screen, go, theme, setTheme, execute, refresh }}
            data={student}
            signOut={async () => {
              await request('sign-out', {})
              try {
                localStorage.setItem('easy-viet.signout', String(Date.now()))
              } catch {}
              clear()
            }}
          />
        ) : (
          !busy && (
            <div className="access stack">
              <Welcome screen={screen} go={intro} />
              {screen !== 'login' && screen !== 'register' && screen !== 'start' && (
                <Action secondary action={() => go('login')}>
                  Sign in with Google
                </Action>
              )}
            </div>
          )
        )}
      </div>
    </div>
  )
}
