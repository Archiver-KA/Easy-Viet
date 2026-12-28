// Web API v1. Keep these parsers platform independent.
export class InvalidInput extends Error {}
export function check(condition: unknown): asserts condition {
  if (!condition) throw new InvalidInput()
}
export function object(value: unknown): Record<string, unknown> {
  check(value !== null && typeof value === 'object' && !Array.isArray(value))
  return value as Record<string, unknown>
}
export function fields(value: unknown, keys: string[]) {
  const record = object(value)
  check(Object.keys(record).length === keys.length && keys.every((k) => Object.hasOwn(record, k)))
  return record
}
function integer(value: unknown, min: number) {
  check(typeof value === 'number' && Number.isInteger(value) && value >= min && value <= 2147483647)
  return value
}
function identity(input: Record<string, unknown>) {
  const { nodeId, version } = input
  check(typeof nodeId === 'string' && /^node_[a-z0-9_]+$/.test(nodeId) && nodeId.length <= 28)
  check(typeof version === 'string' && /^[a-f0-9]{64}$/.test(version))
  return { nodeId, version, number: integer(input.number, 1) }
}
const runKeys = ['nodeId', 'version', 'number']
export function openInput(raw: unknown) {
  return identity(fields(raw, runKeys))
}
export function answerInput(raw: unknown) {
  const data = fields(raw, [...runKeys, 'attemptId', 'revision', 'slideId', 'optionId'])
  const { slideId, optionId, attemptId } = data
  check(typeof attemptId === 'string' && /^c[a-z0-9]{24}$/.test(attemptId))
  check(typeof slideId === 'string' && /^P[0-9]{3}-S[0-9]{2}$/.test(slideId))
  check(optionId === null || (typeof optionId === 'string' && /^o[1-6]$/.test(optionId)))
  return { ...identity(data), attemptId, revision: integer(data.revision, 0), slideId, optionId }
}
export function profileInput(raw: unknown) {
  const { nativeLang, targetDialect } = fields(raw, ['nativeLang', 'targetDialect'])
  check(nativeLang === 'EN' || nativeLang === 'JA' || nativeLang === 'KO' || nativeLang === 'ZH')
  check(targetDialect === 'NORTHERN')
  return { nativeLang, targetDialect } as const
}
export type OpenInput = ReturnType<typeof openInput>
export type AnswerInput = ReturnType<typeof answerInput>

export function reviewInput(raw: unknown) {
  const { cardId, revision, rating } = fields(raw, ['cardId', 'revision', 'rating'])
  check(typeof cardId === 'string' && /^c[a-z0-9]{24}$/.test(cardId))
  check(rating === 'again' || rating === 'good')
  return { cardId, revision: integer(revision, 0), rating } as const
}
export function bookmarkInput(raw: unknown) {
  const { nodeId, saved } = fields(raw, ['nodeId', 'saved'])
  check(typeof nodeId === 'string' && /^node_[a-z0-9_]+$/.test(nodeId) && nodeId.length <= 28)
  check(typeof saved === 'boolean')
  return { nodeId, saved }
}
export function calendarInput(params: URLSearchParams) {
  const month = params.get('month'),
    tz = params.get('timeZone')
  check(params.size === 2 && month && /^\d{4}-(0[1-9]|1[0-2])$/.test(month))
  check(tz && (tz === 'UTC' || /^[A-Za-z_]+\/[A-Za-z0-9_+\/-]+$/.test(tz)))
  return { month, tz }
}
