# ADR-008 — Shared Blender source for Easy Viet and Buddy

Accepted for offline authoring, phases 1 and 2. Supersedes the scene, prop and character
source choice in ADR-002, specs 05, 08, 09, 18, 19, 36, 37 and the historical
audit in 42. Existing SVG content, maps, UI, vector sanitation and 2D exercise
semantics remain valid. The SVG rig contract in 22 applies to legacy rigs.

Maintain a versioned Blender library with metric placement, actor anchors and
camera presets. Reuse the original Buddy collections through a pinned import
adapter. Preserve their native pivots and proportions. Render registered
raster layers offline for Easy Viet. Buddy can continue to use the source 3D
data. See [studio workflow](../../tools/scene3d/README.md).

The offline camera bakes artwork. SceneManager retains all interactive camera
and hit testing authority under 17. Local inspection data confers no navigation
rights. No new app dependency, runtime manifest, renderer selection, content
publication, platform benchmark or release approval follows from this decision.
