# ADR-002 — Shared renderer and canonical assets
Status: accepted decisions; renderer adoption pending benchmark.
Decision IDs: B1, B6, B7, E4, K3.
Context: visual exploration must render consistently on desktop web and mobile without replacing existing instructional slide semantics.
Decision: ADR-008 replaces the original SVG-only authoring choice for new scenes, props and characters. Retain generated textures. PixiJS candidate only. Compare SVG/DOM and PixiJS using identical fixtures on web/iOS/Android. Visual scenes use layered 2.5D; instructional manipulation slides remain 2D. Existing geographic map remains unchanged.
Consequences: renderer is replaceable behind existing adapter contract; no independent camera or learning authority. Existing provisional budgets retained; no benchmark claimed.
Authorities: 17–19, 23, 24, 40.
