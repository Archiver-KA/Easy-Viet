import assert from 'node:assert/strict'
import { mkdtempSync, rmSync, readFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import { preview, tool, root } from './preview.mjs'

const dir = mkdtempSync(join(tmpdir(), 'ev-ui-'))
const file = join(dir, 'ui.html')
const source = JSON.parse(
  readFileSync(join(root, 'content/lessons/nodes/node_hn_l2_order_pho.json'), 'utf8'),
)
const session = source.sessions[0]
const url = pathToFileURL(file).href
const matrix = [
  [1920, 1080],
  [1440, 900],
  [2560, 1080],
  [768, 1024],
  [390, 844],
  [844, 390],
  [320, 568],
  [568, 320],
]
const errors = []
const tested = new Set()
const browser = await tool('playwright-core', '1.57.0').chromium.launch({
  executablePath: process.env.CHROMIUM,
  args: ['--disable-gpu'],
})
try {
  await preview(file)
  const page = await browser.newPage({
    locale: 'en-GB',
    timezoneId: 'Asia/Ho_Chi_Minh',
    deviceScaleFactor: 1,
    reducedMotion: 'reduce',
  })
  page.setDefaultTimeout(3000)
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text())
  })
  page.on('request', (req) => {
    if (!req.url().startsWith('file:') && !req.url().startsWith('data:')) errors.push(req.url())
  })
  const set = ([width, height]) => page.setViewportSize({ width, height })
  const expectView = async (id) => {
    await page.locator('[data-screen="' + id + '"]').waitFor()
    tested.add(id)
  }
  const open = async (id, theme = 'light') => {
    await page.goto(url + '?screen=' + id + '&theme=' + theme)
    await expectView(id)
  }
  const click = async (selector, id) => {
    await page.locator(selector).first().click()
    if (id) await expectView(id)
  }
  const button = async (label, id) => {
    await page.getByRole('button', { name: label, exact: true }).first().click()
    if (id) await expectView(id)
  }
  const primary = (id) => click('main button.action,.onboard button.action', id)
  const tab = (s, id) => click('.rail [aria-label="' + s + '"]', id)
  const row = async (text, id) => {
    await page.locator('main .row').filter({ hasText: text }).first().click()
    await expectView(id)
  }
  const verifyLayout = async () => {
    const problem = await page.evaluate(() => {
      const { innerWidth: w } = window
      const errors = []
      if (document.documentElement.scrollWidth > w + 1) errors.push('horizontal page overflow')
      const rail = document.querySelector('.rail')
      if (rail?.offsetWidth) {
        if (rail.textContent.trim() || rail.querySelectorAll('button[aria-label]').length !== 5)
          errors.push('tab labels')
        if (
          [...rail.querySelectorAll('[data-variant=solid]')].filter(
            (a) => a.getClientRects().length,
          ).length !== 1
        )
          errors.push('active icon')
      }
      for (const el of document.querySelectorAll(
        'button,input,.card,.row,h1,h2,.pill,.answers,.stat,.tray',
      )) {
        if (!el.getClientRects().length) continue
        const r = el.getBoundingClientRect(),
          s = getComputedStyle(el)
        if (r.right > w + 1 || r.left < -1 || el.scrollWidth > el.clientWidth + 2)
          errors.push(el.className + ' ' + el.textContent.slice(0, 24))
        if (s.backgroundImage.includes('gradient') || s.backdropFilter !== 'none')
          errors.push('card paint')
      }
      return errors
    })
    assert.deepEqual(problem, [], JSON.stringify([page.url(), page.viewportSize(), problem]))
  }
  const roster = await tool('esbuild', '0.25.12').build({
    entryPoints: [join(root, 'packages/ui/src/model.ts')],
    bundle: true,
    write: false,
    format: 'esm',
  })
  const { screens } = await import(
    'data:text/javascript;base64,' + Buffer.from(roster.outputFiles[0].contents).toString('base64')
  )
  assert.equal(new Set(screens).size, 54)
  const soft = {
    purple: '#e2dafb',
    green: '#dff6ea',
    blue: '#dcf3ff',
    red: '#fdd8e1',
    yellow: '#fff3d6',
    pink: '#fdddf8',
    orange: '#ffe8e1',
    cell: '#ebebef',
  }
  await set([1440, 900])
  await open('today')
  const actual = await page.locator('.ev').evaluate(
    (el, keys) =>
      Object.fromEntries(
        keys.map((k) => [
          k,
          getComputedStyle(el)
            .getPropertyValue('--ev-' + k)
            .trim()
            .toLowerCase(),
        ]),
      ),
    Object.keys(soft),
  )
  assert.deepEqual(actual, soft)
  assert.equal(
    await page.locator('.feature').evaluate((el) => getComputedStyle(el).backgroundColor),
    'rgb(255, 243, 214)',
  )
  let checks = 0
  for (const theme of ['light', 'dark']) {
    for (const id of screens) {
      await open(id, theme)
      for (const size of matrix) {
        await set(size)
        await verifyLayout()
        checks++
      }
    }
    console.log(theme, checks, 'layouts checked')
  }
  tested.clear()
  for (const theme of ['light', 'dark'])
    for (const size of [
      [390, 844],
      [844, 390],
      [1440, 900],
    ]) {
      await set(size)
      await open('launch', theme)
      for (const id of ['opening', 'ready', 'welcome']) await click('.launch', id)
      for (const id of ['vietnam', 'practice', 'start']) await primary(id)
      await button('Create account', 'register')
      await primary('language')
      await row('日本語', 'language')
      await primary('voice')
      await row('Southern', 'voice')
      await primary('today')
      await tab('Profile', 'profile')
      await page.getByText('日本語 · Southern Vietnamese').waitFor()
      await row('Appearance', 'appearance')
      await click('[data-preview=dark]')
      assert.equal(await page.locator('.ev').getAttribute('data-theme'), 'dark')
      await click('[data-preview=light]')
      assert.equal(await page.locator('.ev').getAttribute('data-theme'), 'light')
      await click('[data-preview=' + theme + ']')
      await primary('profile')
      assert.equal(await page.locator('.ev').getAttribute('data-theme'), theme)
      await row('Edit profile', 'edit')
      await button('Back', 'profile')
      await row('Support', 'support')
      await primary('offline')
      await primary('support')
      await button('Back', 'profile')
      await row('About', 'about')
      await primary('profile')
      await row('Sign out', 'signout')
      await primary('start')
      await primary('login')
      await primary('today')
      await click('.app-head [aria-label=Notifications]', 'notifications')
      await row('Pick up', 'lesson')
      await row('sessions', 'sessions')
      await row('Dialogue', 'dialogue')
      await click('main .pill', 'word')
      await primary('dialogue')
      await primary('tone')
      const choose = async (index, right, id) => {
        const task = session.slides[index].interaction
        const option = task.options.find((o) => (o.id === task.correctOptionId) === right)
        await page
          .locator('main .answers button')
          .filter({ hasText: option.textVi })
          .first()
          .click()
        await expectView(id)
      }
      await choose(1, false, 'retry')
      await primary('tone')
      await choose(1, true, 'correct')
      await primary('menu')
      await choose(2, false, 'menuRetry')
      await primary('menu')
      await choose(2, true, 'request')
      await choose(3, false, 'requestRetry')
      await primary('request')
      await choose(3, true, 'order')
      await click('.bank button', 'orderRetry')
      await primary('order')
      const words = session.slides[4].interaction.answerVi.split(' ')
      const place = (word) =>
        page.locator('.bank').getByRole('button', { name: word, exact: true }).click()
      await place(words[0])
      await button('Reset sentence')
      await place(words[0])
      await set(size[0] === 390 ? [844, 390] : [390, 844])
      await page.locator('.tray button').getByText(words[0], { exact: true }).waitFor()
      await set(size)
      for (const w of words.slice(1)) await place(w)
      await expectView('sentence')
      await primary('transfer')
      await choose(5, false, 'transferRetry')
      await primary('transfer')
      await choose(5, true, 'passed')
      await primary('review')
      await primary('recall')
      await button('Again', 'review')
      await primary('recall')
      await button('Got it', 'reviewResult')
      await button('Go home', 'today')
      await tab('Plan', 'calendar')
      await click('.calendar [aria-label="9"]')
      await set([844, 390])
      await page.getByText('No sessions scheduled.').first().waitFor()
      await set([390, 844])
      await page.locator('.calendar [aria-label="9"][aria-pressed=true]').waitFor()
      await set(size)
      await click('.calendar [aria-label="16"]')
      await button('Study time', 'time')
      await button('Overview', 'progress')
      await button('Pathway', 'pathway')
      await tab('Search', 'search')
      await page.getByRole('searchbox').fill('pho bo')
      await row('Gọi tô', 'lesson')
      await button('Back', 'today')
      await tab('Search', 'search')
      await page.getByRole('searchbox').fill('zzzz')
      await page.getByText('No lessons found.').waitFor()
      await page.getByRole('searchbox').fill('')
      await button('Filters', 'filter')
      await button('Travel')
      await row('Vịnh Hạ Long', 'explore')
      await tab('Explore', 'journeys')
      await primary('saved')
      await row('Phố cổ', 'hanoi')
      await row('Đi chợ', 'locked')
      await primary('again')
      await primary('dialogue')
      await button('Back', 'lesson')
      await button('Back', 'today')
      await tab('Profile', 'profile')
      await row('Membership', 'membership')
      await primary('limit')
      await primary('sessions')
      await open('today', theme)
      await page.locator('.rail button').first().focus()
      await page.keyboard.press('Tab')
      await page.locator('.rail [aria-label=Search] [data-variant=solid]').waitFor()
      await page.keyboard.press('Enter')
      await expectView('search')
      assert.deepEqual(
        screens.filter((id) => !tested.has(id)),
        [],
      )
      console.log('Flow coverage', theme, size, tested.size)
      tested.clear()
    }
  assert.deepEqual(errors, [])
  console.log('PASS', checks, 'layouts, 6 journeys, zero browser errors')
} finally {
  await browser.close()
  rmSync(dir, { recursive: true, force: true })
}
