# ADR-004 — Platform billing and effective entitlement
Status: accepted decisions; synchronization pending audit.
Decision IDs: D1–D5, I1–I6, L1–L3, K4.
Context: native and web purchases must converge on one backend entitlement without quota duplication.
Decision: Creem web; Apple/Google billing subject to applicable policy; RevenueCat candidate only. Provider-neutral purchase identity retaining Creem links; verified provider events unique by (provider,eventId), atomic and stale-safe. Retain valid effective subscription; otherwise highest-benefit active plan with stable ID tie-break. No stacked quota or provider-switch reset. Reject automatic grant on conflicting account binding; reconcile without deleting learning progress.
Consequences: backend alone grants entitlement; physical migration, benefit ordering, stable ID ordering and cycle boundary details remain gates. Native OAuth uses platform adapter; native bridge only where needed; separate iOS/Android release gates.
Authorities: 02, 10, 30, 31. Temporary payment text in 30 must be transferred to 02/10 during synchronization.
