# ADR-006 — Monorepo workspace layout

Status: accepted for repository structure; runtime contracts and package APIs remain gated.

## Context

The approved curriculum has one authoring source and must feed web, mobile, image and speech production without copying or diverging. Documents 36 and 41 call for a pnpm workspace with separate shells and shared platform-independent code.

## Decision

Use one pnpm workspace with `apps/web` as the sole Next.js API backend and web UI, `apps/mobile` as the React/Vite/Capacitor shell, and `packages/*` for domain, presentation, transport and build-time boundaries. Keep Next.js and Capacitor adapters inside their respective apps. Move canonical curriculum inputs to `content/sources`, authored node JSON and SHA reviews to `content/lessons`, tools to `tools`, and specifications to `docs`. Assets have one source directory and separate versioned manifests.

This decision selects directory and package names for coordination. It does not approve framework versions, generated schemas, Prisma migration, PixiJS adoption, billing integration or application behavior. Those gates remain with their owning contracts.

## Consequences

One lesson file and one API contract serve both shells. The backend alone authorizes progress and entitlement. Moving content files preserves their byte hashes; any JSON content change requires a new pedagogy review. Root checks verify coverage after the migration. Package imports and runtime dependencies will be added only after the compatibility and contract gates are resolved.
