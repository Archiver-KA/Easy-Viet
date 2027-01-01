# ADR-010 · Reusable gestures and timed speech

Extend ADR-009 within the local café trial. Use one offline timeline per shot.
Sample each gesture in the actor's own rig space. For transfers solve both arms
against the same staged glass trajectory, including a stationary interval when
both hands support it. Preserve height and limb lengths.

Tie mouth cues to the ordered speaker turns and reviewed lesson hash. Allow
optional local WAV inputs for review, never call a speech provider during the
build or in the lesson. A timing-only render and test recordings do not
qualify as approved pronunciation assets. Keep the production NVIDIA plan,
content review and release gates of spec 35. No changes to the lesson API,
runtime camera, app dependencies or grading.
