"""Build an editable calibration set. All lengths are metres."""

import math

import bpy
from bpy_extras.object_utils import world_to_camera_view
from contract import BAND, BUDDY, HEIGHT, LAYERS, PAD_X, PAD_Y, WIDTH, require
from mathutils import Vector


def link(group, name, data, xyz):
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.location = xyz
    return obj


def rgb(color):
    return tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in bytes.fromhex(color[1:]))


def room(group, profile, catalog):
    materials = {}
    for name, color in profile["materials"].items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.diffuse_color = (*rgb(color), 1)
        surface = mat.node_tree.nodes["Principled BSDF"]
        surface.inputs["Base Color"].default_value = mat.diffuse_color
        surface.inputs["Roughness"].default_value = catalog["profile"]["roughness"]
        surface.inputs["Specular IOR Level"].default_value = catalog["profile"][
            "specular_ior"
        ]
        materials[name] = mat

    def box(name, at, size, color, bevel=0.012):
        bpy.ops.mesh.primitive_cube_add(size=1)
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(materials[color])
        for vertex in obj.data.vertices:
            vertex.co = Vector([a * b for a, b in zip(vertex.co, size)])
        obj.location = at
        group.objects.link(obj)
        bpy.context.scene.collection.objects.unlink(obj)
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width, mod.segments, mod.harden_normals = bevel, 4, True
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
        return obj

    box("Studio", (0, 0, -0.27), (80, 80, 0.1), "backdrop")
    box("Plinth", (-0.05, 0.05, -0.13), (4, 2.8, 0.18), "edge", 0.045)
    for i in range(15):
        box(
            "Board",
            (0, -1.26 + i * 0.18, -0.02),
            (3.9, 0.18, 0.04),
            ("maple", "trim", "oak", "maple")[i % 4],
            0.003,
        )
    box("Left", (-2, 0.05, 1.12), (0.10, 2.8, 2.32), "porcelain")
    box("Right", (0, 1.40, 1.12), (3.9, 0.10, 2.32), "sage")
    box("Skirting", (-1.933, 0, 0.06), (0.034, 2.7, 0.12), "trim")
    box("Skirting", (0, 1.333, 0.06), (3.9, 0.034, 0.12), "trim")
    for i in range(11):
        box("Fluting", (-1.927, -1.29 + i * 0.082, 1.17), (0.046, 0.043, 2.09), "oak")
    box("End cap", (-2, 0.05, 2.288), (0.105, 2.8, 0.03), "trim")
    box("End cap", (0, 1.40, 2.288), (3.9, 0.105, 0.03), "trim")


def studio(scene, profile, catalog, scale, samples):
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.seed = 7
    scene.render.dither_intensity = 0
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = [d * scale for d in BAND]
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = catalog["view"]["transform"]
    scene.view_settings.look = catalog["view"]["look"]
    scene.view_settings.exposure = catalog["view"]["exposure"]
    scene.world = bpy.data.worlds.new("Daylight")
    scene.world.color = (0.18, 0.21, 0.24)
    target = Vector(profile["camera"]["targetM"])
    camera = catalog["camera"]
    direction = (Vector(camera["xyz"]) - Vector(camera["target"])).normalized()
    data = bpy.data.cameras.new("Orthographic")
    data.type = "ORTHO"
    data.ortho_scale = profile["camera"]["widthM"] * BAND[0] / WIDTH
    scene.camera = link(
        scene.collection, "Studio camera", data, target + 12 * direction
    )
    scene.camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    for light in profile["lights"]:
        data = bpy.data.lights.new(light["id"], "AREA")
        data.energy, data.size, data.shape = light["watts"], light["size"], "DISK"
        data.color = rgb(light["color"])
        obj = link(scene.collection, light["id"], data, light["xyz"])
        obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def actor(group, spec, obj):
    for name in spec["groups"]:
        group.children.link(bpy.data.collections[name])
    rig = bpy.data.objects[spec["rig"]]
    require(rig.animation_data.action.name == spec["action"], "unexpected action")
    require(all(bone in rig.pose.bones for bone in spec["anchors"]), "missing bone")
    closet = bpy.data.objects["BUDDY  |  Closet"]
    require(
        all(closet[k] == v for k, v in spec["wardrobe"].items()), "wardrobe changed"
    )
    # Transform the entire native rig once, retaining bone parents and wardrobe drivers.
    root = link(group, obj["id"], None, obj["at"])
    root.rotation_euler.z = math.radians(obj.get("yaw", 0))
    root.scale = (spec["scale"],) * 3
    scene = bpy.context.scene
    scene.frame_set(spec["frame"])
    # The action keys world translation. Cancel its origin at the calibration frame.
    root.location -= root.rotation_euler.to_matrix() @ (
        (rig.matrix_world.translation - Vector((0, 0, 0.0075))) * spec["scale"]
    )
    rig.parent = root
    look = link(group, "Look up", None, (0, 0, 0))
    look.rotation_euler.x = math.radians(-spec["lookUpDeg"])
    tilt = rig.pose.bones["Head"].constraints.new("COPY_ROTATION")
    tilt.target = look
    tilt.owner_space = "LOCAL"
    tilt.target_space = "WORLD"
    tilt.mix_mode = "AFTER"
    scene.frame_set(spec["frame"])
    return {
        name: rig.matrix_world @ rig.pose.bones[name].head for name in spec["anchors"]
    }


