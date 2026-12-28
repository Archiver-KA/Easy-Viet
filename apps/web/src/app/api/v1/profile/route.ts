import { api } from '@/server/http'
import { profileInput } from '@easy-viet/contracts'

const select = { id: true, name: true, image: true, nativeLang: true, targetDialect: true } as const
export function GET(req: Request) {
  return api(req, (tx, id) => tx.user.findUniqueOrThrow({ where: { id }, select }))
}
export function PATCH(req: Request) {
  return api(req, (tx, id, body) => tx.user.update({ where: { id }, data: profileInput(body), select }))
}
