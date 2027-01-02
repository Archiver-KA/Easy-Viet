# ADR-017 · Classroom render and offline layer comparison

Extend ADR-008 and ADR-016 for a single orthographic classroom shot.
Keep the Blender scene in metres and the existing cast and book rig.
Bake wrist and prop poses on the same timeline. Keep the seated actors,
desks, chairs and books together to preserve occlusion and contact.

Render an opaque room, transparent actor group and transparent foreground
from the same camera. Keep the full three-band master. Use the difference
between occluded and clean floor renders to move local contact shadows
with their owners. This approximation is valid for small translations.
Recheck the shadow regions after a layout or camera change.

Crop the assembled view consistently. Store cropped WebP extents in each
variant's pixel coordinates. Sample alternate frames into one optional
sheet for the middle group. Compare the decoded composite with a direct
render and measure browser callback intervals separately from pose rate.
Treat these measurements as local observations only.

All outputs are offline review assets. The viewer is separate from the
app and defines no runtime contract. SceneManager retains control of
projection, hit testing and scene lifecycle. No changes to Buddy, authored
lessons, voice, dependencies or publication gates.
