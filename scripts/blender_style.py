"""Reusable Blender style helpers. Import from a Blender scene-building script.

Default route: CPU Cycles Toon BSDF + Freestyle. Tested with Blender 4.3.2.
EEVEE requires a working graphics backend and its separate material factory.
Run `blender -b --python-exit-code 1 --python blender_style.py -- --probe` to probe.
The probe tests engine registration, not the ability to render on this machine.
"""

from __future__ import annotations

import json
import math
import sys

import bpy


def _number(value, name, minimum=0.0, maximum=None):
    value = float(value)
    if not math.isfinite(value) or value < minimum or (
        maximum is not None and value > maximum
    ):
        raise ValueError(f"{name} must be finite and in [{minimum}, {maximum}]")
    return value


def _rgba(color):
    color = tuple(float(c) for c in color)
    if len(color) == 3:
        color += (1.0,)
    if len(color) != 4 or any(not math.isfinite(c) or c < 0 for c in color):
        raise ValueError("Use three or four finite, nonnegative color components")
    if color[3] > 1:
        raise ValueError("Alpha must be in [0, 1]")
    return color


def srgb_hex(value):
    """Convert an sRGB #RRGGBB / #RRGGBBAA swatch to scene-linear RGBA."""
    raw = value.lstrip("#")
    if len(raw) not in (6, 8):
        raise ValueError("Expected #RRGGBB or #RRGGBBAA")
    rgba = [int(raw[i:i + 2], 16) / 255 for i in range(0, len(raw), 2)]
    rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
           for c in rgba[:3]]
    return tuple(rgb + [rgba[3] if len(rgba) == 4 else 1.0])


def capabilities(scene=None):
    """Report compiled features and accepted engines, restoring scene settings.

    RNA's static engine enum may omit dynamically registered engines such as
    Cycles. Assignment is a registration probe; an actual smoke render is still
    required before estimating or launching production renders.
    """
    scene = scene or bpy.context.scene
    original = scene.render.engine
    engines = []
    candidates = dict.fromkeys((original, "CYCLES", "BLENDER_EEVEE_NEXT",
                                "BLENDER_EEVEE", "BLENDER_WORKBENCH"))
    try:
        for engine in candidates:
            try:
                scene.render.engine = engine
            except (TypeError, ValueError):
                continue
            engines.append(engine)
    finally:
        scene.render.engine = original
    cycles = bool(getattr(bpy.app.build_options, "cycles", False))
    freestyle = bool(getattr(bpy.app.build_options, "freestyle", False))
    # Blender exposes this build flag through its optional Cycles module, not
    # bpy.app.build_options in every release. Keep unknown distinct from false.
    oidn = None
    if cycles:
        try:
            import _cycles
            value = getattr(_cycles, "with_openimagedenoise", None)
            oidn = value if isinstance(value, bool) else None
        except ImportError:
            pass
    return {
        "blender_version": bpy.app.version_string,
        "accepted_engines": engines,
        "cycles_compiled": cycles,
        "freestyle_compiled": freestyle,
        "openimagedenoise_compiled": oidn,
        "cpu_cycles_candidate": cycles and "CYCLES" in engines,
        "default_outline_candidate": cycles and freestyle and "CYCLES" in engines,
        "graphics_backend_verified": False,
        "render_verified": False,
    }


def configure_cycles_cpu(scene=None, *, threads=3, samples=64, denoise=False):
    """Select the explicit CPU route. Do not silently substitute another engine."""
    scene = scene or bpy.context.scene
    report = capabilities(scene)
    if not report["cpu_cycles_candidate"]:
        raise RuntimeError("This Blender build cannot select CPU Cycles")
    if int(threads) != threads or not 1 <= threads <= 1024:
        raise ValueError("threads must be a positive integer within Blender's range")
    if int(samples) != samples or samples < 1:
        raise ValueError("samples must be a positive integer")
    if denoise and report["openimagedenoise_compiled"] is not True:
        raise RuntimeError("CPU OpenImageDenoise is unavailable or unverified in this build; "
                           "use denoise=False and validate native sampling")
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = int(threads)
    scene.cycles.samples = int(samples)
    scene.cycles.use_denoising = bool(denoise)
    if denoise:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        if hasattr(scene.cycles, "denoising_use_gpu"):
            scene.cycles.denoising_use_gpu = False
    return report


