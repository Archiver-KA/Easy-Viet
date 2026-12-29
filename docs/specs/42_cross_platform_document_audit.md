# 42. Cross-platform documentation audit

Status: documentation consistency reviewed for PR #5; implementation gates remain open. This record does not approve an application build, database migration, billing integration, renderer adoption or store release.

This is the historical PR #5 audit. Consult [41](41_implementation_dependency_plan.md) for later scoped approvals and [product readiness](../product-readiness.md) for outstanding work.

## Review scope and result

The audit compared PR #5 with the curriculum already merged in PR #6 and with the existing contracts in 01–25. The architecture documents were renumbered to 36–41, so the curriculum's 28–35 files retain their names. The merged branch keeps NVIDIA TTS and all 50 authored nodes untouched. The new material assigns one authority per domain and labels the existing Creem schema and diagrams as the web legacy contract.

| Contract | Current source | Cross-platform target | Documentation result |
|---|---|---|---|
| Curriculum and persisted hotspot | 03/03b, vocabulary and node authoring files | 36/37 preserve the graph and make focus a separate runtime intent | No curriculum/schema mutation; `VectorHotspot` still targets a MapNode only. |
| Auth and platform boundaries | 01, 25 | 36/38 use backend authorization and shell adapters | Web cookie and native secure storage are separate; native session exchange is an implementation gate. |
| Billing and quota | 02 legacy Prisma; 10 invariants; 11 legacy Creem diagrams | 38 and ADR-004 describe provider-neutral verification and one effective entitlement | Corrected verification wording, stale-event ordering and atomic conditional quota reset. Physical migration, plan ranking and cycle boundary still block implementation. |
| Scene and interaction | 17 scene contract, 18 renderer, 20 lifecycle | 37 and ADR-003 describe portrait focus and group parallax | Render and hit test use the same full matrix; focus is not a persisted hotspot; SceneManager owns camera and clamps restored state. Metadata shape and numeric fixtures still block implementation. |
| Assets, performance and release | 08/19/23–25 | 39/40 and ADR-002/005 | SVG remains canonical; private cache keys follow 25. PixiJS remains a benchmarked candidate, and tests are specified but not executed. |

## Corrections made during audit

- Converted the cross-platform notes appended to the Prisma and TypeScript examples into comments so copying those examples does not introduce stray prose.
- Removed the inverted webhook verification sentence and the incorrect use of local `processedAt` as provider-event order.
- Put provider-period comparison, event recording, entitlement update and conditional quota reset inside one transaction in the Creem flow and diagram.
- Aligned the renderer's hit testing with the full viewport/camera/parallax/world inverse and its texture cache identity with document 25.
- Added a separate runtime focus intent and clarified navigation priority without changing persisted `VectorHotspot` data.
- Clarified that Back restores scene-space camera state subject to current valid bounds after resize.

## Gates left for implementation

These are recorded decisions awaiting data or evidence, not documentation-merge blockers: provider-neutral Prisma migration and synchronized runtime types; verified purchase/account mapping and provider event ordering; deterministic plan benefit and ID ranking; exact entitlement cycle semantics; native OAuth session exchange; scene focus/depth/bounds schema and numeric clamps; dependency compatibility and lockfile; PixiJS comparison on common fixtures; mobile store policy, privacy and signing; execution of cross-platform acceptance tests. Do not implement the affected subsystem until its gate is resolved in the owning document and its acceptance tests are added.

The A–L identifiers are represented by ranges in the architecture draft, but the original approval record is outside this repository. A decision-by-decision provenance index is needed before using those identifiers as an implementation acceptance record.

## Verification for this documentation merge

`git diff --check` and a clean Git merge against `main` are required. `30_curriculum_coverage.mjs` must still report 50/50 authored nodes, 50 current pedagogy SHA reviews, zero validator failures, zero source mismatches and zero answer-position imbalance. No architecture test, benchmark or store approval is claimed by this audit.
