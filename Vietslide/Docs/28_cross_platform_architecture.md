# 28. Cross-platform architecture
Status: approved decisions; draft pending audit and synchronization with existing specifications.

A1–A5: Next.js App Router web and one Next.js API backend; React/Vite/Capacitor mobile shells for iOS and Android; pnpm workspace; shared core, renderer and UI; online-first asset cache. Platform shells remain separate.
J1/J6: shared packages must not import Next.js, Vite or Capacitor runtime. One versioned API contract and runtime validator. Shells inject platform adapters. Backend alone authorizes progress, mastery, entitlement and quota. No duplicated business logic or platform-specific curriculum. Server-only code and secrets must not enter mobile bundles.
B1/B6: SVG canonical, generated textures; PixiJS candidate pending benchmark. Existing geographic map and curriculum semantics remain unchanged.
Proposed package boundaries (names not frozen): contracts, learning-core, scene-core, renderer, shared-ui, asset-compiler, api-client, platform-adapters. See 01, 10, 17, 30.
