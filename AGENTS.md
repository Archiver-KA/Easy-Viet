# VietSlide repository governance
Status: documentation synchronization pending audit; no application implementation authorized by this batch.

Read Vietslide/Docs/33_implementation_dependency_plan.md and the owning contract before editing. Follow approved decisions A–L and ADRs under Vietslide/Docs/adr/. Existing conflicting legacy specifications must be reconciled before implementation; stop on ambiguity or open gate.

- One authority per state, lifecycle and schema. No duplicate domain logic across platforms.
- Treat callers, provider events, renderer intents and external interactions as untrusted. Validate before effects; commit effects before external interactions where applicable. Preserve atomic backend authorization, entitlement and quota; reject stale completions.
- SceneManager alone owns camera and scene lifecycle. Renderer consumes derived projection; hit testing uses the same matrix. SVG remains canonical.
- Shared packages cannot import Next.js, Vite or Capacitor runtime. Platform shells inject adapters. No secrets in client bundles.
- No unapproved roles, features, permissions, dependencies or schema changes. Exact versions and committed lockfile required before implementation.
- Require invariant tests and ADR for architecture changes. Preserve curriculum and vocabulary unless explicitly authorized.
- Use a separate branch and PR; do not merge automatically. During documentation synchronization, mark incomplete contracts and unexecuted tests accurately.
