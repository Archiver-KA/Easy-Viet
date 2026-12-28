# Workspace layout and ownership

This pnpm monorepo gives web, mobile, lesson authoring and asset production one repository without copying domain state between platforms. The directory choice is recorded in [ADR-006](adr/ADR-006-workspace-layout.md). Architecture authorities and open implementation gates remain in [document 41](specs/41_implementation_dependency_plan.md).

| Path | Owner and rule |
|---|---|
| `apps/web/` | Next.js web shell and the only API backend. Web adapters and server secrets stay here. |
| `apps/mobile/` | React/Vite/Capacitor shell for iOS and Android; native adapters stay here. It calls the same API. |
| `packages/contracts/` | Future canonical versioned API/content runtime schemas and checked TypeScript types. No duplicate platform contract. |
| `packages/learning-core/` | Pure learning calculations; backend authorizes and persists effects. |
| `packages/scene-core/` | SceneManager, camera and navigation authority. |
| `packages/renderer/`, `packages/ui/`, `packages/api-client/` | Shared presentation and transport without Next.js/Vite/Capacitor runtime imports. |
| `packages/platform-ports/` | Interfaces injected by app-local adapters. |
| `packages/db/` | Server-only future Prisma code and migrations, never imported into mobile. |
| `packages/asset-compiler/` | Build-time SVG validation and asset-manifest generation. |
| `content/sources/` | Single source for the curriculum matrix, master nodes, full syllabus and vocabulary catalog. |
| `content/lessons/nodes/`, `content/lessons/reviews/` | Authoring JSON and independent pedagogy approvals tied to JSON SHA-256. |
| `content/manifests/`, `assets/manifests/` | Generated versioned indexes when production begins; no placeholder URLs. |
| `assets/source/`, `assets/reference/` | Canonical editable visuals and reference art. |
| `tools/curriculum/`, `tools/tts/` | Offline validators, coverage, quiz audit and NVIDIA TTS inventory. |
| `docs/specs/`, `docs/adr/` | Architecture contracts and decisions. |

## Content flow

`content/sources` → `content/lessons/nodes` → validator and pedagogy review → versioned content/asset manifests → the one web backend → web and mobile. TTS requests are generated from a frozen lesson version and its voice plan. Dialogue text, speaker and source slide remain traceable; generated audio binaries belong in the approved asset store.

Run `pnpm check:content` after changing any source or lesson. It checks quotas, source alignment, each node's validator, current review hashes, answer-position balance and learner-facing exposure of new vocabulary. `pnpm report:tts` estimates the dialogue audio units. Changing a JSON file invalidates its review hash even if its path stays the same. A file move alone preserves the hash.

## Migration from `Vietslide/`

| Old | New |
|---|---|
| `Vietslide/Docs/04_*.csv`, `07_*.csv`, `13b_*.md`, `27_vocabulary_catalog.csv` | `content/sources/` |
| `Vietslide/Content/node_*.json` | `content/lessons/nodes/` |
| `Vietslide/Content/reviews/` | `content/lessons/reviews/` |
| `Vietslide/Docs/*_*.mjs` | `tools/curriculum/` or `tools/tts/` |
| Other `Vietslide/Docs/` files | `docs/specs/` and `docs/adr/` |
| `Vietslide/Character/` | `assets/source/characters/` |

The moved JSON and source CSV bytes are unchanged. Review records and documentation commands now point to the new paths. The workspace lockfile pins pnpm's package graph with no external runtime dependency yet. The root Node/pnpm versions pin authoring-tool execution; framework dependency compatibility and exact versions remain gates in document 39 before platform implementation.
