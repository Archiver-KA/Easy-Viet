# ADR-023 · Offline character and set review

The curriculum export compiles the shared app theme, offline controls and
small view modules into a standalone HTML file. The seated contact sheet
uses the same theme and controls. Drafts remain outside the application.
This introduces no runtime routes, renderer ownership or new dependencies.

`backlot.json` owns proposed physical stages, their ordered scenes, candidate
room parts and references to existing lighting examples. Bind every logical
scene to one stage. Derive the per-lesson changes from ADR-022 prop IDs,
resetting at each stage. ADR-018 owns geometry and measured inventory.
A suggested kit and a classroom prop can refer to the same object.
They confer neither placement nor approval.

The focused brief joins one task by ID. An optional starter projects the
chosen session onto one ADR-019 room preset per performer for scale checks.
Keep the room transform and linked geometry fixed. Use the existing batch
validator before rendering. Group movement, physical dressing and release
remain separate reviews. See `tools/curriculum/STUDIO.md`.
