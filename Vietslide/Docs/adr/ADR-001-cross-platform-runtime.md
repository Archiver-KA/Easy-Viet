# ADR-001 — Cross-platform runtime
Status: accepted decisions; documentation consistency reviewed; implementation gates open.
Decision IDs: A1–A5, J1–J6.
Context: web and native mobile must share learning and scene behavior without coupling shared code to platform runtimes.
Decision: Next.js web and one Next.js API backend; React/Vite/Capacitor mobile shells; pnpm workspace; shared core, renderer and UI; online-first asset-only cache. Platform adapters isolate native and web authentication, storage and lifecycle. Versioned API and runtime validation shared. No offline learning mutation or unlock.
Consequences: one backend domain authority; separate platform builds; no Next.js/Vite/Capacitor imports in shared packages. Exact dependencies and native session details remain gates.
Authorities: 36, 38, 25, 10.
