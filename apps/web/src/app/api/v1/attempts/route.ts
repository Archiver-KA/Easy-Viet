import { api } from '@/server/http'
import { open } from '@/server/learning'

export function POST(req: Request) {
  return api(req, open)
}
