import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve, join } from 'node:path'
import { tmpdir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { pathToFileURL } from 'node:url'

export const root = fileURLToPath(new URL('../../', import.meta.url))
const toolDir = process.env.EV_UI_TOOLS
if (!toolDir)
  throw Error(
    'Set EV_UI_TOOLS to the external test tooling directory documented in packages/ui/README.md.',
  )
const tools = createRequire(resolve(toolDir, 'package.json'))
export function tool(name, version) {
  if (tools(name + '/package.json').version !== version)
    throw Error('Unexpected ' + name + ' test version')
  return tools(name)
}
const read = (path) => readFileSync(join(root, path), 'utf8')
export async function preview(output) {
  tool('react', '19.1.0')
  tool('react-dom', '19.1.0')
  const { outputFiles } = await tool('esbuild', '0.25.12').build({
    entryPoints: [join(root, 'tests/ui/fixture.tsx')],
    jsx: 'automatic',
    bundle: true,
    write: false,
    minify: true,
    define: { 'process.env.NODE_ENV': '"production"' },
    nodePaths: [resolve(toolDir, 'node_modules')],
    legalComments: 'inline',
  })
  const art = readFileSync(join(root, 'tests/fixtures/ui/art.webp')).toString('base64')
  const css = read('packages/ui/src/theme.css') + read('packages/ui/src/layout.css')
  const license = read('packages/ui/LICENSE-Hugeicons.md')
  writeFileSync(
    output,
    `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Easy Viet · UI fixture</title>
 <style>body{margin:0}#root{--ev-art:url(data:image/webp;base64,${art})}${css}</style>
 <div id="root"></div><script>${outputFiles[0].text.replace(/<\/script/gi, '<\\/script')}</script><!--${license}--></html>`,
  )
}
if (import.meta.url === pathToFileURL(process.argv[1]).href)
  await preview(process.argv[2] ?? join(tmpdir(), 'easy-viet-ui.html'))
