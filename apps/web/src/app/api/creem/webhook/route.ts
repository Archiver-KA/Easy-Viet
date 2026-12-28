import { ingest } from '@/server/creem'
import { failure, json } from '@/server/http'

export async function POST(req: Request) {
  try {
    return json(await ingest(req))
  } catch (error) {
    return failure(error)
  }
}
