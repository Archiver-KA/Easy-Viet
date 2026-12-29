import { createHash } from 'node:crypto'
import { object, InvalidInput } from '@easy-viet/contracts'

type SlideRow = { orderIndex: number; slideType: string; contentJson: unknown; maxPoints: number }
type Lesson = { id: string; maxScore: number; slides: SlideRow[] }

export function version(node: Lesson) {
  // jsonb re-reads have a stable key order. Pin the exact ordered content seen
  // by this server. A threshold change does not change the answer key.
  return createHash('sha256')
    .update(JSON.stringify([node.id, node.maxScore, node.slides]))
    .digest('hex')
}
function requireContent(condition: unknown): asserts condition {
  if (!condition) throw new InvalidInput()
}
function text(value: unknown) {
  requireContent(typeof value === 'string' && value.trim().length > 0)
  return value
}
export function decode(node: Lesson) {
  requireContent(node.slides.length > 0 && node.slides.length % 6 === 0)
  let total = 0
  const steps = node.slides.map((row, index) => {
    const data = object(row.contentJson)
    const slideId = text(data.slideId)
    const planId = text(data.planId)
    requireContent(
      data.format === 'ev.web.v1' &&
        /^P\d{3}-S\d{2}$/.test(slideId) &&
        planId === node.id + '/' + slideId.slice(0, 4) &&
        row.orderIndex === index &&
        [0, 10].includes(row.maxPoints),
    )
    const session = String(Math.floor(index / 6) + 1).padStart(3, '0')
    requireContent(slideId === 'P' + session + '-S0' + ((index % 6) + 1))
    total += row.maxPoints
    requireContent(Array.isArray(data.dialogue))
    const dialogue = data.dialogue.map((value) => {
      const line = object(value)
      return { speakerId: text(line.speakerId), textVi: text(line.textVi) }
    })
    const question = data.interaction === null ? null : object(data.interaction)
    requireContent(question || row.maxPoints === 0)
    const options = question?.options ?? []
    requireContent(Array.isArray(options))
    const choices = options.map((value) => {
      const choice = object(value)
      const id = text(choice.id)
      requireContent(/^o[1-6]$/.test(id))
      return { id, textVi: text(choice.textVi) }
    })
    // The authored S06 writing prompt is a neutral step. No text is submitted.
    const writing =
      question &&
      row.maxPoints === 0 &&
      slideId.endsWith('-S06') &&
      row.slideType === 'SentenceBuilderSlide' &&
      !Object.hasOwn(question, 'options') &&
      !Object.hasOwn(question, 'correctOptionId') &&
      typeof question.answerVi === 'string' &&
      question.answerVi.trim().length > 0
    const answer = question && !writing ? text(question.correctOptionId) : null
    requireContent(
      !question ||
        writing ||
        (choices.length >= 2 &&
          choices.some((o) => o.id === answer) &&
          new Set(choices.map((o) => o.id)).size === choices.length),
    )
    if (answer !== null) {
      // A duplicate distractor may be displayed once. An ambiguous key cannot be graded.
      const label = choices.find((o) => o.id === answer)!.textVi
      const canonical = (v: string) => v.normalize('NFC').trim().replace(/\s+/gu, ' ')
      requireContent(choices.filter((o) => canonical(o.textVi) === canonical(label)).length === 1)
      if (question && Object.hasOwn(question, 'answerVi')) {
        requireContent(canonical(text(question.answerVi)) === canonical(label))
      }
    }
    // Construct the wire shape field by field. Never spread the source JSON.
    const view = {
      slideId,
      planId,
      type: row.slideType,
      titleVi: text(data.titleVi),
      dialogue,
      promptVi: question ? text(question.promptVi) : null,
      choices,
    }
    return {
      view,
      answer,
      maxPoints: row.maxPoints,
      feedback: question ? text(question.feedbackVi) : null,
    }
  })
  requireContent(total > 0 && total === node.maxScore)
  return steps
}
