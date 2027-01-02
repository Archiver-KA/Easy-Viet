# ADR-011 · Shared human proportions and wardrobe

Extend ADR-008 and ADR-010 for offline human models. Keep studio-v1/people.json
as the measurement authority. Join presentation presets by stable ID. Models
share the café skeleton's bone names, hierarchy and axes of the scene.
Fit rest joints to each body and bake rotations in its bone space. Reuse
the greeting timing and Blink controls across the cast. A different bind
pose or contact requires retargeting before playing a café action.

Keep outfit generation independent of body identity. Collection instances
use metric units and a floor origin. Render front, three-quarter and motion
checks from the same collection. The stylized conversion, outfit and hairstyle
overrides are art direction. Ages and stature are design references.
Keep Buddy V7, existing café shots, application state and lessons unchanged.

Phase 6 keeps the same 13 bones. The waistband and crotch are separate
authoring landmarks. A single trouser mesh uses normalized weights on Root
and both legs. Each shoe follows its foot as a unit. Bakery staging solves
arm targets on separate instances and saves a static scene for visual QA.
