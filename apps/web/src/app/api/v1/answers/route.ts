import { api } from '@/server/http'
import { submit } from '@/server/learning'

export function POST(req: Request) {
  return api(req, submit)
}
