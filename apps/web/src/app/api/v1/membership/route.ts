import { api } from '@/server/http'
import { checkout, membership } from '@/server/membership'
export function GET(req: Request) {
  return api(req, membership)
}
export function POST(req: Request) {
  return api(req, checkout)
}
