# ADR-014 · Shared expression and wardrobe selectors

Extend ADR-011 through ADR-013 for offline comparison. Keep people.json as
the landmark source and looks.json as the human outfit catalogue. Store the
ordered expression frames and the mappings to native Buddy controls in
cast-v1/studio.json. Use stepped keys for reference poses. These poses do
not assign duration or trigger animation in a lesson.

Build one portable human library per wardrobe, with the original 19 bones
and independent finger shapes. Use the same garment fit and head landmarks
across the three versions of each character. Append the pinned Buddy V7
collections in a separate file and reuse its own drivers, skeleton and
wardrobe. Share the intent of each selection across the rigs. Meshes and
joint rotations remain specific to the character family.

Body comparisons use metric scale for the 11 humans. Portraits normalize
head radius. Buddy has a separate camera. The offline HTML includes the
rendered thumbnails. It has no runtime authority or external dependency.
No source changes to Buddy V7, application, lesson, voice or release state.