def projection(scene, point):
    u, v, distance = world_to_camera_view(scene, scene.camera, point)
    x, y = u * BAND[0] - PAD_X, (1 - v) * BAND[1] - PAD_Y
    require(
        distance > 0 and 0 <= x <= WIDTH and 0 <= y <= HEIGHT, "anchor outside viewport"
    )
    return [round(x, 3), round(y, 3)]


def build(profile, catalog, props, shot, scale, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.use_scripts_auto_execute = False
    scene = bpy.context.scene
    studio(scene, profile, catalog, scale, samples)
    layers = {}
    for key in LAYERS:
        layers[key] = bpy.data.collections.new(key)
        scene.collection.children.link(layers[key])
    room(layers["static"], profile, catalog)
    spec = profile["buddy"]
    with bpy.data.libraries.load(str(BUDDY / "Buddy7.blend")) as (src, dst):
        names = {"V6." + k for k in catalog["assets"]} | set(spec["groups"])
        require(names <= set(src.collections), "missing Buddy collection")
        dst.collections = sorted(
            {"V6." + o["asset"] for o in shot["instances"] if o["asset"] != "buddy"}
            | set(spec["groups"])
        )
    records = []
    for obj in shot["instances"]:
        key, uid = obj["asset"], obj["id"]
        layer = obj.get("layer", "static")
        record = dict(obj, layer=layer)
        if key == "buddy":
            anchors = actor(layers[layer], spec, obj)
        else:
            rule, native = props[key], catalog["assets"][key]
            at = Vector(obj["at"])
            if native["placement"] in ("floor", "surface", "rug"):
                at.z -= native["bounds"][0][2] * rule["scale"]
            inst = link(layers[layer], uid, None, at)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = bpy.data.collections["V6." + key]
            inst.scale = (rule["scale"],) * 3
            inst.rotation_euler.z = math.radians(obj.get("yaw", 0))
            bpy.context.view_layer.update()
            record["collection"] = inst.instance_collection.name
            record["actions"] = rule.get("actions", {})
            record["scale"] = rule["scale"]
            record["sizeM"] = [round(s * rule["scale"], 5) for s in native["size"]]
            anchors = {
                k: inst.matrix_world @ Vector(v)
                for k, v in rule.get("anchors", {}).items()
            }
        record["anchors"] = {
            k: {"worldM": list(v), "xy": projection(scene, v)}
            for k, v in anchors.items()
        }
        records.append(record)
    return scene, layers, records


def contact(layer, at, radius):
    """A feathered contact card travels with its object in the isolated pass."""
    bpy.ops.mesh.primitive_plane_add(size=2, location=at)
    plane = bpy.context.object
    plane.name = "Contact"
    plane.scale.xy = (radius, radius)
    plane.visible_shadow = plane.visible_diffuse = plane.visible_glossy = False
    layer.objects.link(plane)
    bpy.context.scene.collection.objects.unlink(plane)
    mat = bpy.data.materials.new("Contact")
    plane.data.materials.append(mat)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    uv = nodes.new("ShaderNodeTexCoord")
    dist = nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.5, 0.5, 0)
    links.new(uv.outputs["UV"], dist.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].color = (0.56, 0.56, 0.56, 1)
    ramp.color_ramp.elements[1].position = 0.5
    links.new(dist.outputs["Value"], ramp.inputs[0])
    mix = nodes.new("ShaderNodeMixShader")
    links.new(ramp.outputs[0], mix.inputs[0])
    dark = nodes.new("ShaderNodeEmission")
    dark.inputs[0].default_value = (0.03, 0.012, 0.008, 1)
    links.new(dark.outputs[0], mix.inputs[1])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs[0])
