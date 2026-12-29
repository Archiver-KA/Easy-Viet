// Verify public exercise props in isolation. No auth, answers or database.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { root, tool } from './preview.mjs'

const { outputFiles } = await tool('esbuild', '0.25.12').build({
  stdin: {
    resolveDir: root,
    loader: 'tsx',
    contents: `
  import {createRoot} from 'react-dom/client'
  import {Options, Draft, ExerciseHeader} from './packages/ui/src/exercise'
  const root=createRoot(document.querySelector('main'))
  window.renderTask=({choices,step})=>root.render(<>
   <ExerciseHeader position={step} total={12} type="SentenceBuilderSlide" title="Luyện tập"/>
   {choices?<Options prompt="Chọn câu" choices={choices} choose={id=>document.querySelector('output').textContent=id}/>:
      <Draft key={step} prompt="Viết câu"/>}
  </>)
 `,
  },
  jsx: 'automatic',
  bundle: true,
  write: false,
  nodePaths: [resolve(process.env.EV_UI_TOOLS, 'node_modules')],
  define: { 'process.env.NODE_ENV': '"production"' },
})
const read = (p) => readFileSync(join(root, p), 'utf8')
const market = JSON.parse(read('content/lessons/nodes/node_hn_l3_local_market.json'))
const options = market.sessions[1].slides[3].interaction.options
const browser = await tool('playwright-core', '1.57.0').chromium.launch({
  executablePath: process.env.CHROMIUM,
  args: ['--disable-gpu'],
})
try {
  const page = await browser.newPage()
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('request', (r) => errors.push(r.url()))
  page.setDefaultTimeout(3000)
  await page.setContent('<main class="ev stack"></main><output></output>')
  for (const name of ['theme', 'layout'])
    await page.addStyleTag({ content: read('packages/ui/src/' + name + '.css') })
  await page.addScriptTag({ content: outputFiles[0].text })
  const render = async (step, choices) => {
    await page.evaluate(
      (data) => {
        window.renderTask(data)
      },
      { step, choices },
    )
    await page.locator('[role=progressbar][aria-valuenow="' + step + '"]').waitFor()
  }
  for (const theme of ['light', 'dark']) {
    await page.locator('main').evaluate((el, theme) => (el.dataset.theme = theme), theme)
    await page.setViewportSize({ width: 320, height: 568 })
    // Synthetic duplicates exercise normalization independently of editorial corrections.
    await render(1, [
      { id: 'o1', textVi: 'cà phê' },
      { id: 'o2', textVi: 'cà  phê'.normalize('NFD') },
      { id: 'o3', textVi: 'trà' },
    ])
    const buttons = page.locator('.answers button')
    assert.equal(await buttons.count(), 2)
    await buttons.last().focus()
    await page.keyboard.press('Enter')
    assert.equal(await page.locator('output').textContent(), 'o3')
    await render(2, options)
    assert.equal(await buttons.count(), new Set(options.map((o) => o.textVi)).size)
    await render(
      3,
      Array.from({ length: 6 }, (_, i) => ({
        id: 'o' + (i + 1),
        textVi: ['ma', 'má', 'mà', 'mả', 'mã', 'mạ'][i],
      })),
    )
    assert.equal(await buttons.count(), 6)
    await render(6)
    const draft = page.getByRole('textbox')
    await draft.fill('Chào buổi sáng!')
    await page.setViewportSize({ width: 568, height: 320 })
    assert.equal(await draft.inputValue(), 'Chào buổi sáng!')
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    await render(12)
    assert.equal(await draft.inputValue(), '')
  }
  assert.deepEqual(errors, [])
  console.log(
    'PASS exercise kit in two themes, duplicate labels, stable IDs, keyboard, six tones and draft isolation',
  )
} finally {
  await browser.close()
}
