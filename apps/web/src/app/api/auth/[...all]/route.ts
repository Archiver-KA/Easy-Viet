import { auth, baseURL } from '@/server/auth'
import { failure, json, payload } from '@/server/http'
import { fields, check } from '@easy-viet/contracts'

// Only expose the Google redirect flow, its callback and logout. Session
// details are projected through /api/v1/profile, never a raw auth response.
export async function GET(request: Request) {
  if (new URL(request.url).pathname !== '/api/auth/callback/google')
    return json({ error: 'NOT_FOUND' }, 404)
  try {
    return await auth().handler(request)
  } catch (e) {
    return failure(e)
  }
}
export async function POST(request: Request) {
  try {
    const { pathname, search } = new URL(request.url)
    if (search || !['/api/auth/sign-in/social', '/api/auth/sign-out'].includes(pathname)) {
      return json({ error: 'NOT_FOUND' }, 404)
    }
    const body = await payload(request)
    if (pathname.endsWith('/social')) {
      check(fields(body, ['provider']).provider === 'google')
      Object.assign(body as object, {
        callbackURL: baseURL() + '/',
        newUserCallbackURL: baseURL() + '/?onboard=1',
        errorCallbackURL: baseURL() + '/?login=failed',
        disableRedirect: true,
      })
    } else fields(body, [])
    const headers = new Headers(request.headers)
    headers.delete('content-length')
    return await auth().handler(
      new Request(request.url, { method: 'POST', headers, body: JSON.stringify(body) }),
    )
  } catch (e) {
    return failure(e)
  }
}
