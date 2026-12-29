// Invoked only by the isolated smoke harness. No test identities in the app bundle.
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import assert from 'node:assert/strict'
import { db } from '@easy-viet/db'
import { screens } from '../../../packages/ui/src/model.ts'

export async function browserJourney(lesson, pro) {
  const base = process.env.BETTER_AUTH_URL
  assert.equal(base, 'http://127.0.0.1:3127')
  const tool = createRequire(resolve(process.env.EV_UI_TOOLS, 'package.json'))
  assert.equal(tool('playwright-core/package.json').version, '1.57.0')
  const browser = await tool('playwright-core').chromium.launch({
    executablePath: process.env.CHROMIUM,
    args: ['--disable-gpu'],
  })
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    timezoneId: 'Asia/Ho_Chi_Minh',
  })
  page.setDefaultTimeout(7500)
  const failures = [],
    seen = new Set()
  page.on('pageerror', (err) => failures.push(err.message))
  const screen = async (id) => {
    await page.locator('.ev[data-screen="' + id + '"][aria-busy=false]').waitFor()
    if (!seen.has(id)) {
      for (const role of ['button', 'searchbox', 'textbox', 'progressbar']) {
        assert.equal(
          await page.getByRole(role, { name: '', exact: true }).count(),
          0,
          id + ' unnamed ' + role,
        )
      }
    }
    if ((!seen.has(id) || id === 'recall') && process.env.EV_LAYOUT_MATRIX === '1') {
      const original = page.viewportSize()
      for (const [width, height] of [
        [1920, 1080],
        [1440, 900],
        [2560, 1080],
        [768, 1024],
        [390, 844],
        [844, 390],
        [320, 568],
        [568, 320],
      ]) {
        await page.setViewportSize({ width, height })
        const widths = await page.locator('.ev').evaluate((el) => {
          const t = el.dataset.theme
          try {
            return ['light', 'dark'].map((theme) => {
              el.dataset.theme = theme
              return document.documentElement.scrollWidth
            })
          } finally {
            el.dataset.theme = t
          }
        })
        assert.ok(
          widths.every((n) => n <= width + 1),
          id + ' overflow at ' + width + ' ' + widths,
        )
      }
      await page.setViewportSize(original)
    }
    seen.add(id)
    assert.ok(
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
      id + ' overflow',
    )
  }
  const button = (name, within = page) =>
    within.getByRole('button', { name, exact: typeof name === 'string' }).first()
  const click = async (name, within = page) => button(name, within).click()
  const main = page.locator('main'),
    nav = page.locator('nav')
  const tab = async (name) => click(name, nav)
  const capture = async (id) => {
    if (process.env.EV_SHOTS) await page.screenshot({ path: resolve(process.env.EV_SHOTS, id + '.png') })
  }
  let cancel = true
  try {
    await page.route('https://accounts.google.com/**', (route) => {
      const u = new URL(route.request().url()),
        q = u.searchParams
      const callback = new URL(q.get('redirect_uri'))
      assert.equal(callback.href, base + '/api/auth/callback/google')
      assert.equal(q.get('code_challenge_method'), 'S256')
      callback.searchParams.set('state', q.get('state'))
      if (cancel) callback.searchParams.set('error', 'access_denied')
      else callback.searchParams.set('code', 'test-' + q.get('code_challenge'))
      return route.fulfill({ status: 302, headers: { location: callback.href } })
    })
    await page.goto(base)
    for (const s of ['launch', 'opening', 'ready']) {
      await screen(s)
      await page.locator('.launch').click()
    }
    for (const s of ['welcome', 'vietnam', 'practice']) {
      await screen(s)
      await click('Next')
    }
    await screen('start')
    await click('Create account')
    await screen('register')
    await click('Continue with Google')
    await screen('login')
    await page.locator('.ev').getByRole('alert').waitFor()
    assert.equal(await db.user.count({ where: { email: 'oauth@example.invalid' } }), 0)
    cancel = false
    await click('Continue with Google')
    await screen('language')
    await click(/日本語/, main)
    await main.locator('button[aria-pressed=true]').filter({ hasText: '日本語' }).waitFor()
    await click('Continue', main)
    await screen('voice')
    await click('Continue', main)
    await screen('today')
    const user = await db.user.findUniqueOrThrow({ where: { email: 'oauth@example.invalid' } })
    assert.equal(user.nativeLang, 'JA')
    assert.equal(
      (await db.account.findFirstOrThrow({ where: { userId: user.id } })).providerId,
      'google',
    )
    await capture('today')
    await click('Change appearance')
    await page.reload()
    await screen('today')
    assert.equal(await page.locator('.ev').getAttribute('data-theme'), 'dark')
    await page.setViewportSize({ width: 1440, height: 900 })
    await screen('today')
    await capture('desktop')
    await page.setViewportSize({ width: 844, height: 390 })
    await tab('Plan')
    await screen('calendar')
    await click('Previous month', main)
    await screen('calendar')
    await click('Next month', main)
    await screen('calendar')
    await page.setViewportSize({ width: 390, height: 844 })
    await button('13', main).focus()
    await page.keyboard.press('Tab')
    assert.equal(await main.locator('.calendar :focus').getAttribute('aria-label'), '14')
    assert.match(await button('14', main).getAttribute('aria-description'), /, 14 [A-Za-z]+ [0-9]{4}$/)
    await page.keyboard.press('Space')
    await main.locator('.calendar [aria-label="14"][aria-pressed=true]').waitFor()
    await page.setViewportSize({ width: 844, height: 390 })
    await screen('calendar')
    await page.setViewportSize({ width: 390, height: 844 })
    await screen('calendar')
    assert.equal(await button('14', main).getAttribute('aria-pressed'), 'true')
    await capture('calendar')
    await tab('Profile')
    await screen('profile')
    for (const [name, s] of [
      ['Edit profile', 'edit'],
      ['Appearance', 'appearance'],
      ['About Easy Viet', 'about'],
      ['Membership', 'membership'],
    ]) {
      await click(name, main)
      await screen(s)
      await tab('Profile')
    }
    await click('Support', main)
    await screen('support')
    await click('Connection help', main)
    await screen('offline')
    await tab('Explore')
    await screen('journeys')
    await click('Explore Vietnam', main)
    await screen('explore')
    await click('Hà Nội', main)
    await screen('hanoi')
    await main.getByText(pro.node.titleVi, { exact: false }).first().click()
    await screen('lesson')
    await click('Start lesson', main)
    await screen('locked')
    await tab('Search')
    await screen('search')
    await click('Filters', main)
    await screen('filter')
    await main.locator('input').fill('pho co')
    await main.locator('.row').filter({ hasText: lesson.node.titleVi }).click()
    await screen('lesson')
    // Drop the response after commit. Only a fresh read may resolve this write.
    let writes = 0
    await page.route(base + '/api/v1/saved', async (route) => {
      writes++
      const response = await route.fetch()
      assert.equal(response.status(), 200)
      await route.abort('connectionreset')
    })
    await click('Save lesson', main)
    await page.locator('.ev [role=alert]').waitFor()
    assert.equal(await main.evaluate((el) => Boolean(el.closest('[inert]'))), true)
    await click('Reload')
    await screen('today')
    assert.equal(writes, 1)
    await page.unroute(base + '/api/v1/saved')
    await tab('Explore')
    await main.locator('.row').filter({ hasText: lesson.node.titleVi }).click()
    await button('Remove from saved', main).waitFor()
    await click('Saved lessons', main)
    await screen('saved')
    await main.locator('.row').filter({ hasText: lesson.node.titleVi }).click()
    await click(/sessions/, main)
    await screen('sessions')
    await click('Start lesson', main)
    const slides = lesson.sessions.flatMap((s) => s.slides)
    const resumeAt = async (expected) => {
      await click('Reload')
      await screen('today')
      await click('Notifications', page.locator('header'))
      await screen('notifications')
      await main.locator('.row').filter({ hasText: lesson.node.titleVi }).click()
      await click('Resume lesson', main)
      await screen(expected)
    }
    const persisted = async () => {
      const { id } = await db.userNodeProgress.findFirstOrThrow({
        where: { userId: user.id, nodeId: lesson.node.id },
      })
      return db.learningAttempt.findFirstOrThrow({ where: { progressId: id, number: 1 } })
    }
    for (const [i, s] of slides.entries()) {
      const number = i % 6
      const expected = ['dialogue', 'tone', 'menu', 'request', 'order', 'transfer'][number]
      await screen(expected)
      const meter = main.getByRole('progressbar')
      assert.equal(await meter.getAttribute('aria-valuenow'), String(i + 1))
      assert.equal(await meter.getAttribute('aria-valuemax'), String(slides.length))
      if (i === 1) await capture('practice')
      const task = s.interaction
      if (!task) {
        await click(i === slides.length - 1 ? 'Finish lesson' : 'Continue', main)
        continue
      }
      const choose = async (correct) => {
        const idx = task.options.findIndex((o) => (o.id === task.correctOptionId) === correct)
        await main.locator('.answers button').nth(idx).click()
        if (number === 4) {
          await screen('sentence')
          if (i === 4 && !correct) {
            await page.setViewportSize({ width: 844, height: 390 })
            await main.getByText(task.options[idx].textVi, { exact: true }).first().waitFor()
            await click('Choose again', main)
            await screen('order')
            await page.setViewportSize({ width: 390, height: 844 })
            await main.locator('.answers button').nth(idx).click()
            await screen('sentence')
          }
          await click('Check sentence', main)
        }
      }
      if (i === 1) {
        const before = await persisted()
        await page.context().setOffline(true)
        await page.waitForFunction(() => !navigator.onLine)
        await choose(false)
        await page.locator('.ev [role=alert]').filter({ hasText: 'offline' }).waitFor()
        assert.deepEqual(await persisted(), before)
        await page.context().setOffline(false)
        await resumeAt(expected)
        assert.deepEqual(await persisted(), before)
      }
      if (i === 3) {
        // A scored error commits, but the browser never receives the receipt.
        const before = await persisted()
        let submitted = 0
        await page.route(base + '/api/v1/answers', async (route) => {
          submitted++
          const response = await route.fetch()
          assert.equal(response.status(), 200)
          assert.equal((await response.json()).correct, false)
          await route.abort('connectionreset')
        })
        await choose(false)
        await page.locator('.ev [role=alert]').waitFor()
        await page.unroute(base + '/api/v1/answers')
        await resumeAt(expected)
        const after = await persisted()
        assert.equal(submitted, 1)
        assert.equal(after.revision, before.revision + 1)
        assert.equal(after.cursor, before.cursor)
        assert.equal(after.mistakes, 1)
        assert.equal(after.units, before.units)
      } else if (i < 6 || i === 9) {
        await choose(false)
        await screen(
          ['retry', 'retry', 'menuRetry', 'requestRetry', 'orderRetry', 'transferRetry'][number],
        )
        await click('Retry', main)
      }
      await choose(true)
      await screen('correct')
      await main.locator('[role=status]').getByText(task.answerVi, { exact: true }).first().waitFor()
      if (i === 3) assert.equal((await persisted()).units, 9)
      await click('Continue', main)
    }
    await screen('passed')
    await click('Review vocabulary', main)
    const devtools = await page.context().newCDPSession(page)
    await devtools.send('DOM.enable')
    await devtools.send('CSS.enable')
    async function rendered(selector, expected) {
      const target = main.locator(selector)
      assert.equal(await target.innerText(), expected)
      await page.evaluate(() => document.fonts.ready.then(() => true))
      const { root } = await devtools.send('DOM.getDocument')
      const { nodeId } = await devtools.send('DOM.querySelector', {
        nodeId: root.nodeId,
        selector: 'main ' + selector,
      })
      const { fonts } = await devtools.send('CSS.getPlatformFontsForNode', { nodeId })
      assert.ok(fonts.some((f) => f.glyphCount > 0))
      if ((await target.getAttribute('lang')) === 'zh') {
        assert.ok(!fonts.some((f) => f.familyName === 'Noto Sans CJK JP'))
      }
      console.log('Font', await target.getAttribute('lang'), fonts.map((f) => f.familyName).join(', '))
    }
    for (const [lang, label, text] of [
      ['ja', '日本語', 'こんにちは'],
      ['ko', '한국어', '안녕하세요'],
      ['zh', '中文', '你好'],
      ['en', 'English', 'hello'],
    ]) {
      if (lang !== 'ja') {
        await tab('Profile')
        await click('Edit profile', main)
        await click(/^Language/, main)
        await screen('language')
        await button(label, main).press('Enter')
        await main.locator('button[aria-pressed=true]').filter({ hasText: label }).waitFor()
        await screen('language')
        await tab('Profile')
        await click(/^Vocabulary review/, main)
      }
      await screen('review')
      assert.equal(await main.locator('.card h1[lang=vi]').innerText(), 'xin chào')
      assert.equal(await main.locator('.card p[lang]').count(), 0)
      await button('Show meaning', main).press('Enter')
      await screen('recall')
      assert.equal(await page.locator('html').getAttribute('lang'), 'en')
      await rendered('.card p[lang=' + lang + ']', text)
      if (lang === 'ja') await rendered('.card h1[lang=vi]', 'xin chào')
    }
    await devtools.detach()
    assert.equal(await db.cardReview.count({ where: { card: { userId: user.id } } }), 0)
    await click('Word detail', main)
    await screen('word')
    await click('Got it', main)
    await screen('reviewResult')
    await tab('Profile')
    await click('My progress', main)
    await screen('progress')
    await click('My pathway', main)
    await screen('pathway')
    await click('Study time', main)
    await screen('time')
    const bars = main.getByRole('progressbar')
    assert.ok((await bars.count()) > 0)
    for (const bar of await bars.all()) {
      assert.match(await bar.getAttribute('aria-label'), /^\d{4}-\d{2}-\d{2}$/)
      const detail = await bar.locator('..').locator('small').innerText()
      assert.equal(await bar.getAttribute('aria-valuetext'), detail)
      assert.equal(parseInt(detail, 10), Number(await bar.getAttribute('value')))
    }
    await tab('Profile')
    await click('Sign out', main)
    await screen('signout')
    await click('Sign out', main)
    await screen('login')
    assert.equal((await page.request.get(base + '/api/v1/profile')).status(), 401)
    await click('Continue with Google')
    await screen('today')
    const stats = await db.userNodeProgress.findMany({ where: { userId: user.id } })
    assert.equal(stats.length, 1)
    assert.equal(stats[0].attempts, 1)
    assert.equal(stats[0].isPassed, true)
    assert.equal(await db.savedNode.count({ where: { userId: user.id } }), 1)
    assert.equal(await db.cardReview.count({ where: { card: { userId: user.id } } }), 1)
    // A later failed attempt must be shown as failed without revoking mastery.
    const post = async (path, data) => {
      const response = await page.request.post(base + '/api/v1/' + path, {
        data,
        headers: { origin: base },
      })
      assert.equal(response.status(), 200, path)
      return response.json()
    }
    const catalog = await (await page.request.get(base + '/api/v1/catalog')).json()
    const nodeId = lesson.node.id
    const identity = { nodeId, number: 2, version: catalog.nodes.find((n) => n.id === nodeId).version }
    const { attemptId } = await post('attempts', identity)
    let revision = 0,
      missed = 0
    for (const s of slides) {
      const task = s.interaction
      const input = { ...identity, attemptId, slideId: s.id }
      if (s.maxPoints > 0 && missed++ < 7) {
        const optionId = task.options.find((o) => o.id !== task.correctOptionId).id
        for (let i = 0; i < 10; i++) await post('answers', { ...input, optionId, revision: revision++ })
      }
      await post('answers', { ...input, revision: revision++, optionId: task?.correctOptionId ?? null })
    }
    await page.reload()
    await screen('today')
    await tab('Explore')
    await main.locator('.row').filter({ hasText: lesson.node.titleVi }).click()
    await click('Last result', main)
    await screen('again')
    const result = (await post('attempts', identity)).result
    assert.equal(result.lastPassed, false)
    assert.equal(result.isPassed, true)
    assert.equal(result.bestScorePct, stats[0].bestScorePct)
    // Isolated quota fixture. Signed events are exercised separately by billing.mjs.
    const startsAt = new Date(Date.now() - 60000),
      endsAt = new Date(Date.now() + 86400000)
    const contract = await db.billingContract.create({
      data: {
        provider: 'creem',
        userId: user.id,
        productId: 'prod_six',
        plan: 'SIX',
        customerId: 'cust_browser',
        externalId: 'sub_browser',
        transactionId: 'tran_browser',
        state: 'ACTIVE',
        providerTime: startsAt,
        startsAt,
        endsAt,
      },
    })
    await db.effectiveAccess.create({
      data: {
        userId: user.id,
        selectedId: contract.id,
        cycleStart: startsAt,
        cycleEnd: endsAt,
        used: 6,
      },
    })
    await tab('Explore')
    await main.locator('.row').filter({ hasText: pro.node.titleVi }).click()
    await click('Start lesson', main)
    await screen('limit')
    // Another session invalidates the cookie before the next calendar request.
    await db.session.deleteMany({ where: { userId: user.id } })
    await tab('Plan')
    await click('Next month', main)
    await screen('login')
    await page.getByText('Your session ended. Sign in again.').waitFor()
    assert.equal(await nav.count(), 0)
    assert.equal(await db.userNodeProgress.count({ where: { userId: user.id, nodeId: pro.node.id } }), 0)
    assert.deepEqual(
      screens.filter((s) => !seen.has(s)),
      [],
    )
    assert.deepEqual(failures, [])
    console.log(
      'Browser states',
      seen.size,
      'not visited',
      screens.filter((s) => !seen.has(s)),
    )
  } catch (e) {
    console.error(
      'Browser stopped after',
      Array.from(seen).at(-1),
      'on',
      await page.locator('.ev').getAttribute('data-screen'),
      'page errors',
      failures.length,
    )
    await capture('failure')
    throw e
  } finally {
    await browser.close()
  }
}
