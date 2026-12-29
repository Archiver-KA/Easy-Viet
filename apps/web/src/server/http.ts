import { InvalidInput, check } from '@easy-viet/contracts'
import { auth, baseURL } from './auth'
import { db, Prisma } from '@easy-viet/db'

export class ApiError extends Error {
  status: number
  constructor(status: number, code: string) {
    super(code)
    this.status = status
  }
}
export function json(data: unknown, status = 200) {
  return Response.json(data, { status, headers: { 'Cache-Control': 'private, no-store' } })
}
// Upper bound for a canonical v1 answer with the longest source IDs,
// signed 32-bit counters and a SHA-256 version. Mutations accept compact JSON.
const maxBytes = JSON.stringify({
  nodeId: 'x'.repeat(28),
  version: '0'.repeat(64),
  number: 2147483647,
  revision: 2147483647,
  attemptId: 'x'.repeat(25),
  slideId: 'P001-S01',
  optionId: 'o1',
}).length
export async function payload(req: Request): Promise<unknown> {
  if (req.headers.get('origin') !== baseURL()) throw new ApiError(403, 'ORIGIN')
  if (req.headers.get('content-type')?.split(';')[0].trim() !== 'application/json') {
    throw new ApiError(415, 'JSON_REQUIRED')
  }
  if (Number(req.headers.get('content-length')) > maxBytes) throw new ApiError(413, 'TOO_LARGE')
  const reader = req.body?.getReader()
  check(reader)
  const bytes = new Uint8Array(maxBytes)
  let n = 0
  while (true) {
    const chunk = await reader.read()
    if (chunk.done) break
    if (n + chunk.value.length > maxBytes) {
      await reader.cancel()
      throw new ApiError(413, 'TOO_LARGE')
    }
    bytes.set(chunk.value, n)
    n += chunk.value.length
  }
  try {
    const source = new TextDecoder('utf-8', { fatal: true }).decode(bytes.subarray(0, n))
    const parsed = JSON.parse(source)
    // All accepted bodies are flat records of ASCII IDs, enums and integers.
    // Reject duplicate or escaped keys before dispatch.
    check(JSON.stringify(parsed) === source.replace(/[\t\r\n ]+(?=(?:[^"]*"[^"]*")*[^"]*$)/g, ''))
    return parsed
  } catch {
    throw new InvalidInput()
  }
}
export function failure(e: unknown) {
  if (e instanceof InvalidInput) return json({ error: 'INVALID_INPUT' }, 400)
  if (e instanceof ApiError) return json({ error: e.message }, e.status)
  if (
    e instanceof Prisma.PrismaClientKnownRequestError &&
    ['P2034', 'P2002', 'P2025'].includes(e.code)
  ) {
    return json({ error: 'CONFLICT' }, 409)
  }
  return json({ error: 'UNAVAILABLE' }, 503)
}
export type Tx = Prisma.TransactionClient
export async function api(
  req: Request,
  work: (tx: Tx, userId: string, raw: unknown) => Promise<unknown>,
) {
  try {
    const session = await auth().api.getSession({
      headers: req.headers,
      query: { disableCookieCache: true },
    })
    if (!session) throw new ApiError(401, 'UNAUTHENTICATED')
    const userId = session.user.id
    const raw = req.method === 'GET' ? undefined : await payload(req)
    // A single GET can read cards, counts and activity in separate statements.
    // Pin one snapshot for the response. Writers retain their explicit row locks.
    const result = await db.$transaction(
      async (tx) => {
        const live = await tx.$queryRaw`SELECT 1 FROM easy_viet."Session"
        WHERE id=${session.session.id} AND "userId"=${userId}
        AND "expiresAt" > clock_timestamp() AT TIME ZONE 'UTC' FOR SHARE`
        if (!Array.isArray(live) || !live.length) throw new ApiError(401, 'UNAUTHENTICATED')
        return work(tx, userId, raw)
      },
      req.method === 'GET' ? { isolationLevel: 'RepeatableRead' } : undefined,
    )
    return json(result)
  } catch (e) {
    return failure(e)
  }
}
