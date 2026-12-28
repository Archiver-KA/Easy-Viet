import { api } from '@/server/http'
import { catalog } from '@/server/learning'

export function GET(req: Request) {
  return api(req, catalog)
}
