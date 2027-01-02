# ADR-016 · Prop motion and wrist targets

Extend ADR-012 through ADR-015 for offline 3D authoring. Keep each take
independent. A track samples an object pose and two wrist poses at the
same frame. Use the existing 19-bone rig and two-link solver. Local mesh
controls provide curved fingers around the cup and clearance over keycaps.

Solo tracks use units of stature. The desk and props scale with the actor.
For a handoff, the two actors share one book in metres. Transform the
world targets into each actor's rest space before solving. Verify the
receiver's grip before the giver releases. Validate reach again on any
change of cast or prop dimensions.

The prop library retains the object trees at a named frame without a
person or armature. Blender empties record wrist targets relative to each
collection. Export those locations in metres and rotations as WXYZ
quaternions in sockets.json. The rotations transform the local hand axes
used in Easy Viet. A different rig, including Buddy V7, needs its own
rest-axis conversion, finger poses and visual verification.

Reference movies sample alternate frames of the editable takes. They are
offline review media only. No application, course, voice or release changes.
