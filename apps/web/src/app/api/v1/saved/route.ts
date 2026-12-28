import { api } from '@/server/http'
import { save } from '@/server/study'
export function POST(req: Request) {
  return api(req, save)
}
