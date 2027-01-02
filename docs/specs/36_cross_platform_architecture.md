# 36. Cross-platform architecture
Status: approved decisions; documentation consistency reviewed; implementation gates open.

A1–A5: Next.js App Router web and one Next.js API backend; React/Vite/Capacitor mobile shells for iOS and Android; pnpm workspace; shared core, renderer and UI; online-first asset cache. Platform shells remain separate.
J1/J6: shared packages must not import Next.js, Vite or Capacitor runtime. One versioned API contract and runtime validator. Shells inject platform adapters. Backend alone authorizes progress, mastery, entitlement and quota. No duplicated business logic or platform-specific curriculum. Server-only code and secrets must not enter mobile bundles.
B1/B6: Blender scene sources, generated textures and retained vectors per ADR-008; PixiJS candidate pending benchmark. Existing geographic map and curriculum semantics remain unchanged.
Workspace directories are selected in ADR-006: contracts, learning-core, scene-core, renderer, ui, api-client, db, asset-compiler and platform-ports. Platform adapter implementations stay in apps/web or apps/mobile. Package APIs and runtime dependencies remain gated. See 01, 10, 17, 38.
