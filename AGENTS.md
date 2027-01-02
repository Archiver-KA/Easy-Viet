# Easy Viet repository governance
Status: documentation consistency reviewed in document 42; implementation gates remain open.

Read docs/specs/41_implementation_dependency_plan.md and the owning contract before editing. Follow approved decisions A–L and ADRs under docs/adr/. Existing conflicting legacy specifications must be reconciled before implementation; stop on ambiguity or open gate.
Read docs/workspace-layout.md for source ownership and package boundaries. Keep authored lesson JSON and its review hash together in the content pipeline.

- One authority per state, lifecycle and schema. No duplicate domain logic across platforms.
- Treat callers, provider events, renderer intents and external interactions as untrusted. Validate before effects; commit effects before external interactions where applicable. Preserve atomic backend authorization, entitlement and quota; reject stale completions.
- SceneManager alone owns camera and scene lifecycle. Renderer consumes derived projection; hit testing uses the same matrix. ADR-008 governs 3D scene sources and retained SVG assets.
- Shared packages cannot import Next.js, Vite or Capacitor runtime. Platform shells inject adapters. No secrets in client bundles.
- No unapproved roles, features, permissions, dependencies or schema changes. Exact versions and committed lockfile required before implementation.
- Require invariant tests and ADR for architecture changes. Preserve curriculum and vocabulary unless explicitly authorized.
- Use a separate branch and PR; do not merge automatically. During documentation synchronization, mark incomplete contracts and unexecuted tests accurately.

For offline Studio tasks, start with `tools/curriculum/STUDIO.md` and
`python -B tools/curriculum/scene_plan.py --brief <id>` for a single task.
Read the relevant source module instead of generated HTML with embedded images.
