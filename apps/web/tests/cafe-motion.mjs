// Local client-only trial. The browser intercepts every API request.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'

const tool = createRequire(resolve(process.env.EV_UI_TOOLS, 'package.json'))
assert.equal(tool('playwright-core/package.json').version, '1.57.0')
const base = 'http://127.0.0.1:3128'
const source = JSON.parse(
  readFileSync(
    new URL('../../../content/lessons/nodes/node_sg_l1_cafe_intro.json', import.meta.url),
  ),
)
const { id, arcId, cefrLevel, accessTier, passThresholdPct, titleVi, plannedSlides } = source.node
const lesson = {
  id,
  arcId,
  cefrLevel,
  accessTier,
  passThresholdPct,
  titleVi,
  slideCount: plannedSlides,
  version: 'fixture',
}
const browser = await tool('playwright-core').chromium.launch({
  executablePath: process.env.CHROMIUM,
  args: ['--disable-gpu'],
})

async function measure(button) {
  return button.evaluate(
    (el) =>
      new Promise((resolve, reject) => {
        const video = document.querySelector('.cafe-motion video')
        const start = performance.now()
        const timer = setTimeout(() => reject(Error('Playback timed out')), 10000)
        let firstMs
        const callback = video.requestVideoFrameCallback(() => {
          firstMs = Math.round(performance.now() - start)
        })
        video.addEventListener(
          'ended',
          () => {
            clearTimeout(timer)
            video.cancelVideoFrameCallback(callback)
            const { totalVideoFrames, droppedVideoFrames } = video.getVideoPlaybackQuality()
            resolve({ firstMs, totalVideoFrames, droppedVideoFrames, duration: video.duration })
          },
          { once: true },
        )
        el.click()
      }),
  )
}

async function trial(width, height, dark, mode) {
  const page = await browser.newPage({
    viewport: { width, height },
    colorScheme: dark ? 'dark' : 'light',
    reducedMotion: dark ? 'reduce' : 'no-preference',
  })
  page.setDefaultTimeout(10000)
  let cursor = 0
  const answers = [],
    media = [],
    errors = []
  page.on('pageerror', (err) => errors.push(err.message))
  page.on('request', (r) => {
    if (r.url().includes('/scenes/')) media.push(r.url())
  })
  await page.route('**/api/**', (route) => {
    const req = route.request()
    const endpoint = new URL(req.url()).pathname.split('/').pop()
    const { id: slideId, type, titleVi, dialogue } = source.sessions[0].slides[cursor]
    const step = { slideId, type, titleVi, dialogue, choices: [], promptVi: null }
    if (mode === 'unrelated') step.type = 'ToneVisualizerSlide'
    const fixture = {
      profile: { id: 'test', name: 'An' },
      catalog: { nodes: [lesson] },
      dashboard: {
        month: '2026-02',
        days: [],
        saved: [],
        notifications: [],
        progress: [],
        xpTotal: 0,
        streakDays: 0,
        monthStudyMinutes: 0,
      },
      membership: {},
      reviews: { due: 0 },
      attempts: {
        attemptId: 'test',
        nodeId: id,
        number: 1,
        version: lesson.version,
        revision: cursor,
        step,
      },
      answers: { correct: null, revision: 1 },
    }
    if (endpoint === 'answers') {
      answers.push(req.postDataJSON())
      cursor++
    }
    assert.ok(Object.hasOwn(fixture, endpoint))
    return route.fulfill({ json: fixture[endpoint] })
  })
  if (mode === 'missing') await page.route('**/*.mp4', (route) => route.abort())
  if (mode === 'voice') {
    // Local audition only. Never copy test speech into public assets.
    await page.route(base + '/scenes/cafe-v2/hello.mp4', (route) =>
      route.fulfill({ path: resolve(process.env.EV_CAFE_PREVIEW), contentType: 'video/mp4' }),
    )
  }
  await page.goto(base)
  const button = (name) => page.getByRole('button', { name, exact: true })
  await page.locator('button.feature').click()
  await button('Start lesson').click()
  await page.locator('.ev[data-screen=dialogue][aria-busy=false]').waitFor()
  const video = page.locator('.cafe-motion video')
  if (mode === 'unrelated') {
    assert.equal(await video.count(), 0)
    assert.deepEqual(media, [])
    await page.close()
    return
  }
  await video.waitFor()
  await page.waitForLoadState('networkidle')
  assert.deepEqual(media, [base + '/scenes/cafe-v2/poster.webp'])
  assert.equal(await video.evaluate((v) => v.paused && !v.currentSrc), true)
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width)
  assert.deepEqual(await page.locator('.task-dialogue small').allTextContents(), ['Alex', 'Cô Lan'])
  for (const { textVi } of source.sessions[0].slides[0].dialogue)
    assert.ok((await page.locator('.task-dialogue').innerText()).includes(textVi))
  if (process.env.EV_SHOTS)
    await page.screenshot({
      path: resolve(process.env.EV_SHOTS, 'lesson-' + width + '.png'),
      fullPage: true,
    })
  const hello = button('Wave hello'),
    handoff = button('Pass the cup')
  if (mode === 'missing') {
    await hello.click()
    await page.getByRole('status').filter({ hasText: 'Video unavailable' }).waitFor()
    assert.equal(await video.getAttribute('src'), null)
  } else if (mode === 'voice') {
    await hello.click()
    await page.waitForFunction(() => document.querySelector('video').ended)
    assert.ok(await video.evaluate((v) => !v.muted && v.webkitAudioDecodedByteCount > 0))
  } else if (mode === 'measure') {
    for (let i = 0; i < 3; i++) {
      for (const [btn, length] of [
        [hello, 3],
        [handoff, 3.5],
      ]) {
        const stats = await measure(btn)
        assert.ok(stats.firstMs >= 0 && stats.totalVideoFrames > 0)
        assert.equal(stats.duration, length)
        console.log(JSON.stringify({ width, ...stats }))
      }
    }
  } else {
    await hello.press('Enter')
    await page.waitForFunction(() => document.querySelector('video').currentTime > 0.1)
    await button('Pause Wave hello').press('Space')
    assert.equal(await video.evaluate((v) => v.paused), true)
    await hello.click()
    await handoff.click()
    await button('Pause Pass the cup').waitFor()
    assert.equal(await video.getAttribute('src'), '/scenes/cafe-v2/handoff.mp4')
  }
  assert.deepEqual(answers, [])
  await button('Continue').click()
  await page.locator('.ev[data-screen=tone]').waitFor()
  assert.equal(await video.count(), 0)
  assert.deepEqual(answers, [
    {
      nodeId: id,
      version: lesson.version,
      number: 1,
      attemptId: 'test',
      revision: 0,
      slideId: 'P001-S01',
      optionId: null,
    },
  ])
  assert.deepEqual(errors, [])
  await page.close()
}

try {
  console.log('Chromium', browser.version())
  await trial(320, 568, true, 'missing')
  await trial(390, 844, false, 'unrelated')
  await trial(1280, 900, true, 'controls')
  await trial(390, 844, false, 'measure')
  if (process.env.EV_CAFE_PREVIEW) await trial(390, 844, false, 'voice')
} finally {
  await browser.close()
}
