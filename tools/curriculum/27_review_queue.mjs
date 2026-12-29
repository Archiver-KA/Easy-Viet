// Offline editorial evidence. This file cannot modify a catalog or confer approval.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { createHash } from 'node:crypto'
import { nodesDir } from '../workspace/paths.mjs'

function findContext(session, word) {
  const needle = word.toLocaleLowerCase('vi')
  function matches(value) {
    const text = value.normalize('NFC').toLocaleLowerCase('vi')
    let i = text.indexOf(needle)
    while (i !== -1) {
      if (
        !/[\p{L}\p{N}_]/u.test(text[i - 1] ?? '') &&
        !/[\p{L}\p{N}_]/u.test(text[i + needle.length] ?? '')
      )
        return true
      i = text.indexOf(needle, i + 1)
    }
    return false
  }
  // Never present a distractor, rubric or feedback as an example sentence.
  for (const slide of session.slides) {
    for (const { textVi } of slide.dialogue) {
      if (matches(textVi)) return { slide: slide.id, source: 'dialogue', dialogue: textVi }
    }
  }
  for (const slide of session.slides) {
    const task = slide.interaction
    if (!task) continue
    if (matches(task.promptVi ?? '')) return { slide: slide.id, source: 'prompt' }
    if (task.options?.some((o) => matches(o.textVi))) return { slide: slide.id, source: 'option' }
    if (
      [task.feedbackVi, task.sampleResponseVi, task.answerVi].some(
        (t) => typeof t === 'string' && matches(t),
      )
    )
      return { slide: slide.id, source: 'interaction' }
  }
  throw Error('No exact learner-facing context for ' + word + ' in ' + session.planId)
}

export function reviewQueue(catalog) {
  const nodes = new Map()
  const digest = (value) => createHash('sha256').update(value).digest('hex')
  return catalog.map((row) => {
    const id = row.introduced_in_node_id
    if (!/^node_[a-z0-9_]+$/.test(id)) throw Error('Invalid node ID')
    if (!nodes.has(id)) {
      const raw = readFileSync(resolve(nodesDir, id + '.json'))
      const node = JSON.parse(raw)
      if (node.node.id !== id) throw Error('Unexpected lesson identity')
      nodes.set(id, { hash: digest(raw), sessions: new Map(node.sessions.map((s) => [s.planId, s])) })
    }
    const { hash, sessions } = nodes.get(id)
    const session = sessions.get(row.session_plan_id)
    if (!session?.newVocabIds.includes(row.vocab_id)) throw Error('Unmatched vocabulary ' + row.vocab_id)
    const blockers = []
    if (row.sense_key === 'pending') blockers.push('lexical')
    if (row.ipa_status !== 'VERIFIED') blockers.push('northernIPA')
    if (row.ipa_southern_status !== 'VERIFIED') blockers.push('southernIPA')
    if (row.audio_status !== 'VERIFIED') blockers.push('audio')
    if (row.review_status !== 'REVIEWED') blockers.push('specialistReview')
    return {
      vocab_id: row.vocab_id,
      word_vi: row.word_vi,
      session: session.planId,
      theme: session.theme,
      level: row.cefr_level,
      // Review-only evidence. A pending sense never borrows an example from an option.
      draft:
        row.sense_key === 'pending'
          ? null
          : {
              sense: row.sense_key,
              type: row.entry_type,
              vi: row.meaning_vi,
              en: row.meaning_en,
              ja: row.meaning_ja,
              ko: row.meaning_ko,
              zh: row.meaning_zh,
              example: row.example_vi,
            },
      note: row.usage_note,
      ipaDraft: {
        tones: row.tone_pattern,
        north: row.ipa_tonal_draft,
        south: row.ipa_southern_tonal_draft,
      },
      context: findContext(session, row.word_vi),
      blockers,
      rowSha256: digest(JSON.stringify(row)),
      lessonSha256: hash,
    }
  })
}
