# ADR-015 · Timed gestures in offline conversation studies

Extend the Blender studies in ADR-013 and ADR-014. Keep the 24 fps timing
of turns, syllables, expressions and the pointing cue in one authoring file,
`assets/source/cast-v1/conversation.json`. Bake head, eye, mouth, finger and
arm channels in the existing rig. Derive markers, subtitles and the offline
review timeline from that file. One-based frame n starts at (n − 1) / 24 s.

Reuse the 72-frame contact motion for the tray and both arm pairs with a
single frame offset. Keep the tray still before and after the exchange.
The pointing hand must return before the exchange starts. Use the same head
performance for a separate comparison across the eleven human models.
Wrist targets depend on staging, reach and stature. Only the bakery pair
uses those targets. Buddy retains its own rig and controls.

The three lines are visual timing fixtures. They do not define lesson
content, voice assets, phonetic alignment or runtime behaviour. Leave
the existing content, speech and release gates unchanged.
