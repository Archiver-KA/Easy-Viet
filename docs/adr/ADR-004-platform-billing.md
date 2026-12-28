# ADR-004 — Platform billing and effective entitlement
Status: accepted decisions; documentation consistency reviewed; implementation gates open.
Decision IDs: D1–D5, I1–I6, L1–L3, K4.
Context: native and web purchases must converge on one backend entitlement without quota duplication.
Decision: Creem web; Apple/Google billing subject to applicable policy; RevenueCat candidate only. Provider-neutral purchase identity retaining Creem links; verified provider events unique by (provider,eventId), atomic and stale-safe. Retain valid effective subscription; otherwise highest-benefit active plan with stable ID tie-break. No stacked quota or provider-switch reset. Reject automatic grant on conflicting account binding; reconcile without deleting learning progress.
Consequences: backend alone grants entitlement; physical migration, benefit ordering, stable ID ordering and cycle boundary details remain gates. Native OAuth uses platform adapter; native bridge only where needed; separate iOS/Android release gates.
Authorities: 02, 10, 38, 39. Payment requirements are recorded in 02/10.

2026-12-29 local amendment. The ordering, period and binding decisions in
spec 10 now apply to the local simulator. Only a backend-generated product
reference and verified local event may establish a purchase. The current
subscription pointer and usage live in one per-user entitlement row.
Hosted and native purchases remain separate gates.
