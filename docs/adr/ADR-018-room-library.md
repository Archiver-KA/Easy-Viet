# ADR-018 · Linked room collections for offline authoring

Extend ADR-008 and ADR-017 with one Blender asset library for modular
interiors. Use the pinned Buddy source and Studio model builders. Measure
the evaluated meshes in metres and keep the original Buddy file unchanged.
Each scene links collections relative to its own file. Keep actor rigs
local to each scene. The two example rooms share the same camera preset.

Author placements in parent order. Resolve surface offsets from the
measured local top and inherit the parent's layer and transform. Reject
unsupported placements, duplicate IDs and offsets outside the usable
surface. Check overlapping objects and occlusion visually. Rebuild the
library, inventory and scene exports together after geometry changes.

The HTML catalogue uses projected positions for offline comparison only.
It supplies no interactive camera, hit targets or app state. Retain three
registered raster passes for review. The Buddy runtime, SceneManager,
content pipeline, release and voice gates remain unchanged.
