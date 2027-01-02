# ADR-012 · Full-body motion for offline studies

Extend ADR-011 with an opt-in `full-body-v1` hierarchy. The café and existing
cast keep the default 13-bone layout and its actions. The new collection adds
a shin, a four-finger grip and a thumb on each side. Keep all rest landmarks
in `people.Body` and the original measurement/profile files. An action with
different rest axes or parents requires a fresh bake.

Use a shared two-link solver in the parent frame. Walking uses forward knee
poles and ground-relative ankle targets. The seated take solves wrists from
the same cup trajectory as the prop, with separate elbow poles. Fit the chair
to evaluated garment geometry. Keep each take independent at the timeline cut.
The library records the largest target residuals after reopening the file.
They measure rig alignment and planted stance at sampled frames, not skin
collision, physical cloth simulation or visual approval.

Offline only. Do not migrate Buddy V7, alter lesson timing, add app state or
publish an application asset bundle as part of this study.
