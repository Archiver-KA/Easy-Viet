import { PrismaClient } from '@prisma/client'
export { Prisma } from '@prisma/client'

// The web server is the only runtime consumer. Do not export via client barrels.
const runtime = globalThis as typeof globalThis & { easyVietDb?: PrismaClient }
export const db = (runtime.easyVietDb ??= new PrismaClient())
