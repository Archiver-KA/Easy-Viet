import { api } from '@/server/http'
import { due, review } from '@/server/study'
export function GET(req: Request) {
  return api(req, due)
}
export function POST(req: Request) {
  return api(req, review)
}
