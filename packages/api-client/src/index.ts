// Only the existing same-origin web endpoints. No automatic write retries.
type Endpoint =
  | 'profile'
  | 'catalog'
  | 'dashboard'
  | 'saved'
  | 'membership'
  | 'reviews'
  | 'attempts'
  | 'answers'
  | 'sign-in/social'
  | 'sign-out'
export class ApiFailure extends Error {
  constructor(
    readonly status: number,
    code: string,
  ) {
    super(code)
  }
}
export async function request<T>(route: Endpoint, body?: object, query?: URLSearchParams): Promise<T> {
  const auth = route === 'sign-in/social' || route === 'sign-out'
  const response = await fetch('/api/' + (auth ? 'auth/' : 'v1/') + route + (query ? '?' + query : ''), {
    method: body === undefined ? 'GET' : route === 'profile' ? 'PATCH' : 'POST',
    credentials: 'same-origin',
    redirect: 'error',
    cache: 'no-store',
    ...(body === undefined
      ? {}
      : { headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }),
  })
  if (!response.headers.get('content-type')?.includes('application/json'))
    throw new ApiFailure(response.status, 'BAD_RESPONSE')
  const json = await response.json()
  if (!response.ok)
    throw new ApiFailure(response.status, typeof json?.error === 'string' ? json.error : 'UNAVAILABLE')
  if (!json || typeof json !== 'object' || Array.isArray(json)) throw new ApiFailure(502, 'BAD_RESPONSE')
  return json as T
}
