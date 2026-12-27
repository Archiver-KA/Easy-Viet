# 17. Scene Graph and Runtime Contract

**Status:** Proposed technical contract  
**Related:** 03 Node Graph and Slide Schema, 03b Shared Types, 10 Invariants and State Transitions, 16 Exploration Engine Architecture

## 1. Purpose

Define the boundary between authored scene data, curriculum destinations, runtime display objects, and interaction events. This contract prevents scene rendering details from becoming a second source of curriculum truth.

## 2. Identity rules

All persisted entities use stable opaque IDs. IDs are not array indexes, display labels, localized strings, or generated from current ordering.

| Entity | Identity | Responsibility |
|---|---|---|
| MapNode | `mapNodeId` | Destination and learning relationships |
| SceneDefinition | `sceneId` | Reusable visual environment |
| SceneNode | `sceneNodeId` | Visual element in a scene |
| VectorHotspot | `hotspotId` | Input region and target intent |
| SlideDefinition | `slideId` | Instructional content |
| Asset | `assetId` | Versioned visual/audio resource |

A scene node may reference an asset. A persisted VectorHotspot targets a MapNode only through targetNodeId, as defined in document 03. Do not infer slide or informational targets from this schema.

## 3. Suggested TypeScript contract

The following is a conceptual contract. Reconcile names with `03b_shared_types.ts` before implementation; do not introduce duplicate canonical types if equivalent types already exist.

```ts
type Id = string;

type SceneReference = {
  sceneId: Id;
  version: number;
};

type MapNodeReference = {
  mapNodeId: Id;
};

type SceneTransform = {
  x: number;
  y: number;
  scaleX: number;
  scaleY: number;
  rotation: number;        // radians
  pivotX: number;
  pivotY: number;
};

type SceneNodeBase = {
  sceneNodeId: Id;
  parentId: Id | null;
  transform: SceneTransform;
  visible: boolean;
  zIndex: number;
};

type SceneAssetNode = SceneNodeBase & {
  kind: "asset";
  assetId: Id;
};

type SceneGroupNode = SceneNodeBase & {
  kind: "group";
  children: Id[];
};

type SceneNode = SceneAssetNode | SceneGroupNode;

// VectorHotspot is the persisted type from document 03.
// SceneDefinition stores runtime geometry bindings, not a second persisted hotspot schema.
type RuntimeHotspotBinding = {
  hotspotId: Id;
  geometryId: Id;
};

type SceneDefinition = {
  sceneId: Id;
  version: number;
  viewport: { width: number; height: number };
  rootNodeIds: Id[];
  nodes: Record<Id, SceneNode>;
  hotspotGeometry: Record<Id, RuntimeHotspotBinding>;
  assetIds: Id[];
};
```

The snippet is illustrative and does not supersede the repository's existing shared types. Numeric transforms use scene-space units. The runtime must define and document the coordinate origin and transform order consistently.

## 4. Graph invariants

1. Every node ID is unique within a SceneDefinition.
2. Every non-null parent ID resolves to a group node in the same scene.
3. Every child reference resolves to exactly one node.
4. The parent/child graph is acyclic.
5. Every root node has `parentId = null`.
6. Every asset reference resolves in the scene's asset manifest.
7. Every persisted VectorHotspot resolves exactly one runtime geometry binding by hotspotId.
8. Every geometry binding resolves to valid geometry within the scene viewport.
9. Every VectorHotspot.targetNodeId resolves to an existing MapNode; otherwise the hotspot is rejected.
10. A scene cannot directly mutate another scene's graph.
11. Runtime-only display objects are never serialized as authored scene data.

## 5. Coordinate and hit-test contract

Scene geometry is authored in a fixed logical viewport. Renderer resolution and device pixel ratio affect rasterization, not authored coordinates. The runtime transforms pointer coordinates from screen space into scene space before hit testing.

Hit testing must use the hotspot geometry, not the visible illustration bounds unless those bounds are explicitly designated as the hit area. Decorative nodes are non-interactive by default. For overlapping navigation hotspots, use stable lexical hotspotId order. A focus control is a separate runtime control, not a persisted VectorHotspot; navigation takes precedence where its region overlaps a focus control. Do not rely on incidental display-list insertion order or introduce an unpersisted priority field.

## 6. Event contract

Runtime emits typed intents; it does not execute curriculum mutations. OPEN_MAP_NODE is emitted from a persisted VectorHotspot. OPEN_SLIDE and SHOW_INFO may be emitted by separate application or slide-renderer controls; they are not alternate target forms for MapNode.hotspotsJson.

```ts
type SceneIntent =
  | { type: "OPEN_MAP_NODE"; mapNodeId: Id; sourceHotspotId: Id }
  | { type: "OPEN_SLIDE"; slideId: Id; sourceControlId: Id }
  | { type: "SHOW_INFO"; contentKey: string; sourceControlId: Id }
  | { type: "REQUEST_FOCUS"; focusId: Id; sourceControlId: Id }
  | { type: "SELECT_HOTSPOT"; hotspotId: Id }
  | { type: "REQUEST_BACK" };
```

The application validates the referenced target and current permission/state before dispatch. REQUEST_FOCUS resolves authored focus metadata but cannot navigate or mutate learning state. Unknown event types, missing IDs, stale scene versions, and invalid targets are rejected without changing state.

