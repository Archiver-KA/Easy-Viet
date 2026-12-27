# ADR-003 — Adaptive viewport and projection
Status: accepted decisions; synchronization pending audit.
Decision IDs: B2–B5, C1–C9, G1–G8, H1–H6, L4–L6.
Context: authored landscape scenes must remain usable in portrait without changing learning state or hotspot semantics.
Decision: logical viewport 800 × 450; landscape contain; portrait authored focus camera with overview fallback; both orientations supported. SceneManager sole camera owner. Affine layer projection with normalized inherited depth independent of zIndex; default no parallax; render and hit test share matrix. Separate focus and navigation intents; navigation wins overlap; pinch > drag > tap; cancelled gesture never clicks. Restore scene-space camera snapshot with clamp and recompute projection. Reduced motion and accessible alternatives required.
Consequences: author supplies focus and bounds; overscan cannot enlarge hotspots. Exact metadata and numeric fixtures remain implementation gates.
Authorities: 17, 20, 29; temporary projection text in 29 must be transferred to 17 during synchronization.
