import { api } from '@/server/http'
import { dashboard } from '@/server/study'
export function GET(req: Request) {
  return api(req, (tx, userId) => dashboard(tx, userId, new URL(req.url).searchParams))
}