def configure_freestyle(scene=None, *, view_layer=None, name="3DVideo Outline",
                        line_px=1.5, color=(0.018, 0.024, 0.035),
                        crease=False, crease_degrees=134.0, collection=None,
                        exclusive=True):
    """Create/update a named line set; optionally disable other sets, not delete.

    Start with visible silhouettes, borders and deliberately marked edges.
    Creases are opt-in because dense mechanical meshes can become illegible.
    line_px is the style thickness with absolute scene multiplier set to 1.
    """
    scene = scene or bpy.context.scene
    view_layer = view_layer or scene.view_layers[0]
    if not getattr(bpy.app.build_options, "freestyle", False):
        raise RuntimeError("Freestyle is not compiled into this Blender build")
    if scene.render.engine not in ("CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        raise RuntimeError("Choose a supported engine and smoke-test Freestyle first")
    line_px = _number(line_px, "line_px", 0.01)
    crease_degrees = _number(crease_degrees, "crease_degrees", 0, 180)
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = 1.0
    view_layer.use_freestyle = True
    settings = view_layer.freestyle_settings
    settings.mode = "EDITOR"
    settings.as_render_pass = False
    settings.crease_angle = math.radians(crease_degrees)
    lines = settings.linesets.get(name) or settings.linesets.new(name)
    if exclusive:
        for other in settings.linesets:
            other.show_render = other == lines
    lines.show_render = True
    lines.select_by_visibility = True
    lines.visibility = "VISIBLE"
    lines.select_by_edge_types = True
    lines.edge_type_combination = "OR"
    lines.edge_type_negation = "INCLUSIVE"
    lines.select_by_face_marks = False
    lines.select_by_image_border = False
    lines.select_by_collection = collection is not None
    lines.collection = collection
    lines.collection_negation = "INCLUSIVE"
    for flag in ("silhouette", "border", "crease", "ridge_valley",
                 "suggestive_contour", "material_boundary", "contour",
                 "external_contour", "edge_mark"):
        setattr(lines, "select_" + flag, False)
        setattr(lines, "exclude_" + flag, False)
    lines.select_silhouette = True
    lines.select_border = True
    lines.select_edge_mark = True
    lines.select_crease = bool(crease)
    style = lines.linestyle
    # A line style can be shared. Do not recolor another line set accidentally.
    if style.users > 1:
        style = style.copy()
        lines.linestyle = style
    style.color = _rgba(color)[:3]
    style.alpha = 1.0
    style.thickness = line_px
    style.thickness_position = "CENTER"
    style.caps = "ROUND"
    style.use_chaining = True
    return lines


def _material(name, engine):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material["3d_video_engine"] = engine
    material.node_tree.nodes.clear()
    return material, material.node_tree.nodes, material.node_tree.links


def _node(nodes, kind, name, x, y):
    node = nodes.new(kind)
    node.name = name
    node.label = name
    node.location = (x, y)
    return node


def cycles_toon_material(name, color, *, diffuse_size=0.55,
                         diffuse_smooth=0.025, specular=0.10,
                         gloss_size=0.14, gloss_smooth=0.04,
                         highlight_color=(0.95, 0.95, 0.95, 1),
                         shadow_lift=0.025, finish_mix=0.0,
                         metallic=0.0, roughness=0.4, scene=None):
    """Build a Cycles toon material with optional restrained Principled finish.

    Build opaque surfaces. Colors are scene-linear; use srgb_hex for swatches.
    finish_mix blends in material-specific metallic/roughness behavior; it is
    an art-direction control and softens the strict toon appearance.
    shadow_lift is a small emission floor, not physically reflected light.
    """
    scene = scene or bpy.context.scene
    if scene.render.engine != "CYCLES":
        raise RuntimeError("Toon BSDF requires Cycles; configure the scene first")
    color, highlight_color = _rgba(color), _rgba(highlight_color)
    values = {key: _number(value, key, 0, 1) for key, value in {
        "diffuse_size": diffuse_size, "diffuse_smooth": diffuse_smooth,
        "specular": specular, "gloss_size": gloss_size,
        "gloss_smooth": gloss_smooth, "finish_mix": finish_mix,
        "metallic": metallic, "roughness": roughness,
    }.items()}
    shadow_lift = _number(shadow_lift, "shadow_lift")
    material, nodes, links = _material(name, "CYCLES")
    material.diffuse_color = color
    base = _node(nodes, "ShaderNodeRGB", "Base Color", -600, 180)
    base.outputs[0].default_value = color
    diffuse = _node(nodes, "ShaderNodeBsdfToon", "Toon Diffuse", -350, 220)
    diffuse.component = "DIFFUSE"
    diffuse.inputs["Size"].default_value = values["diffuse_size"]
    diffuse.inputs["Smooth"].default_value = values["diffuse_smooth"]
    links.new(base.outputs[0], diffuse.inputs["Color"])
    gloss = _node(nodes, "ShaderNodeBsdfToon", "Toon Gloss", -350, -40)
    gloss.component = "GLOSSY"
    gloss.inputs["Color"].default_value = highlight_color
    gloss.inputs["Size"].default_value = values["gloss_size"]
    gloss.inputs["Smooth"].default_value = values["gloss_smooth"]
    mix = _node(nodes, "ShaderNodeMixShader", "Toon Mix", -80, 200)
    mix.inputs[0].default_value = values["specular"]
    links.new(diffuse.outputs[0], mix.inputs[1])
    links.new(gloss.outputs[0], mix.inputs[2])
    lift = _node(nodes, "ShaderNodeEmission", "Shadow Lift", -80, -80)
    lift.inputs["Strength"].default_value = shadow_lift
    links.new(base.outputs[0], lift.inputs["Color"])
    add = _node(nodes, "ShaderNodeAddShader", "Toon + Lift", 160, 180)
    links.new(mix.outputs[0], add.inputs[0])
    links.new(lift.outputs[0], add.inputs[1])
    surface = add.outputs[0]
    if values["finish_mix"] > 0:
        finish = _node(nodes, "ShaderNodeBsdfPrincipled", "Material Finish", 130, -120)
        links.new(base.outputs[0], finish.inputs["Base Color"])
        finish.inputs["Metallic"].default_value = values["metallic"]
        finish.inputs["Roughness"].default_value = values["roughness"]
        blend = _node(nodes, "ShaderNodeMixShader", "Finish Mix", 440, 180)
        blend.inputs[0].default_value = values["finish_mix"]
        links.new(surface, blend.inputs[1])
        links.new(finish.outputs[0], blend.inputs[2])
        surface = blend.outputs[0]
    output = _node(nodes, "ShaderNodeOutputMaterial", "Surface", 680, 180)
    links.new(surface, output.inputs["Surface"])
    return material


def eevee_cel_material(name, color, *, bands=((0.0, 0.18), (0.35, 0.52),
                                            (0.65, 1.0)), scene=None):
    """Opaque EEVEE-only diffuse -> RGB -> constant light bands times albedo.

    Engine registration does not prove a working graphics backend. Render a
    representative frame before committing to EEVEE. Band thresholds need
    calibration with the actual scene lights and color-management settings.
    """
    scene = scene or bpy.context.scene
    if not scene.render.engine.startswith("BLENDER_EEVEE"):
        raise RuntimeError("Shader to RGB requires EEVEE; it cannot render in Cycles")
    color = _rgba(color)
    bands = sorted((_number(p, "band position", 0, 1),
                    _number(v, "band value")) for p, v in bands)
    if not 2 <= len(bands) <= 32 or len({p for p, _ in bands}) != len(bands):
        raise ValueError("Supply 2–32 bands with distinct positions")
    material, nodes, links = _material(name, "EEVEE")
    material.diffuse_color = color
    base = _node(nodes, "ShaderNodeRGB", "Base Color", -420, -160)
    base.outputs[0].default_value = color
    diffuse = _node(nodes, "ShaderNodeBsdfDiffuse", "Light Diffuse", -660, 180)
    diffuse.inputs["Color"].default_value = (1, 1, 1, 1)
    rgb = _node(nodes, "ShaderNodeShaderToRGB", "EEVEE Lighting", -430, 180)
    links.new(diffuse.outputs[0], rgb.inputs[0])
    ramp = _node(nodes, "ShaderNodeValToRGB", "Light Bands", -200, 180)
    ramp.color_ramp.interpolation = "CONSTANT"
    for i, (position, value) in enumerate(bands):
        element = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(position)
        element.position, element.color = position, (value, value, value, 1)
    links.new(rgb.outputs["Color"], ramp.inputs["Fac"])
    multiply = _node(nodes, "ShaderNodeMixRGB", "Albedo Times Light", 50, 180)
    multiply.blend_type = "MULTIPLY"
    multiply.inputs[0].default_value = 1.0
    links.new(base.outputs[0], multiply.inputs[1])
    links.new(ramp.outputs["Color"], multiply.inputs[2])
    emission = _node(nodes, "ShaderNodeEmission", "Cel Surface", 280, 180)
    links.new(multiply.outputs[0], emission.inputs["Color"])
    output = _node(nodes, "ShaderNodeOutputMaterial", "Surface", 500, 180)
    links.new(emission.outputs[0], output.inputs["Surface"])
    return material


def attach_base_color(material, color_socket):
    """Connect an image/procedural albedo in this material's own node tree."""
    if not color_socket.is_output or color_socket.node.id_data != material.node_tree:
        raise ValueError("Use an output socket from this material's node tree")
    targets = (("Toon Diffuse", "Color"), ("Shadow Lift", "Color"),
               ("Material Finish", "Base Color"), ("Albedo Times Light", 1))
    for name, socket in targets:
        node = material.node_tree.nodes.get(name)
        if node is not None:
            material.node_tree.links.new(color_socket, node.inputs[socket])


def attach_normal(material, normal_socket):
    """Connect a Bump/Normal Map output without discarding the toon shaders."""
    if not normal_socket.is_output or normal_socket.node.id_data != material.node_tree:
        raise ValueError("Use an output socket from this material's node tree")
    for name in ("Toon Diffuse", "Toon Gloss", "Material Finish", "Light Diffuse"):
        node = material.node_tree.nodes.get(name)
        if node is not None:
            material.node_tree.links.new(normal_socket, node.inputs["Normal"])


def add_bevel(obj, width, *, segments=3, angle_degrees=30, smooth=None,
              weighted_normals=True, name="3DVideo Bevel"):
    """Add/update an angle-limited manufacturing bevel, then weighted normals.

    Width is in local Blender units. Require unit object scale; deliberately
    apply/bake transforms before rigging. Parent scale also affects world size.
    smooth=None preserves authored face shading; True/False is explicit.
    """
    if obj.type != "MESH":
        raise TypeError("Bevel helper requires a mesh object")
    if any(abs(s - 1.0) > 1e-5 for s in obj.scale):
        raise ValueError("Apply object scale intentionally before adding the bevel")
    width = _number(width, "width", 1e-8)
    angle_degrees = _number(angle_degrees, "angle_degrees", 0, 180)
    if int(segments) != segments or segments < 1:
        raise ValueError("segments must be a positive integer")
    bevel = obj.modifiers.get(name)
    if bevel is not None and bevel.type != "BEVEL":
        raise ValueError(f"Modifier {name!r} exists with another type")
    bevel = bevel or obj.modifiers.new(name, "BEVEL")
    bevel.width = width
    bevel.segments = int(segments)
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(angle_degrees)
    bevel.use_clamp_overlap = True
    bevel.harden_normals = bool(weighted_normals)
    bevel.face_strength_mode = "FSTR_AFFECTED" if weighted_normals else "FSTR_NONE"
    if smooth is not None:
        for polygon in obj.data.polygons:
            polygon.use_smooth = bool(smooth)
    normal_name = name + " Normals"
    normal = obj.modifiers.get(normal_name)
    if normal is not None and normal.type != "WEIGHTED_NORMAL":
        raise ValueError(f"Modifier {normal_name!r} exists with another type")
    if weighted_normals:
        normal = normal or obj.modifiers.new(normal_name, "WEIGHTED_NORMAL")
        if list(obj.modifiers).index(normal) < list(obj.modifiers).index(bevel):
            raise ValueError("Place the weighted-normal modifier after this bevel")
        normal.keep_sharp = True
        normal.use_face_influence = True
        normal.mode = "FACE_AREA_WITH_ANGLE"
    elif normal is not None:
        obj.modifiers.remove(normal)
        normal = None
    return bevel, normal


def mark_outline_edges(obj, edge_indices, *, clear=False):
    """Mark only selected structural edges; never outline every triangle."""
    if obj.type != "MESH":
        raise TypeError("Edge marks require a mesh")
    indices = list(edge_indices)
    if any(not isinstance(i, int) or not 0 <= i < len(obj.data.edges) for i in indices):
        raise ValueError("An edge index is outside this mesh")
    if clear:
        for edge in obj.data.edges:
            edge.use_freestyle_mark = False
    for index in indices:
        obj.data.edges[index].use_freestyle_mark = True


def assert_material_engine(material, engine):
    """Reject known engine-exclusive nodes, including those in nested groups."""
    visited = set()

    def visit(tree):
        if tree is None or tree.as_pointer() in visited:
            return
        visited.add(tree.as_pointer())
        for node in tree.nodes:
            if node.bl_idname == "ShaderNodeShaderToRGB" and not engine.startswith("BLENDER_EEVEE"):
                raise RuntimeError(f"{material.name}: Shader to RGB requires EEVEE")
            if node.bl_idname == "ShaderNodeBsdfToon" and engine != "CYCLES":
                raise RuntimeError(f"{material.name}: Toon BSDF requires Cycles")
            if node.type == "GROUP":
                visit(node.node_tree)

    visit(material.node_tree if material.use_nodes else None)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args not in ([], ["--probe"]):
        raise SystemExit("Usage: blender -b --python-exit-code 1 --python blender_style.py -- --probe")
    print(json.dumps(capabilities(), indent=2))
