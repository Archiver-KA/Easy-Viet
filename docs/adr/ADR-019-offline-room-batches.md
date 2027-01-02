# ADR-019 · Offline room batches

Extend ADR-018 for offline authoring. Resolve each named set against the
existing room layouts and inventory, then apply removals, additions,
placement rules, cast and palette. Expand only the requested lighting
variants. Validate every set before starting Blender output. Keep a
resolved description and the WebP byte counts alongside each shot.

Keep linked geometry and override materials on local copies of objects.
Build additional roof, pavilion and landscape geometry in the scene.
Use one orthographic view for the batch. Change lighting and static sky
geometry while keeping character and foreground registration fixed.
Retain three passes and the original library beside the editable shots.

The local viewer compares rendered WebPs. It exports an authoring JSON
file that must pass the same validation before rendering again. It has
no app state or camera authority. This decision leaves runtime, curriculum,
voice, Buddy source and publication gates unchanged.