## 7. Versioning

SceneDefinition has an integer version. Runtime compatibility is explicit: a manifest declares the minimum runtime contract version it requires. Unknown required features fail closed with a readable fallback; they must not be silently ignored if doing so changes interaction meaning.

## 8. Validation

A build-time validator must check graph integrity, asset references, hotspot targets, geometry bounds, localization keys, duplicate IDs, and schema version. Invalid scenes fail the content build. Runtime validation repeats safety-critical reference checks for remotely loaded or user-controlled data.

## 9. Acceptance criteria

- Graph validation rejects cycles, dangling references, duplicate IDs, and invalid roots.
- Hit testing is independent of decorative SVG path bounds.
- Runtime emits intents and does not write learning state.
- Scene serialization contains domain data only, never renderer instances.
- A scene manifest can be versioned and validated independently of the application bundle.


## 10. Canonical schema and runtime binding (normative)

### 10.1 Persisted hotspot contract

The persisted hotspot type is the existing VectorHotspot from document 03 and MapNode.hotspotsJson from document 02:

~~~ts
interface VectorHotspot {
  hotspotId: string;
  targetNodeId: string;
  label: LocalizedText;
}
~~~

Do not add runtime geometry, renderer state, or a second target representation to the persisted VectorHotspot record. The SVG convention remains <g id="hotspot_<name>" data-target-node="<node_id>">; its id maps to hotspotId, and data-target-node maps to targetNodeId. label remains localized data from the canonical schema.

The compiler emits runtime-only geometry metadata keyed by hotspotId. The runtime binding is:

~~~ts
type RuntimeHotspotBinding = {
  hotspotId: string;
  geometryId: string;       // compiler output, not persisted in MapNode.hotspotsJson
};
~~~

A hotspot is actionable only when the persisted hotspot, SVG/manifest geometry, and target MapNode all resolve. Missing or mismatched records fail closed. Overlapping navigation hit regions are resolved by stable lexical hotspotId order; a navigation region takes precedence over a separate focus control. Never infer the target from the SVG element's visual position.

### 10.2 Scene graph discriminated union

The discriminated union defined in section 3 is normative. Every serialized node must have kind = "asset" or kind = "group"; a bare SceneNodeBase is invalid. SceneDefinition.nodes is Record<Id, SceneNode>; each record key must equal sceneNodeId. A group may contain only existing child IDs, and each child has at most one parent.

### 10.3 MapNode-to-scene resolver

The existing database field MapNode.sceneAssetId is retained. Its value is the stable lookup key for a published SceneDefinition/scene manifest; despite the historical field name, it is not a raw SVG file path. The resolver maps MapNode.id + MapNode.sceneAssetId to published SceneDefinition.sceneId + version + manifestHash.

No new MapNode.sceneId field, duplicate scene pointer, or client-side inferred mapping is introduced. MapNode.hotspotsJson remains the canonical persisted hotspot array. Scene reuse is allowed only when the resolved manifest and hotspot geometry bindings are valid for that MapNode.

### 10.4 Camera and coordinate contract

~~~ts
type ViewportState = {
  widthCssPx: number;
  heightCssPx: number;
  devicePixelRatio: number;
};

type CameraState = {
  x: number;                // scene-space logical units
  y: number;                // scene-space logical units
  zoom: number;             // finite and > 0
  rotationRad: number;      // radians; defaults to 0
};

type RendererOptions = {
  viewport: ViewportState;
  clearColor?: number;
  clearAlpha?: number;      // finite, 0..1
  antialias?: boolean;
};
~~~

The authored logical viewport is SceneDefinition.viewport (normally 800×450 for scene artwork per document 05). Scene origin is top-left; +X points right and +Y points down; units are logical scene units. Viewport dimensions are CSS pixels; DPR affects backing-store resolution only. Apply transforms in this order: local pivot/scale/rotation/translation, parent transforms from child to root, inherited group parallax, camera transform, then viewport-to-CSS-pixel mapping. Hit testing applies the exact inverse of that same full matrix from CSS pointer coordinates to local hotspot geometry. Camera rotation defaults to zero. Non-finite values, zero/negative zoom, and invalid viewport dimensions are rejected.

The geographic Layer 0 map continues to use d3-geo/TopoJSON and its geographic coordinate convention; these scene-space rules do not redefine map coordinates.


## Cross-platform documentation draft — audited for merge; implementation gates open

### Approved projection extension (G1–G8, L4)
Column-vector convention: M_i = V C_m P_g W_i; P_g = T((1-d_g) k (C-C0)). C is camera position, C0 reference position, d_g group depth in [0,1] (0 far, 1 near), k strength in [0,1], default zero if metadata absent. Group depth inherited by children, not accumulated; independent of zIndex. Render and hit test share exact matrix; inverse maps CSS point to local geometry; DPR raster only. This extends the legacy world-to-camera chain with P_g; identity P_g preserves legacy geometry. SceneManager remains sole camera authority. Authored focus IDs/bounds and camera bounds belong in scene manifest; overscan artwork may exceed logical viewport but hotspot bounds do not expand. Exact metadata schema, reference position and clamp fixtures require audit before implementation. Non-invertible matrices must not produce hit intents. Viewport and interaction policy: 37.
