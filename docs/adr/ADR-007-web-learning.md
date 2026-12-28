# ADR-007 · Web learning boundary

2026-12-29. Scope approved for B0–B2 web/server with local PostgreSQL only.

The Next.js server authenticates with Better Auth and Google. One login
Session is independent of a curriculum session. Only the server reads
private slide payloads. A versioned runtime contract maps planId and the
node-local source slide key to a flattened order. The web API is online only.
Projection for tests does not publish the authoring drafts. Spec 03 still
owns full media and localization. No device exchange, payments or quota
mutation in this scope. All PRO requests fail closed.

Use a node attempt under the unique progress row and an immutable receipt
keyed by attempt and revision. Resolve identity from the session only.
Lock the node before progress and the attempt, revalidate ownership, parent
mastery and content version on writes. Duplicate delivery must not score
twice. Re-evaluate eligibility before replay. Commit before replying.
Do not retry failed mutations automatically. Browser presentation and
native release remain separate from server acceptance.
