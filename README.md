# Easy Việt workspace

This repository uses one pnpm workspace for the web backend, mobile shell, shared packages, authored lessons, and production tools. The platform directories are scaffolds; framework dependencies and runtime contracts remain gated by the architecture specifications.

| Area | Source of truth |
|---|---|
| Curriculum targets and vocabulary | `content/sources/` |
| Authored lessons and pedagogy reviews | `content/lessons/` |
| Web API and UI | `apps/web/` (Next.js Route Handlers own the backend) |
| iOS and Android shell | `apps/mobile/` (Vite/Capacitor) |
| Platform-independent code | `packages/` |
| Visual source and asset manifests | `assets/` |
| Validators and TTS planning | `tools/` |
| Architecture and ADRs | `docs/` |

Run `pnpm check:content` after changing lesson data or its source catalogs. `pnpm report:coverage` and `pnpm report:tts` provide human-readable coverage and the planned speech inventory. See [workspace layout](docs/workspace-layout.md) for ownership and migration details.

The 50 lessons have valid pedagogy review hashes. Audio, images, translations, runtime schemas, and platform builds have not been approved for production by this layout change.
