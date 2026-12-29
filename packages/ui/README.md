# Shared presentation

Private React views and styles exported to the Next web shell. No platform imports or backend actions. The host supplies the view model and handles intents. Never use the test host for authorization, course access, account state, charging or persistence.

## Compatibility evidence for the UI fixture

| Boundary | Version / verification |
| --- | --- |
| Repository | Node 24.22.3 and pnpm 11.25.0, existing frozen lockfile |
| External browser fixture | React and React DOM 19.1.0, esbuild 0.25.12, Playwright Core 1.57.0 |
| Type checks | TypeScript 5.9.2 and @types/react 19.1.10 |
| Vite, Capacitor, native SDKs and release builds | Unverified. Gates 01, 03, 04 and contracts in 39–42 remain open. |

The isolated fixture tool versions are not proposed application dependencies. No production schema, auth, scene camera, entitlement or assessment policy is established here.

## Changing the presentation

- `src/theme.css` owns the scoped CSS variables, light 100 swatches, dark overrides, spacing, type, radii, tap target and navigation blur. Neutral backgrounds and ink are separate from the accent families. Override variables on the root `.ev` element.
- `src/layout.css` handles container widths, low landscape height, safe areas, reduced transparency and selected/focused tabs. Only navigation uses backdrop blur. CSS does not remount the active task on rotation.
- `src/controls.tsx` contains common controls. Hugeicons Stroke Rounded paths are adapted from the supplied reference, with five locally filled variants. The MIT notice is included. Set `--ev-art` at the host boundary to supply the four illustration quadrants used in the reference.
- `src/model.ts` describes presentation props. The view renders supplied values and forwards selections. It does not validate a learning session, calculate mastery, approve purchases or persist progress. There is no production route or public package export in this change.
- `tests/ui/fixture.tsx` supplies ephemeral browser data for the 54 reference states. It takes the first session of the existing Hà Nội phở lesson. The fourth question follows the lesson, not the pronoun mockup. The fifth choice's answer supplies a word-order demo only. The sample results, membership, login, language/voice choices, review and offline screens are visual fixtures. Do not ship the fixture or its answer data to clients.
- `tests/fixtures/ui/art.webp` is a reduced-size derivative of the user-provided HTML illustration sheet for this fixture. It is not a production scene or a replacement for the SVG pipeline.

## Reproduce from the repository root

Use the existing Node and pnpm pins for content checks. For the isolated browser test, use the external package directory below with its own lockfile, outside the workspace. Set CHROMIUM to the executable for Chromium 143. The runner uses no web server, network requests, accounts or API keys.

```sh
pnpm install --frozen-lockfile
pnpm check:content
export EV_UI_TOOLS="$(mktemp -d)"
npm install --prefix "$EV_UI_TOOLS" --save-exact react@19.1.0 react-dom@19.1.0 esbuild@0.25.12 playwright-core@1.57.0 typescript@5.9.2 @types/react@19.1.10 @types/react-dom@19.1.9
node "$EV_UI_TOOLS/node_modules/typescript/bin/tsc" --noEmit --jsx react-jsx --resolveJsonModule --allowSyntheticDefaultImports --module esnext --moduleResolution bundler --target es2022 --strict --typeRoots "$EV_UI_TOOLS/node_modules/@types" --types react,react-dom --skipLibCheck tests/ui/fixture.tsx
node tests/ui/preview.mjs "$EV_UI_TOOLS/preview.html"
node tests/ui/smoke.mjs
```

The preview opens on Today. Append `?screen=launch` for onboarding or `?screen=calendar&theme=dark` for the dark calendar. The smoke test checks the six proposed viewport sizes in spec 40 plus 320×568 and 568×320. It verifies layout and icon state, then navigates all states on phone portrait, phone landscape and desktop in both themes. It checks rotation with a partially built sentence and a selected date. These are UI checks, not cross-platform acceptance, pixel baselines or native-device tests.

## Web exercise components

`@easy-viet/ui/exercise` exports ExerciseHeader, Dialogue, Options,
SentenceCheck, Draft and VerdictCard. The host supplies a public step and
handles intents. Choices use their original IDs. Repeated identical display
labels render once. The server rejects a label shared with the keyed answer.
Sentence confirmation sends the selected option ID. Draft text is local to
one ungraded prompt and is discarded on unmount. A new prompt must have a
distinct React key. The result and penalty are server decisions.

Run `node tests/ui/exercise.mjs` with the external tools above for both themes,
keyboard input, duplicate labels, six choices, rotation and draft reset.
