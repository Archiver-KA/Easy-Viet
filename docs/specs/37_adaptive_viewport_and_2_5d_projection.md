# 37. Adaptive viewport policy
Status: approved decisions; documentation consistency reviewed; implementation gates open. Document 17 is authority for projection schema and math; physical schema audit pending.

B2–B7: logical viewport 800 × 450; layered 2.5D, parallax and affine transforms for visual scenes; instructional manipulation slides remain 2D. SceneManager alone owns camera. Depth independent of zIndex. Offline 3D scene renders and retained vectors follow ADR-008.
C1–C9: landscape/desktop full-scene contain without cropping required content; portrait focus camera, pan/zoom and overview fallback. Portrait means available render width < height (G6). Both orientations supported without forced rotation. Author supplies focus ID and bounds; background overscan permitted without extending hotspot bounds. Tap focus, drag pan, pinch zoom; screen-space overlays may anchor to projected world objects. Resize preserves learning state and valid focus. Accessible alternative controls mandatory.

## Projection authority
Document 17 owns affine projection, depth inheritance, metadata and inverse hit testing. No duplicate formula is maintained here.
G5/G7/G8: authored focus and camera bounds; clamp; numeric limits from fixtures. H1/H2/L5: separate focus and navigation intents, preserve VectorHotspot, navigation wins overlap, focus via separate region/control; pinch > drag > tap; cancelled gestures never click. L6: invalid or unfit focus falls back to valid overview without learning mutation.
H3/H4: restore scene-space camera snapshot on Back, clamp if necessary and recompute projection; resize updates derived viewport, retains transition owner and checks stale state. H6: reduced motion disables dynamic parallax and camera animation; instantaneous focus remains.
