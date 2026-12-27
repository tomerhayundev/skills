"""bm: small helpers for building and rendering Blender scenes from a script (Blender 4.2 LTS to 5.x).

Use it inside Blender's Python, headless or in a live session:

    blender -b --factory-startup --python my_scene.py -- --out renders/

    import sys; sys.path.insert(0, r"<this folder>")
    import bm
    bm.reset()
    bm.gpu()                       # OptiX > CUDA > HIP > Metal > oneAPI, else CPU; returns what it chose
    bm.cycles(samples=128)         # or bm.eevee(64)
    bm.colour()                    # AgX, base contrast
    ...
    bm.render_still("renders/hero.png")

Every helper takes real-world metres. Names changed between Blender versions (Principled BSDF inputs in 4.0, the
compositor and the sky texture in 5.0, layered actions in 4.4); each helper tries the new name and falls back.
Nothing here needs the compositor: the AI passes (clay, depth, normal, mask) are rendered by swapping materials,
which works the same in Cycles and EEVEE and in every version.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True  # the skill folder stays clean

# ---------------------------------------------------------------------------------------------------------------
# Scene


def reset(unit_scale=1.0, fps=30, size=(1920, 1080)):
    """An empty scene in metres: every object and datablock removed, frame rate and size set. Headless runs only:
    never in the user's open Blender (a live MCP session is their work; it would wipe their file)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = unit_scale
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    return sc


def collection(name, parent=None):
    """A collection by name (made once), linked under the scene or a parent collection."""
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    parent = parent or bpy.context.scene.collection
    if col.name not in [c.name for c in parent.children]:
        parent.children.link(col)
    return col


def link(ob, col=None):
    col = col or bpy.context.scene.collection
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def parent(child, par):
    """Parent `child` to `par` and keep it exactly where it is. Setting .parent alone, or .matrix_world before the
    parent's own matrix is updated, silently moves the child (a light ended up inside the product)."""
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()
    bpy.context.view_layer.update()
    child.matrix_world = mw
    return child


def bounds(objs):
    """World-space (min, max, centre, size) of the given objects' bounding boxes."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type in {"MESH", "CURVE", "FONT", "META", "SURFACE"} for c in o.bound_box]
    if not pts:
        return Vector(), Vector(), Vector(), Vector()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, (lo + hi) / 2, hi - lo


# ---------------------------------------------------------------------------------------------------------------
# Render settings


def gpu(prefer=("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI")):
    """Turn on the best GPU for Cycles. Headless Blender starts on the CPU unless a script does this."""
    sc = bpy.context.scene
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return "CPU"
    for kind in prefer:
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        devs = [d for d in prefs.devices if d.type == kind]
        if devs:
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            return kind
    sc.cycles.device = "CPU"
    return "CPU"


def cycles(samples=128, noise=0.01, denoise=True, bounces=None, motion_blur=False):
    """Cycles with adaptive sampling and the denoiser. 64-128 samples + denoise is enough for most product stills;
    glass, caustics and dim interiors want 256-1024."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = noise
    c.use_denoising = denoise
    for attr, val in (("denoiser", "OPENIMAGEDENOISE"), ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(c, attr, val)
        except (TypeError, AttributeError):
            pass
    try:
        c.denoising_use_gpu = True
    except AttributeError:
        pass
    if bounces:
        c.max_bounces = bounces
    sc.render.use_motion_blur = motion_blur
    sc.render.use_persistent_data = True  # keep the scene on the GPU between frames: clips render much faster
    try:
        c.use_animated_seed = True  # a new noise pattern per frame: a fixed one sticks to the lens in a clip
    except AttributeError:
        pass
    return sc


def eevee(samples=64, raytracing=True):
    """EEVEE (Next in 4.2+): seconds a frame, good for previews, stylised looks and long clips."""
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    ee = sc.eevee
    ee.taa_render_samples = samples
    for attr, val in (("use_raytracing", raytracing), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    return sc


def colour(view="AgX", look="Base Contrast", exposure=0.0, gamma=1.0):
    """Colour management. AgX (4.0+) rolls highlights off like film; Filmic on older files; 'Standard' only for
    flat data passes (depth, masks, normals) and graphics that must keep exact colours."""
    vs = bpy.context.scene.view_settings
    try:
        vs.view_transform = view
    except TypeError:
        vs.view_transform = "Filmic"
    for cand in (f"{vs.view_transform} - {look}", look, "None"):
        try:
            vs.look = cand
            break
        except TypeError:
            continue
    vs.exposure = exposure
    vs.gamma = gamma


def output(path=None, fmt="PNG", rgba=False, depth="8"):
    sc = bpy.context.scene
    im = sc.render.image_settings
    try:
        im.media_type = "IMAGE"  # 5.x splits images from video
    except (AttributeError, TypeError):
        pass
    im.file_format = fmt
    im.color_mode = "RGBA" if rgba else "RGB"
    if hasattr(im, "color_depth") and fmt in {"PNG", "TIFF", "OPEN_EXR"}:
        try:
            im.color_depth = depth
        except TypeError:
            pass
    sc.render.film_transparent = rgba
    if path:
        sc.render.filepath = os.path.abspath(path)  # a relative path is read from Blender's own folder, not yours


def render_still(path, frame=None, rgba=False):
    """Render one frame to a PNG and return its path."""
    path = os.path.abspath(path)  # Blender reads a relative path from the .blend, not from here
    sc = bpy.context.scene
    if frame is not None:
        sc.frame_set(frame)
    output(path, rgba=rgba)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    return path


def render_frames(folder, start=None, end=None, step=1, rgba=False):
    """Render a PNG sequence (folder/0001.png ...). Encode it afterwards with ffmpeg (see encode.py): a sequence
    survives a crash halfway, a video file does not."""
    sc = bpy.context.scene
    if start is not None:
        sc.frame_start = start
    if end is not None:
        sc.frame_end = end
    sc.frame_step = step
    os.makedirs(folder, exist_ok=True)
    output(os.path.join(folder, "####"), rgba=rgba)
    bpy.ops.render.render(animation=True)
    return folder


# ---------------------------------------------------------------------------------------------------------------
# Materials


def node(nt, kind):
    """The first node of a type in a tree ('BSDF_PRINCIPLED', 'BACKGROUND', 'OUTPUT_MATERIAL', 'OUTPUT_WORLD').
    Never look nodes up by name: default names are translated when Blender runs in another language."""
    return next((n for n in nt.nodes if n.type == kind), None)


def _nodes(idblock):
    """Make sure a material or world has its node tree (5.x always has one; `use_nodes` is deprecated there)."""
    if getattr(idblock, "node_tree", None) is None:
        idblock.use_nodes = True
    return idblock.node_tree

_ALIASES = {
    "Subsurface": ("Subsurface Weight", "Subsurface"),
    "Specular": ("Specular IOR Level", "Specular"),
    "Transmission": ("Transmission Weight", "Transmission"),
    "Coat": ("Coat Weight", "Clearcoat"),
    "Coat Roughness": ("Coat Roughness", "Clearcoat Roughness"),
    "Sheen": ("Sheen Weight", "Sheen"),
    "Emission": ("Emission Color", "Emission"),
}


def _set(node, name, value):
    for n in _ALIASES.get(name, (name,)):
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


# Starting points measured against reference photos; tune by eye. Colours are linear RGB, roughness 0-1.
PRESETS = {
    "ceramic_glazed": dict(base=(0.85, 0.84, 0.80), rough=0.08, coat=0.6, coat_rough=0.03),
    "ceramic_matte": dict(base=(0.78, 0.76, 0.72), rough=0.62),
    "porcelain": dict(base=(0.90, 0.90, 0.88), rough=0.18, subsurface=0.05),
    "concrete": dict(base=(0.42, 0.41, 0.39), rough=0.88, bump=0.35, noise_scale=180),
    "plastic_gloss": dict(base=(0.05, 0.25, 0.8), rough=0.18),
    "plastic_matte": dict(base=(0.6, 0.6, 0.6), rough=0.55),
    "rubber": dict(base=(0.02, 0.02, 0.02), rough=0.75),
    "metal_polished": dict(base=(0.91, 0.92, 0.92), metal=1.0, rough=0.08),
    "metal_brushed": dict(base=(0.85, 0.85, 0.86), metal=1.0, rough=0.32, aniso=0.6),
    "gold": dict(base=(1.0, 0.77, 0.34), metal=1.0, rough=0.18),
    "copper": dict(base=(0.95, 0.64, 0.54), metal=1.0, rough=0.25),
    "glass": dict(base=(1, 1, 1), rough=0.0, transmission=1.0, ior=1.45),
    "glass_frosted": dict(base=(1, 1, 1), rough=0.35, transmission=1.0, ior=1.45),
    "water": dict(base=(1, 1, 1), rough=0.02, transmission=1.0, ior=1.333),
    "wood_light": dict(base=(0.55, 0.38, 0.22), rough=0.55, grain=0.65),
    "walnut_oiled": dict(base=(0.16, 0.075, 0.035), rough=0.5, grain=0.45, coat=0.08, coat_rough=0.45),
    "fabric": dict(base=(0.35, 0.33, 0.30), rough=0.9, sheen=0.6),
    "paper": dict(base=(0.88, 0.87, 0.84), rough=0.8, subsurface=0.02),
    "skin": dict(base=(0.80, 0.55, 0.45), rough=0.45, subsurface=0.25),
    "clay": dict(base=(0.6, 0.6, 0.6), rough=0.7),
}


def srgb(c):
    """A colour as people give it (a hex '#7d8f78' or 0-255 / 0-1 sRGB triple) to the linear RGB Blender's API
    wants. Passing a hex or picker value straight into a socket makes every colour pale and washed out."""
    if isinstance(c, str):
        h = c.lstrip("#")
        c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    elif max(c[:3]) > 1:
        c = tuple(v / 255 for v in c[:3])
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c[:3])


def material(name, preset="clay", base=None, **over):
    """A Principled BSDF material from a preset, with any value overridden (base='#hex' or linear (r,g,b), rough=,
    metal=, ...).
    Presets with bump/wave add a fine procedural surface so nothing reads as perfectly smooth CG."""
    p = dict(PRESETS[preset])
    p.update(over)
    if base is not None:
        p["base"] = srgb(base) if isinstance(base, str) else base
    m = bpy.data.materials.new(name)
    _nodes(m)
    nt = m.node_tree
    bsdf = node(nt, "BSDF_PRINCIPLED")
    r, g, b = p["base"][:3]
    _set(bsdf, "Base Color", (r, g, b, 1))
    m.diffuse_color = (r, g, b, 1)  # the viewport and Workbench (playblast) colour
    m.roughness = p.get("rough", 0.5)
    _set(bsdf, "Roughness", p.get("rough", 0.5))
    _set(bsdf, "Metallic", p.get("metal", 0.0))
    if "ior" in p:
        _set(bsdf, "IOR", p["ior"])
    if "transmission" in p:
        _set(bsdf, "Transmission", p["transmission"])
    if "coat" in p:
        _set(bsdf, "Coat", p["coat"])
        _set(bsdf, "Coat Roughness", p.get("coat_rough", 0.03))
    if "subsurface" in p:
        _set(bsdf, "Subsurface", p["subsurface"])
    if "sheen" in p:
        _set(bsdf, "Sheen", p["sheen"])
    if "aniso" in p:
        _set(bsdf, "Anisotropic", p["aniso"])
    if p.get("bump"):
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = p.get("noise_scale", 120)
        tex.inputs["Detail"].default_value = 8
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = p["bump"]
        bump.inputs["Distance"].default_value = 0.002
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if p.get("grain"):  # wood: growth rings round X, so a board shows long arched stripes along its length
        coord = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (0.15, 1.0, 1.0)  # stretched along the board
        mp.inputs["Location"].default_value = (0.0, 0.45, 0.3)  # the log's heart lies outside the board
        nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
        rings = nt.nodes.new("ShaderNodeTexWave")
        rings.wave_type = "RINGS"
        rings.rings_direction = "X"
        rings.inputs["Scale"].default_value = 40.0  # about 1.5 cm between growth lines
        rings.inputs["Distortion"].default_value = 4.5
        rings.inputs["Detail Roughness"].default_value = 0.65
        rings.inputs["Detail"].default_value = 6.0
        rings.inputs["Detail Scale"].default_value = 1.5
        nt.links.new(mp.outputs["Vector"], rings.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        k = p["grain"]  # darkest streak as a share of the base colour
        ramp.color_ramp.elements[0].color = (r * k, g * k, b * k, 1)
        ramp.color_ramp.elements[1].color = (r, g, b, 1)
        ramp.color_ramp.elements[0].position = 0.25
        nt.links.new(rings.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMapRange")  # the dark late wood is a little rougher
        rr.inputs["To Min"].default_value = p.get("rough", 0.5) + 0.1
        rr.inputs["To Max"].default_value = p.get("rough", 0.5) - 0.05
        nt.links.new(rings.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    if p.get("wave"):
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 3.0
        wave.inputs["Distortion"].default_value = 6.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (r * 0.6, g * 0.6, b * 0.6, 1)
        ramp.color_ramp.elements[1].color = (r, g, b, 1)
        nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def assign(ob, mat):
    if ob.data.materials:
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = mat
    else:
        ob.data.materials.append(mat)
    return ob


def image_material(name, color=None, rough=None, normal=None, metal=None, disp=None, scale=1.0, uv=False,
                   grade=None, metal_value=None, offset=(0.0, 0.0, 0.0), normal_strength=1.0):
    """A PBR material from texture files (a CC0 texture set: colour, roughness, normal (OpenGL), metal, height).
    Colour is sRGB, the rest Non-Color. `scale` = repeats per metre. Default: box projection in object space, so
    it works without UVs on simple shapes, in renders only. uv=True reads the UV map instead (run bm.uv_box()
    first): the only kind a GLB, a game engine or another tool can carry. grade=(hue, saturation, value), e.g.
    (0.5, 1.1, 0.6) for darker, richer wood, corrects a texture whose colour is not what its name says, without
    editing the file. `offset` (metres x scale) shifts where the texture starts: give each repeated part (boards,
    panels, tiles) its own offset, and a slightly different grade value, so they are not cut from one picture.
    `normal_strength` scales the normal map (1.2-1.6 when a scan reads flat in raking light)."""
    m = bpy.data.materials.new(name)
    _nodes(m)
    nt = m.node_tree
    bsdf = node(nt, "BSDF_PRINCIPLED")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    mapping.inputs["Location"].default_value = offset
    nt.links.new(coord.outputs["UV" if uv else "Object"], mapping.inputs["Vector"])

    def tex(path, non_color):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path, check_existing=True)
        n.image.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
        if not uv:
            n.projection = "BOX"
            n.projection_blend = 0.2
        nt.links.new(mapping.outputs["Vector"], n.inputs["Vector"])
        return n

    if metal_value is not None:
        _set(bsdf, "Metallic", metal_value)
    if color:
        out = tex(color, False).outputs["Color"]
        if grade:
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            for i, v in zip(("Hue", "Saturation", "Value"), grade):
                hsv.inputs[i].default_value = v
            nt.links.new(out, hsv.inputs["Color"])
            out = hsv.outputs["Color"]
        nt.links.new(out, bsdf.inputs["Base Color"])
    if rough:
        nt.links.new(tex(rough, True).outputs["Color"], bsdf.inputs["Roughness"])
    if metal:
        nt.links.new(tex(metal, True).outputs["Color"], bsdf.inputs["Metallic"])
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex(normal, True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if disp:
        d = nt.nodes.new("ShaderNodeDisplacement")
        d.inputs["Scale"].default_value = 0.02
        nt.links.new(tex(disp, True).outputs["Color"], d.inputs["Height"])
        out = node(nt, "OUTPUT_MATERIAL")
        nt.links.new(d.outputs["Displacement"], out.inputs["Displacement"])
    return m


# ---------------------------------------------------------------------------------------------------------------
# 3D files for other tools: UVs, baking, GLB


def apply_modifiers(ob):
    """Freeze an object's modifiers (bevel, booleans, lathe, smooth) into its mesh, so cut faces exist as real
    faces for UVs, baking and export."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.clear()
    ob.data = me
    return ob


def uv_box(ob, size=1.0):
    """Box UVs at real size: 1 metre of surface = `size` UV units, each face projected along its main axis. For
    tiled textures (wood, stone, fabric from a library) with image_material(uv=True, scale=repeats per metre):
    exports to GLB as it is. Opposite faces share UV space, so never bake onto these: bake() makes its own.
    Applies modifiers first, so faces cut by a boolean get UVs too."""
    import bmesh

    apply_modifiers(ob)
    b = bmesh.new()
    b.from_mesh(ob.data)
    lay = b.loops.layers.uv.verify()
    sx, sy, sz = ob.scale
    for f in b.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            p = lp.vert.co
            x, y, z = p.x * sx, p.y * sy, p.z * sz
            if ax == 0:
                lp[lay].uv = (y * size, z * size)
            elif ax == 1:
                lp[lay].uv = (x * size, z * size)
            else:
                lp[lay].uv = (x * size, y * size)
    b.to_mesh(ob.data)
    b.free()
    return ob


def _unwrap(ob, name="bake", margin=0.01):
    """A new non-overlapping UV map (smart project) made active for baking; the old ones stay for reading."""
    uvs = ob.data.uv_layers
    old = uvs.active
    lay = uvs.new(name=name)
    if old:
        old.active_render = True  # materials keep reading their own coordinates while baking
    uvs.active = lay
    with bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob],
                                   selected_editable_objects=[ob]):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin)
        bpy.ops.object.mode_set(mode="OBJECT")
    return lay


def bake(ob, folder, size=1024, samples=16, margin=8):
    """Bake whatever the object's materials do (procedural nodes, a graded or box-projected texture, several
    materials) into three image files on one fresh UV map: base colour (sRGB), roughness and normal (Non-Color,
    OpenGL like glTF), then give the object one image material that every tool can read. Needed before a GLB
    whenever a material is more than plain image textures on UVs. Cycles; about a second per map at 1K on a GPU.
    Metallic, coat and IOR come over as single values when they are not driven by a texture."""
    sc = bpy.context.scene
    engine, smp = sc.render.engine, None
    sc.render.engine = "CYCLES"
    smp, sc.cycles.samples = sc.cycles.samples, samples
    apply_modifiers(ob)
    lay = _unwrap(ob)
    os.makedirs(folder, exist_ok=True)
    mats = [s.material for s in ob.material_slots if s.material]
    scalars = {}
    for m in mats[:1]:
        bsdf = node(m.node_tree, "BSDF_PRINCIPLED") if m.node_tree else None
        for k in ("Metallic", "Coat Weight", "Coat Roughness", "IOR"):
            if bsdf and k in bsdf.inputs and not bsdf.inputs[k].is_linked:
                scalars[k] = bsdf.inputs[k].default_value
    files = {}
    for kind, btype, non_color in (("color", "DIFFUSE", False), ("rough", "ROUGHNESS", True), ("normal", "NORMAL", True)):
        img = bpy.data.images.new(f"{ob.name}_{kind}", size, size, alpha=False, float_buffer=False)
        img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
        added = []
        for m in mats:
            nt = m.node_tree
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = img
            uvn = nt.nodes.new("ShaderNodeUVMap")
            uvn.uv_map = lay.name
            nt.links.new(uvn.outputs["UV"], n.inputs["Vector"])
            for x in nt.nodes:
                x.select = False
            n.select = True
            nt.nodes.active = n
            added.append((nt, n, uvn))
        kw = dict(type=btype, margin=margin, use_clear=True)
        if btype == "DIFFUSE":
            kw["pass_filter"] = {"COLOR"}
        if btype == "NORMAL":
            kw["normal_space"] = "TANGENT"
        with bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob],
                                       selected_editable_objects=[ob]):
            bpy.ops.object.bake(**kw)
        path = os.path.join(os.path.abspath(folder), f"{ob.name}_{kind}.png")
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        files[kind] = path
        for nt, n, uvn in added:
            nt.nodes.remove(n)
            nt.nodes.remove(uvn)
    for l in [l for l in ob.data.uv_layers if l.name != lay.name]:
        ob.data.uv_layers.remove(l)
    ob.data.uv_layers.active = ob.data.uv_layers[lay.name]
    ob.data.uv_layers[lay.name].active_render = True
    m = image_material(ob.name + " baked", color=files["color"], rough=files["rough"], normal=files["normal"], uv=True)
    bsdf = node(m.node_tree, "BSDF_PRINCIPLED")
    for k, v in scalars.items():
        _set(bsdf, k, v)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    sc.render.engine, sc.cycles.samples = engine, smp
    return files


def export_glb(objs, path, tex="JPEG", quality=88, max_tex=None, draco=False):
    """Write a GLB of these objects only, modifiers applied, Y-up. tex="JPEG" (the default here) keeps the file
    small: the exporter's own AUTO writes PNG for roughness and normal and can triple the size. max_tex=1024
    shrinks bigger textures first (in place: export last). draco=True compresses geometry only, worth it for meshes
    over ~50k triangles served to a web viewer, never for a file going to another tool. Returns its size in MB.
    Check it afterwards with scripts/check_glb.py."""
    if max_tex:
        seen = set()
        for o in objs:
            for s in getattr(o, "material_slots", []):
                if s.material and s.material.node_tree:
                    for n in s.material.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image and n.image.name not in seen:
                            seen.add(n.image.name)
                            w, h = n.image.size
                            if max(w, h) > max_tex:
                                k = max_tex / max(w, h)
                                n.image.scale(max(1, round(w * k)), max(1, round(h * k)))
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    kw = dict(filepath=os.path.abspath(path), export_format="GLB", use_selection=True, export_apply=True,
              export_yup=True, export_image_format=tex, export_draco_mesh_compression_enable=draco)
    if tex == "JPEG":
        kw["export_jpeg_quality"] = quality
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError:  # an exporter without one of the newer options
        kw.pop("export_jpeg_quality", None)
        bpy.ops.export_scene.gltf(**kw)
    return round(os.path.getsize(path) / 1e6, 2)


def solids(ob, boxes):
    """The simple shapes that stop a body in a game: boxes = [((x0, y0, z0), (x1, y1, z1)), ...] in metres, in the scene's own axes, few and convex, a little inside what the eye sees; doorways stay free. Named
    UCX_<name of ob>_00, _01, ... which Unreal's FBX import takes as the collision of that model; for Godot rename them to end in -convcolonly; elsewhere assign them by hand. Hidden in renders."""
    out = []
    for i, (a, b) in enumerate(boxes):
        (x0, x1), (y0, y1), (z0, z1) = (sorted(q) for q in zip(a, b))
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        me = bpy.data.meshes.new(f"UCX_{ob.name}_{i:02d}")
        me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        o = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(o)
        o.hide_render, o.display_type = True, "WIRE"
        out.append(o)
    return out


def export_fbx(objs, path):
    """An FBX of these objects (still ones, with their `solids`) for a game engine: modifiers applied, true size, no animation. Prefer GLB where the engine takes it: it carries materials and pictures; FBX brings only plain
    colours and names. Read it back with scripts/check_glb.py, then measure it once more inside the engine. Returns its size in MB."""
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=os.path.abspath(path), use_selection=True, object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", axis_forward="-Z", axis_up="Y",
                             use_mesh_modifiers=True, mesh_smooth_type="FACE", colors_type="LINEAR", add_leaf_bones=False, bake_anim=False)
    return round(os.path.getsize(path) / 1e6, 2)


# ---------------------------------------------------------------------------------------------------------------
# Shapes and finishing


def bevel(ob, width=0.002, segments=3, angle=30):
    """Real edges catch light. A small bevel plus smooth-by-angle is the cheapest cure for the CG look."""
    mod = ob.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle)
    mod.harden_normals = True
    smooth(ob, angle)
    return ob


def smooth(ob, angle=30):
    with bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        for op in ("shade_auto_smooth", "shade_smooth_by_angle"):
            fn = getattr(bpy.ops.object, op, None)
            if fn:
                try:
                    fn(angle=math.radians(angle))
                    return ob
                except Exception:
                    continue
        bpy.ops.object.shade_smooth()
    return ob


def lathe(name, profile, steps=128, thickness=0.0, subdiv=1, mat=None):
    """A turned object (mug, cup, bowl, vase, bottle, lamp base) from its half profile: a list of (radius, height)
    points in metres from the bottom centre outwards and up, spun round Z. thickness > 0 gives it a wall
    (Solidify, inwards); give the profile itself an inner wall instead when the rim must be exact. Libraries rarely
    have everyday turned objects; this makes one at real size in a few lines. A handle is a separate curve."""
    import bmesh

    me = bpy.data.meshes.new(name)
    b = bmesh.new()
    vs = [b.verts.new((r, 0.0, z)) for r, z in profile]
    for v0, v1 in zip(vs, vs[1:]):
        b.edges.new((v0, v1))
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    scr = ob.modifiers.new("Lathe", "SCREW")
    scr.steps = scr.render_steps = steps
    scr.use_merge_vertices = True
    scr.merge_threshold = 1e-5  # the 1 cm default welds a thin object (a 5 mm pen) into nothing
    scr.use_normal_calculate = True
    if thickness:
        sol = ob.modifiers.new("Wall", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = -1
    if subdiv:
        sub = ob.modifiers.new("Smooth", "SUBSURF")
        sub.levels = sub.render_levels = subdiv
    smooth(ob, 60)
    if mat:
        assign(ob, mat)
    return ob


def tube(name, points, radius=0.006, mat=None, resolution=12):
    """A smooth tube along points (a mug handle, a cable, a pipe): a bezier curve with a round bevel."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = resolution // 3
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, co in zip(sp.bezier_points, points):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def reflection_card(name, location, target=(0, 0, 0), size=(0.3, 1.0), strength=8.0, k=6000):
    """An emissive card that glossy surfaces reflect as a clean long highlight, invisible to the camera and casting
    no shadow: the studio trick that describes the shape of glass, metal and glaze (Cycles)."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0], size[1], 1)
    ob.location = location
    look_at(ob, target)
    ob.rotation_euler.rotate_axis("X", math.radians(180))  # face the target with the emitting side
    m = _emit_material(name, lambda nt, em: (em.inputs["Color"].__setattr__("default_value", (*kelvin(k), 1)),
                                             em.inputs["Strength"].__setattr__("default_value", strength)))
    assign(ob, m)
    for attr in ("visible_camera", "visible_shadow"):
        if hasattr(ob, attr):
            setattr(ob, attr, False)
    return ob


def shadow_catcher(size=4.0):
    """A floor that shows only shadows (and reflections) on a transparent render, for compositing over a photo or
    a colour later (Cycles; render with rgba=True)."""
    bpy.ops.mesh.primitive_plane_add(size=size)
    ob = bpy.context.active_object
    ob.name = "Shadow catcher"
    ob.is_shadow_catcher = True
    return ob


def import_model(path, height=None, name=None, col=None, width=None):
    """Import GLB/GLTF/FBX/OBJ/STL/PLY/USD, join nothing, and return (root, meshes): an empty that holds the whole
    import (move, turn and scale the model through it) and its mesh objects (for bounds, materials, qa). The group
    is put on the floor (z=0), centred on x/y, and scaled so its height is `height` metres when given (generated
    and library models arrive at any scale: always set the real size). width: the same by its longest side seen from
    above, which is the number sellers usually give; tell them the height that follows from it."""
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    ops = {
        ".glb": lambda: bpy.ops.import_scene.gltf(filepath=path),
        ".gltf": lambda: bpy.ops.import_scene.gltf(filepath=path),
        ".fbx": lambda: bpy.ops.import_scene.fbx(filepath=path),
        ".obj": lambda: bpy.ops.wm.obj_import(filepath=path),
        ".stl": lambda: bpy.ops.wm.stl_import(filepath=path),
        ".ply": lambda: bpy.ops.wm.ply_import(filepath=path),
        ".usd": lambda: bpy.ops.wm.usd_import(filepath=path),
        ".usdz": lambda: bpy.ops.wm.usd_import(filepath=path),
        ".usdc": lambda: bpy.ops.wm.usd_import(filepath=path),
    }
    ops[ext]()
    new = [o for o in bpy.data.objects if o not in before]
    tops = [o for o in new if o.parent not in new]
    root = bpy.data.objects.new(name or os.path.splitext(os.path.basename(path))[0], None)
    (col or bpy.context.scene.collection).objects.link(root)
    for o in tops:
        o.parent = root
    meshes = [o for o in new if o.type == "MESH"]
    lo, hi, c, size = bounds(meshes)
    k = (height / size.z) if (height and size.z > 0) else 1.0
    if width and max(size.x, size.y) > 0:
        k = width / max(size.x, size.y)
    root.scale = (k, k, k)
    bpy.context.view_layer.update()
    lo, hi, c, size = bounds(meshes)
    root.location -= Vector((c.x, c.y, lo.z))
    if col:
        for o in new:
            link(o, col)
    return root, meshes


# ---------------------------------------------------------------------------------------------------------------
# Studio, lights, world


def backdrop(width=6.0, depth=6.0, height=4.0, radius=1.0, mat=None):
    """An infinite studio sweep (cyclorama): floor curving up into a wall, no horizon line."""
    import bmesh

    me = bpy.data.meshes.new("Backdrop")
    bm = bmesh.new()
    prof = []
    steps = 16
    # The camera looks along +Y: the floor starts in front (-Y) and the wall stands behind the subject (+Y).
    for i in range(steps + 1):  # floor from the front to the curve
        prof.append((-depth / 2 + (depth - radius) * i / steps, 0.0))
    for i in range(1, steps + 1):  # the curve
        a = math.pi / 2 * i / steps
        prof.append((depth / 2 - radius + radius * math.sin(a), radius - radius * math.cos(a)))
    for i in range(1, steps + 1):  # the wall
        prof.append((depth / 2, radius + (height - radius) * i / steps))
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))  # normals face up and toward the camera
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Backdrop", me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    assign(ob, mat or material("Backdrop", "plastic_matte", base=(0.8, 0.8, 0.8), rough=0.7))
    return ob


def kelvin(k):
    """RGB of a colour temperature (1000-12000 K), for lights: 2700 a lamp, 4000 neutral, 5600 daylight, 7500 shade."""
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    return tuple(max(0, min(255, v)) / 255 for v in (r, g, b))


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def area_light(name, location, target=(0, 0, 0), size=1.0, power=200, k=5600, shape="RECTANGLE", size_y=None, spread=180):
    """A soft box. Bigger = softer shadows; power in watts falls off with distance squared, so move lights with
    the scale of the scene. `spread` under 180 makes a grid (directional) softbox."""
    data = bpy.data.lights.new(name, "AREA")
    data.shape = shape
    data.size = size
    if size_y:
        data.size_y = size_y
    data.energy = power
    data.color = kelvin(k)
    try:
        data.spread = math.radians(spread)
    except AttributeError:
        pass
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    look_at(ob, target)
    return ob


def point_light(name, location, power=50, k=2700, radius=0.05):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = power
    data.color = kelvin(k)
    data.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    return ob


def studio_lights(subject_size=0.3, centre=(0, 0, 0.15), key=1.0, warm=False):
    """Product three-point: a big soft key 45 degrees front-left and above, a fill on the other side at about a
    quarter of the key, a rim behind to separate the shape from the backdrop. Sizes follow the subject and power
    follows distance squared, so the exposure stays the same at any scale (a 25 cm product: key about 30 W at 1 m, fill a sixth, rim near the key).
    `key` scales all three; change the ratio, not only the total, to change the mood."""
    s = max(subject_size, 0.05)
    c = Vector(centre)
    d = s * 4.0
    k = 4300 if warm else 5600
    w = key * d * d
    return [
        area_light("Key", c + Vector((-d * 0.7, -d * 0.7, d * 0.8)), c, size=s * 3, power=30 * w, k=k),
        area_light("Fill", c + Vector((d * 0.9, -d * 0.5, d * 0.3)), c, size=s * 4, power=5 * w, k=k),
        area_light("Rim", c + Vector((d * 0.2, d * 1.0, d * 0.9)), c, size=s * 1.5, power=25 * w, k=6500),
    ]


def world_colour(rgb=(0.05, 0.05, 0.05), strength=1.0):
    w = bpy.data.worlds.new("World")
    _nodes(w)
    bg = node(w.node_tree, "BACKGROUND")
    bg.inputs["Color"].default_value = (*rgb, 1)
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w
    return w


def world_hdri(path, strength=1.0, rotation_deg=0.0, visible=True, backdrop="#1a1a1a"):
    """Light the scene with an HDRI (.hdr/.exr). `visible=False` keeps its light and reflections but shows the
    camera a plain `backdrop` colour instead (the usual product setup): a Light Path 'Is Camera Ray' switch, which
    works in Cycles and EEVEE in every version (world ray visibility does not hide it from the camera in 5.x)."""
    w = bpy.data.worlds.new("World HDRI")
    nt = _nodes(w)
    bg = node(nt, "BACKGROUND")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path, check_existing=True)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = math.radians(rotation_deg)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    bg.inputs["Strength"].default_value = strength
    if visible:
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        col = srgb(backdrop) if isinstance(backdrop, str) else backdrop
        # the camera sees the backdrop colour at this strength: divide so it shows as the colour given
        mix.inputs["B"].default_value = (*[c / max(strength, 1e-3) for c in col], 1)
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Factor"])
        nt.links.new(env.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bpy.context.scene.world = w
    return w


def world_sky(sun_elevation_deg=35, sun_rotation_deg=0, strength=1.0):
    """A physical daylight sky (outdoors without an HDRI)."""
    w = bpy.data.worlds.new("World Sky")
    _nodes(w)
    nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
        try:
            sky.sky_type = t
            break
        except TypeError:
            continue
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = math.radians(sun_elevation_deg)
        sky.sun_rotation = math.radians(sun_rotation_deg)
    bg = node(nt, "BACKGROUND")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bpy.context.scene.world = w
    return w


# ---------------------------------------------------------------------------------------------------------------
# Camera


def camera(location=(0, -1, 0.3), target=(0, 0, 0.1), lens=85, sensor=36, fstop=None, focus=None, name="Camera"):
    """A camera aimed at a point. Product: 70-105 mm (little distortion); room: 24-35 mm; never under 20 mm unless
    the distortion is the idea. fstop with focus (an object or a distance) gives depth of field; f/2.8-5.6 at
    product scale softens the backdrop; f/8 keeps a whole product sharp. An object as `focus` focuses its surface
    nearest the camera (focus_front), not its origin."""
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.sensor_width = sensor
    data.clip_start = 0.01
    data.clip_end = 500
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    look_at(ob, target)
    if fstop:
        data.dof.use_dof = True
        data.dof.aperture_fstop = fstop
        if isinstance(focus, bpy.types.Object):
            ob["bm_focus"] = focus.name  # frame() and focus_front() keep focus on its front surface
            focus_front(ob, focus)
        elif focus is not None:
            data.dof.focus_distance = focus
        else:
            data.dof.focus_distance = (Vector(target) - Vector(location)).length
    bpy.context.scene.camera = ob
    return ob


def focus_front(cam, ob, depth=0.0):
    """Focus on the object's surface nearest the camera (plus `depth` metres into it), not its origin: an origin
    at the base centre puts the front of a product out of focus at f/4. Call after the camera is placed (again after
    it moves, or key focus_distance for a moving camera)."""
    import numpy as np

    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    m = np.array(cam.matrix_world.inverted() @ ob.matrix_world)
    pts = co @ m[:3, :3].T + m[:3, 3]
    z = -pts[:, 2]
    z = z[z > 0]
    d = float(z.min()) + depth if len(z) else (cam.location - ob.location).length
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = d
    return d


def frame(cam, objs, margin=1.3, direction=None, target=None, turning=False):
    """Move the camera along its view (or along `direction`) until the objects' outline fits the frame: the
    subject spans 1/margin of the frame's tighter side (margin 1.3: about 77%; 1.5 leaves room for text or a
    move). Fits width and height separately, so a tall 9:16 frame is filled too, and nothing is cut by an edge.
    turning=True fits the cylinder the objects sweep when they spin round Z (a turntable): a long box is framed
    at its widest angle, so no corner leaves the frame mid-turn. Spin round the objects' own centre."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    lo, hi, c, size = bounds(objs)
    aim = Vector(target) if target is not None else c
    d = (Vector(direction).normalized() if direction else (cam.location - aim).normalized())
    look_at(cam, aim)  # orient first (any distance), then read its axes
    cam.location = aim + d
    look_at(cam, aim)
    bpy.context.view_layer.update()
    rot = cam.matrix_world.to_3x3()
    right, up = rot.col[0].normalized(), rot.col[1].normalized()
    data = cam.data
    rx, ry = sc.render.resolution_x * sc.render.pixel_aspect_x, sc.render.resolution_y * sc.render.pixel_aspect_y
    big = 2 * math.atan(data.sensor_width / (2 * data.lens))  # AUTO sensor fit: the sensor spans the longer side
    tb = math.tan(big / 2)
    tx, ty = (tb, tb * ry / rx) if rx >= ry else (tb * rx / ry, tb)
    tx, ty = tx / margin, ty / margin
    pts = [o.matrix_world @ Vector(k) for o in objs if o.type in {"MESH", "CURVE", "FONT", "META", "SURFACE"} for k in o.bound_box]
    if turning:
        rad = max(math.hypot(p.x - c.x, p.y - c.y) for p in pts)
        pts = [Vector((c.x + rad * math.cos(a), c.y + rad * math.sin(a), z))
               for a in (i * math.pi / 16 for i in range(32)) for z in (lo.z, hi.z)]
    dist = 0.0
    for p in pts:
        v = p - aim
        along = v.dot(d)  # towards the camera
        dist = max(dist, along + abs(v.dot(right)) / tx, along + abs(v.dot(up)) / ty)
    cam.location = aim + d * dist
    look_at(cam, aim)
    if data.dof.use_dof and (cam.get("bm_focus") or "") in bpy.data.objects:
        focus_front(cam, bpy.data.objects[cam["bm_focus"]])
    elif data.dof.use_dof and not data.dof.focus_object:
        data.dof.focus_distance = dist
    return cam


# ---------------------------------------------------------------------------------------------------------------
# Animation


def fcurves(ob):
    """Every F-curve of an object's action, in the old flat layout and the layered actions of 4.4+."""
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    try:
        out += list(act.fcurves)
    except Exception:
        pass
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
    except AttributeError:
        pass
    return out


def ease(ob, interpolation="BEZIER", easing="AUTO", handle="AUTO_CLAMPED"):
    """Set every key: LINEAR for loops and turntables (constant speed, no stop), BEZIER with ease in/out for moves
    that start and stop like a real camera operator."""
    for fc in fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = interpolation
            kp.easing = easing
            kp.handle_left_type = kp.handle_right_type = handle


def key(ob, frame, **values):
    """key(ob, 1, location=(0,0,0), rotation_euler=(0,0,0), scale=(1,1,1))"""
    for prop, val in values.items():
        setattr(ob, prop, val)
        ob.keyframe_insert(prop, frame=frame)


def turntable(ob, frames=120, turns=1.0, start=1, axis=2):
    """Spin an object (or an empty parent) `turns` times at constant speed; the last frame matches the first for
    a seamless loop (frame_end = start + frames - 1)."""
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = start, start + frames - 1
    r = list(ob.rotation_euler)
    key(ob, start, rotation_euler=tuple(r))
    r[axis] += 2 * math.pi * turns
    key(ob, start + frames, rotation_euler=tuple(r))
    ease(ob, "LINEAR")
    return ob


def wave(ob, prop, index, amount, frames, start=1, cycles=1, phase=0.0):
    """A loop-safe sway: adds amount * sin() to one channel (prop "location" / "rotation_euler", index 0-2) over
    `frames`, keyed every frame, `cycles` whole waves per loop, so the last frame flows into the first. For a
    seamless product loop: the camera rising and falling a few centimetres (wave(cam, "location", 2, 0.03, n)),
    or a key light on an empty pivot sweeping across the product (wave(pivot, "rotation_euler", 2, 0.5, n)).
    Use it on a channel nothing else keys; parent to an empty to combine it with another move."""
    base = getattr(ob, prop)[index]
    for k in range(frames + 1):
        v = list(getattr(ob, prop))
        v[index] = base + amount * math.sin(2 * math.pi * cycles * k / frames + phase)
        setattr(ob, prop, v)
        ob.keyframe_insert(prop, index=index, frame=start + k)
    for fc in fcurves(ob):
        if fc.data_path == prop and fc.array_index == index:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return ob


def orbit_camera(cam, target=(0, 0, 0), radius=1.0, height=0.3, frames=120, degrees=360, start=1):
    """A camera orbit around a point, as an empty parent turning: the camera keeps its lens and aim."""
    piv = bpy.data.objects.new("Orbit", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = target
    cam.parent = piv
    cam.location = (0, -radius, height)
    look_at(cam, Vector(target) - piv.location + Vector((0, 0, 0)))
    con = cam.constraints.new("TRACK_TO")
    con.target = piv
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = start, start + frames - 1
    key(piv, start, rotation_euler=(0, 0, 0))
    key(piv, start + frames, rotation_euler=(0, 0, math.radians(degrees)))
    ease(piv, "LINEAR")
    return piv


# ---------------------------------------------------------------------------------------------------------------
# Passes for AI models (no compositor: material swaps)


def _emit_material(name, build):
    m = bpy.data.materials.new(name)
    _nodes(m)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    build(nt, em)
    return m


def _swap(objs, mat):
    saved = {}
    for o in objs:
        if o.type != "MESH":
            continue
        saved[o.name] = [s.material for s in o.material_slots]
        if not o.material_slots:
            o.data.materials.append(mat)
            saved[o.name] = None
        for s in o.material_slots:
            s.link = "OBJECT" if False else s.link
            s.material = mat
    return saved


def _restore(saved):
    for name, mats in saved.items():
        o = bpy.data.objects[name]
        if mats is None:
            o.data.materials.clear()
            continue
        for s, m in zip(o.material_slots, mats):
            s.material = m


class _Pass:
    """Context manager: swap every mesh's materials (and the world, lights and colour view) for a data pass,
    restore afterwards."""

    def __init__(self, mat, world_rgb=(0, 0, 0), view="Standard", lights_off=True, keep_lights=False):
        self.mat, self.world_rgb, self.view, self.lights_off = mat, world_rgb, view, lights_off and not keep_lights

    def __enter__(self):
        sc = bpy.context.scene
        self.saved = _swap(list(sc.objects), self.mat)
        self.world = sc.world
        self.vs = (sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure)
        world_colour(self.world_rgb, 1.0)
        sc.view_settings.view_transform = self.view
        sc.view_settings.exposure = 0
        self.hidden = []
        if self.lights_off:
            for o in sc.objects:
                if o.type == "LIGHT" and not o.hide_render:
                    o.hide_render = True
                    self.hidden.append(o)
        self.dof = None
        if sc.camera and sc.camera.data.dof.use_dof:
            self.dof = True
            sc.camera.data.dof.use_dof = False
        return self

    def __exit__(self, *a):
        sc = bpy.context.scene
        _restore(self.saved)
        tmp = sc.world
        sc.world = self.world
        bpy.data.worlds.remove(tmp)
        sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = self.vs
        for o in self.hidden:
            o.hide_render = False
        if self.dof:
            sc.camera.data.dof.use_dof = True


def clay_pass():
    """Plain grey clay under the scene's own lights: shapes and light only, the cleanest control for a video or
    picture model that must keep form and camera but invent the materials."""
    m = material("Clay pass", "clay")
    return _Pass(m, world_rgb=(0.05, 0.05, 0.05), view="AgX", lights_off=False)


def depth_pass(near, far, inverse=True):
    """Depth as grey, near = white, far = black, over ONE fixed range (metres from the camera) for the whole clip so
    values never pump between frames. inverse=True (default) spreads the grey like depth-estimation models do
    (1/distance: detail near the camera, the far end compressed); inverse=False is linear distance. A big shape
    that exists only as depth gets invented by the model: pull `far` in to send what does not matter to black."""

    def build(nt, em):
        cam = nt.nodes.new("ShaderNodeCameraData")
        sock = cam.outputs.get("View Distance") or cam.outputs["View Z Depth"]
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        if inverse:
            div = nt.nodes.new("ShaderNodeMath")
            div.operation = "DIVIDE"
            div.inputs[0].default_value = 1.0
            nt.links.new(sock, div.inputs[1])
            mr.inputs["From Min"].default_value = 1.0 / far
            mr.inputs["From Max"].default_value = 1.0 / near
            mr.inputs["To Min"].default_value = 0.0
            mr.inputs["To Max"].default_value = 1.0
            nt.links.new(div.outputs["Value"], mr.inputs["Value"])
        else:
            mr.inputs["From Min"].default_value = near
            mr.inputs["From Max"].default_value = far
            mr.inputs["To Min"].default_value = 1.0
            mr.inputs["To Max"].default_value = 0.0
            nt.links.new(sock, mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], em.inputs["Color"])

    return _Pass(_emit_material("Depth pass", build))


def normal_pass():
    """Camera-space normals as colour (the usual normal-map control: x red, y green, z blue, mapped 0-1)."""

    def build(nt, em):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        vt = nt.nodes.new("ShaderNodeVectorTransform")
        vt.vector_type = "NORMAL"
        vt.convert_from, vt.convert_to = "WORLD", "CAMERA"
        mul = nt.nodes.new("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY_ADD"
        mul.inputs[1].default_value = (0.5, 0.5, -0.5)
        mul.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
        nt.links.new(vt.outputs["Vector"], mul.inputs[0])
        nt.links.new(mul.outputs["Vector"], em.inputs["Color"])

    return _Pass(_emit_material("Normal pass", build), world_rgb=(0.5, 0.5, 1.0))


class mask_pass:
    """White for the given objects, black for everything else (a matte for inpainting or compositing)."""

    def __init__(self, objs):
        self.objs = objs

    def __enter__(self):
        white = _emit_material("Mask white", lambda nt, em: em.inputs["Color"].__setattr__("default_value", (1, 1, 1, 1)))
        black = _emit_material("Mask black", lambda nt, em: em.inputs["Color"].__setattr__("default_value", (0, 0, 0, 1)))
        sc = bpy.context.scene
        self.inner = _Pass(black)
        self.inner.__enter__()
        self.saved2 = _swap(self.objs, white)
        return self

    def __exit__(self, *a):
        _restore(self.saved2)
        self.inner.__exit__(*a)


def depth_range(cam, objs, pad=0.05):
    """near/far (metres) that cover the objects from this camera, for depth_pass. For a moving camera, call it on
    the frames that matter and take the min near / max far."""
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    zs = []
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            p = inv @ (o.matrix_world @ Vector(c))
            zs.append(-p.z)
    zs = [z for z in zs if z > 0] or [0.1, 10]
    near, far = min(zs), max(zs)
    span = far - near
    return max(0.01, near - span * pad), far + span * pad


# ---------------------------------------------------------------------------------------------------------------
# Post: Blender's own Essentials compositor groups (5.2+)


def essentials_group(name, kind="compositing"):
    """Append a node group that ships with Blender (5.2+ Essentials): compositing 'Film Grain', 'Vignette',
    'Sensor Noise', 'Split Toning', 'Tune Image'; geometry 'Scatter on Surface', 'Randomize Transforms'. Returns the
    group or None when this Blender has no such file."""
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ver = "%d.%d" % bpy.app.version[:2]
    path = os.path.join(os.path.dirname(bpy.app.binary_path), ver, "datafiles", "assets", "nodes",
                        f"{kind}_nodes_essentials.blend")
    if not os.path.exists(path):
        return None
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        if name not in src.node_groups:
            return None
        dst.node_groups = [name]
    return bpy.data.node_groups.get(name)


def post(grain=0.0, vignette=0.0):
    """The last few percent, in the compositor: film grain 0.04-0.08 (visible only at full size; 0.15+ reads as
    noise and washes the picture out) and a vignette 0.4-0.6 (draws the eye to the centre). Measured by eye on a
    product still in 5.2. Grain is animated, as it must be on a clip. Uses the
    Essentials groups on 5.2+; on older versions it leaves the image untouched and returns False. Never add chromatic
    aberration or lens distortion to a product."""
    sc = bpy.context.scene
    if not hasattr(sc, "compositing_node_group"):
        return False
    groups = [(n, v) for n, v in (("Film Grain", grain), ("Vignette", vignette)) if v > 0]
    if not groups:
        return False
    tree = bpy.data.node_groups.new("Post", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = tree.nodes.new("CompositorNodeRLayers")
    out = tree.nodes.new("NodeGroupOutput")
    last = rl.outputs["Image"]
    used = []
    for name, amount in groups:
        g = essentials_group(name)
        if g is None:
            continue
        n = tree.nodes.new("CompositorNodeGroup")
        n.node_tree = g
        tree.links.new(last, n.inputs[0])
        for sock in n.inputs[1:]:
            if sock.type in {"VALUE", "INT"} and sock.name.lower() in {"strength", "amount", "factor", "intensity", "fac"}:
                sock.default_value = amount
                break
        if "Animated" in n.inputs:
            n.inputs["Animated"].default_value = True  # grain must move on a clip, or it reads as dirt on the lens
        last = n.outputs[0]
        used.append(name)
    tree.links.new(last, out.inputs[0])
    sc.compositing_node_group = tree
    sc.render.use_compositing = True
    return used


# ---------------------------------------------------------------------------------------------------------------
# Previs (grey-box blocking for AI video), camera paths, handheld, light linking

BLOCK_COLOURS = {"red": "#d64541", "blue": "#3b7dd8", "green": "#3fae5a", "yellow": "#e8c547", "purple": "#8e5bd0",
                 "orange": "#e8833a", "teal": "#2fb3b3", "pink": "#e06fa7", "white": "#e8e8e8", "black": "#141414"}


def blockout(assignments):
    """Flat, distinct colours for a grey-box previs: {object: "red", ...}. Name the colours in the video prompt
    ("the red box is the woman, the blue cylinder is the can") so the model keeps who is where across cuts. Leave
    liquids, smoke and faces out (or black): the model fills them. Returns the colour map for the prompt."""
    out = {}
    for ob, colour in assignments.items():
        m = bpy.data.materials.get("Block " + colour) or material("Block " + colour, "plastic_matte", base=BLOCK_COLOURS.get(colour, colour), rough=0.9)
        assign(ob, m)
        out.setdefault(colour, []).append(ob.name)
    return out  # {colour: [object names]}: one line per colour in the prompt


def playblast(folder, start=None, end=None, percent=50, engine="WORKBENCH"):
    """A fast reference clip of the blocking (seconds per shot, not minutes): Workbench flat colours with a little
    cavity and shadow, or EEVEE. Encode it with encode.py and give it to the video model as the structure clip."""
    sc = bpy.context.scene
    saved = (sc.render.engine, sc.render.resolution_percentage, sc.view_settings.view_transform)
    if engine == "WORKBENCH":
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"
        sh.color_type = "MATERIAL"
        sh.show_shadows = True
        sh.show_cavity = True
        sc.view_settings.view_transform = "Standard"
    else:
        eevee(16)
    sc.render.resolution_percentage = percent
    try:
        render_frames(folder, start, end)
    finally:
        sc.render.engine, sc.render.resolution_percentage, sc.view_settings.view_transform = saved
    return folder


def camera_path(cam, points, target, frames, start=1, ease_ends=True, offset=(0, 0, 0), set_range=False):
    """Put the camera on an editable path (a bezier through `points`) that it travels over `frames`, always aimed
    at `target` (an object or a point). A path can be tweaked by moving one point, with no re-keying. `offset` moves
    the aim slightly beside the target (a camera that aims exactly at the subject's centre reads robotic).
    ease_ends: slow start and stop; for a speed ramp, key the path's offset by hand (see motion.md)."""
    cu = bpy.data.curves.new(cam.name + " path", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, co in zip(sp.bezier_points, points):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    path = bpy.data.objects.new(cam.name + " path", cu)
    bpy.context.scene.collection.objects.link(path)
    cam.location = (0, 0, 0)
    cam.constraints.clear()
    fp = cam.constraints.new("FOLLOW_PATH")
    fp.target = path
    fp.use_fixed_location = True
    fp.offset_factor = 0.0
    fp.keyframe_insert("offset_factor", frame=start)
    fp.offset_factor = 1.0
    fp.keyframe_insert("offset_factor", frame=start + frames - 1)
    aim = target if isinstance(target, bpy.types.Object) else None
    if aim is None or any(offset):
        e = bpy.data.objects.new(cam.name + " aim", None)
        bpy.context.scene.collection.objects.link(e)
        e.location = (Vector(target) if aim is None else Vector((0, 0, 0))) + Vector(offset)
        if aim is not None:
            e.parent = aim
        aim = e
    tt = cam.constraints.new("TRACK_TO")
    tt.target = aim
    tt.track_axis, tt.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for fc in fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER" if ease_ends else "LINEAR"
    if set_range:  # for a single shot; with several, cuts() sets the range
        sc = bpy.context.scene
        sc.frame_start, sc.frame_end = start, start + frames - 1
    return path


def cuts(shots, end=None, movers=()):
    """Hard cuts between cameras: shots = [(camera, first_frame), ...] in order. Binds each camera to a timeline
    marker (the way Blender switches the active camera during a render) and sets the scene range from the first
    shot to `end`. Build each camera's move with camera_path(start=its first frame). movers: animated objects that jump
    to a new place at a cut; without it motion blur smears the jump into a double exposure on the first frame of the
    shot. Call it after they are keyed. The shutter opens on the frame, so no frame samples back across a cut."""
    sc = bpy.context.scene
    for m in [m for m in sc.timeline_markers if m.name.startswith("cut ")]:
        sc.timeline_markers.remove(m)
    for cam, f in shots:
        mk = sc.timeline_markers.new(f"cut {cam.name}", frame=f)
        mk.camera = cam
    sc.camera = shots[0][0]
    sc.frame_start = shots[0][1]
    if end:
        sc.frame_end = end
    sc.render.motion_blur_position = "START"
    for ob in movers:
        for fc in fcurves(ob):
            for _cam, f in shots[1:]:
                v1, v2 = fc.evaluate(f - 1), fc.evaluate(f - 2)
                new = fc.evaluate(f)
                fc.keyframe_points.insert(f, new).interpolation = "LINEAR"
                fc.keyframe_points.insert(f - 1, v1).interpolation = "LINEAR"
                fc.keyframe_points.insert(f - 0.01, v1 + (v1 - v2) * 0.99).interpolation = "CONSTANT"
            fc.update()
    return [(cam.name, f) for cam, f in shots]


def in_frame(objs, frames=None, margin=0.0):
    """Which objects leave the camera's frame, and on which frames (any part of their box outside the picture;
    `margin` is a share of the frame kept clear). Run it on every frame of a move before rendering: a handle or a
    prop cut by the edge mid-move is what a viewer notices first. Follows camera cuts made with cuts()."""
    from bpy_extras.object_utils import world_to_camera_view

    sc = bpy.context.scene
    frames = frames or range(sc.frame_start, sc.frame_end + 1)
    geo = {"MESH", "CURVE", "FONT", "META", "SURFACE"}
    items = []  # an empty (an imported model's root) is judged by its meshes, under its own name
    for o in objs:
        parts = [o] if o.type in geo else [c for c in o.children_recursive if c.type in geo]
        items += [(o.name, p) for p in parts]
    out = {}
    for f in frames:
        sc.frame_set(f)
        cam = sc.camera
        for name, o in items:
            pts = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
            front = [p for p in pts if p.z > 0]
            if front and any(p.x < margin or p.x > 1 - margin or p.y < margin or p.y > 1 - margin for p in front):
                if f not in out.setdefault(name, []):
                    out[name].append(f)
    return out  # {} means everything stays inside the frame


def drop(ob, start, height, slow=1.0, bounces=2, restitution=0.35):
    """A ballistic fall onto the object's current spot from `height` metres above, starting at frame `start`, timed
    by real gravity: at real speed a 20 cm drop lasts only about 6 frames at 30 fps, so slow=0.25 gives a 4x slow
    motion rendered at its true time step (never interpolate afterwards). Each bounce keeps `restitution` of its
    speed (0.3-0.5 fruit, 0.6 a ball). Keys every frame. Returns the frame where it comes to rest."""
    fps = bpy.context.scene.render.fps
    g = 9.81
    rest = ob.location.copy()
    phases = [("fall", height)]
    v = math.sqrt(2 * g * height)
    for _ in range(bounces):
        v *= restitution
        phases.append(("bounce", v))
    frame = start
    for kind, val in phases:
        if kind == "fall":
            dur = math.sqrt(2 * val / g)
            pos = lambda tt, h0=val: h0 - 0.5 * g * tt * tt
        else:
            dur = 2 * val / g
            pos = lambda tt, v0=val: v0 * tt - 0.5 * g * tt * tt
        n = max(1, round(dur * fps / slow))
        for k in range(n + 1):
            ob.location = rest + Vector((0, 0, max(0.0, pos(dur * k / n))))
            ob.keyframe_insert("location", frame=frame + k)
        frame += n
    ease(ob, "LINEAR")
    return frame


def wrap_label(ob, image_path, z0, height, body=None, turns=1.0, rotation_deg=0.0, label_rough=0.3):
    """Print a label image round a can, bottle or jar (an object turned round Z): the image wraps `turns` times
    round the body, from height z0 for `height` metres (object space); above and below it the body material shows
    (default brushed aluminium). Needs no UVs. Make the label image as wide as the circumference allows
    (aspect = 2*pi*radius / height)."""
    base = body or material(ob.name + " body", "metal_brushed")
    m = base.copy()
    m.name = ob.name + " label"
    nt = m.node_tree
    bsdf = node(nt, "BSDF_PRINCIPLED")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    at = nt.nodes.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    u = nt.nodes.new("ShaderNodeMath")
    u.operation = "MULTIPLY_ADD"
    u.inputs[1].default_value = turns / (2 * math.pi)
    u.inputs[2].default_value = 0.75 + rotation_deg / 360.0  # the label's centre faces -Y (towards a default camera)
    nt.links.new(at.outputs[0], u.inputs[0])
    v = nt.nodes.new("ShaderNodeMapRange")
    v.inputs["From Min"].default_value = z0
    v.inputs["From Max"].default_value = z0 + height
    v.clamp = False
    nt.links.new(sep.outputs["Z"], v.inputs["Value"])
    uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u.outputs[0], uv.inputs["X"])
    nt.links.new(v.outputs["Result"], uv.inputs["Y"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path, check_existing=True)
    tex.extension = "REPEAT"  # wraps round the back; the band mask keeps it off the top and bottom
    nt.links.new(uv.outputs[0], tex.inputs["Vector"])
    lo = nt.nodes.new("ShaderNodeMath")
    lo.operation = "GREATER_THAN"
    lo.inputs[1].default_value = 0.0
    hi = nt.nodes.new("ShaderNodeMath")
    hi.operation = "LESS_THAN"
    hi.inputs[1].default_value = 1.0
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "MULTIPLY"
    nt.links.new(v.outputs["Result"], lo.inputs[0])
    nt.links.new(v.outputs["Result"], hi.inputs[0])
    nt.links.new(lo.outputs[0], band.inputs[0])
    nt.links.new(hi.outputs[0], band.inputs[1])
    label = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(tex.outputs["Color"], label.inputs["Base Color"])
    label.inputs["Roughness"].default_value = label_rough
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(band.outputs[0], mix.inputs[0])
    nt.links.new(bsdf.outputs[0], mix.inputs[1])
    nt.links.new(label.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], node(nt, "OUTPUT_MATERIAL").inputs["Surface"])
    assign(ob, m)
    return m


def handheld(cam, amount=0.3, speed=1.0):
    """Subtle handheld sway: noise on the camera's rotation (degrees-scale `amount`, 0.2-0.5 reads as a person,
    over 1 looks shaky). Needs at least one rotation key or a constraint-free camera; works with paths too."""
    if not cam.animation_data or not any(fc.data_path == "rotation_euler" for fc in fcurves(cam)):
        cam.keyframe_insert("rotation_euler", frame=bpy.context.scene.frame_start)
    for fc in fcurves(cam):
        if fc.data_path == "rotation_euler":
            n = fc.modifiers.new("NOISE")
            n.scale = 40 / max(speed, 0.01)
            n.strength = math.radians(amount)
            n.phase = fc.array_index * 13.7
    return cam


def light_link(light, only=None, exclude=None):
    """Light only some objects (`only`) or everything but some (`exclude`): a rim that must not hit the backdrop,
    a strong key that washes out a glossy floor. Cycles and EEVEE, 4.0+."""
    ll = light.light_linking
    if only:
        col = collection(light.name + " receivers")
        for o in only:
            if o.name not in col.objects:
                col.objects.link(o)
        ll.receiver_collection = col
    if exclude:
        col = collection(light.name + " excluded")
        for o in exclude:
            if o.name not in col.objects:
                col.objects.link(o)
        ll.receiver_collection = col
        for item in col.collection_objects:
            item.light_linking.link_state = "EXCLUDE"
    return light


# ---------------------------------------------------------------------------------------------------------------
# QA gate (numbers before "done")


def _inside_out(me, weld=False):
    """(closed parts, open parts) whose faces look inwards, and how many loose parts there are. Each part by itself: in one object of a thousand
    timbers the volume of the whole says nothing. A closed part inside another closed one is a hollow, and right that way."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    nv, nl = len(me.vertices), len(me.loops)
    if not nl:
        return 0, 0, 0
    P = np.empty(nv * 3)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    LV, first, many = np.empty(nl, int), np.empty(len(me.polygons), int), np.empty(len(me.polygons), int)
    me.loops.foreach_get("vertex_index", LV)
    me.polygons.foreach_get("loop_start", first)
    me.polygons.foreach_get("loop_total", many)
    same = np.arange(nv)
    if weld:                                                                             # a file read back has its points split at every seam
        same = np.unique(np.round(P / max(np.ptp(P, axis=0).max(), 1e-9) * 1e6).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)
    nxt = np.arange(nl) + 1
    nxt[first + many - 1] = first
    a, c = same[LV], same[LV[nxt]]
    lab = np.arange(nv)
    while True:                                                                          # the smallest number spreads through each part
        low = np.minimum(lab[a], lab[c])
        new = lab.copy()
        np.minimum.at(new, a, low)
        np.minimum.at(new, c, low)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    key, times = np.unique(np.sort(np.c_[a, c], 1), axis=0, return_counts=True)
    name, part = np.unique(lab[a], return_inverse=True)
    k = len(name)
    is_open = np.zeros(k, bool)
    is_open[np.searchsorted(name, lab[key[times == 1][:, 0]])] = True
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("loops", T)
    T = T.reshape(-1, 3)
    of = part[T[:, 0]]
    mid = np.stack([np.bincount(part, P[LV, i], k) for i in range(3)], 1) / np.bincount(part, minlength=k)[:, None]
    q = P[LV[T]] - mid[of][:, None]
    vol = np.bincount(of, (q[:, 0] * np.cross(q[:, 1], q[:, 2])).sum(1) / 6, k)
    area = np.bincount(of, np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) / 2, k)
    bad = vol < -.004 * area ** 1.5                                                      # a flat or nearly flat sheet has no inside
    shut, solid = 0, None
    for i in np.flatnonzero(bad & ~is_open):
        if solid is None:
            lo_, hi_ = np.full((k, 3), np.inf), np.full((k, 3), -np.inf)
            np.minimum.at(lo_, part, P[LV])
            np.maximum.at(hi_, part, P[LV])
            solid = True
        p, hollow = P[LV[T[of == i][0, 0]]], False
        for j in np.flatnonzero(~is_open & ~bad & (lo_ < lo_[i]).all(1) & (hi_ > hi_[i]).all(1)):
            tri = P[LV[T[of == j]]]
            tree = BVHTree.FromPolygons([Vector(x) for x in tri.reshape(-1, 3)], [(3 * n, 3 * n + 1, 3 * n + 2) for n in range(len(tri))])
            at, ray, hits = Vector(p), Vector((.5377, .2113, .8163)), 0
            while hits < 1000:
                h = tree.ray_cast(at, ray)[0]
                if h is None:
                    break
                hits, at = hits + 1, h + ray * 1e-5 * float((hi_[j] - lo_[j]).max())
            hollow |= hits % 2 == 1
        shut += not hollow
    return int(shut), int((bad & is_open).sum()), k


def qa(objs, floor_z=0.0, tol=0.002, round_trip=False, hangs=False):
    """Checks a delivered or imported model in numbers: on the floor or floating, unapplied or negative scale,
    open or non-manifold edges, inside-out parts (each loose part by itself), empty material slots, data maps tagged as colour, missing
    texture files, triangle count. Returns {"pass": bool, "errors": [...], "warnings": [...], "stats": {...}}.
    Fix every error, explain every accepted warning, then look at it. round_trip=True for a file read back from
    GLB or FBX: those split vertices at every UV and normal seam, so open edges are counted, not warned about;
    judge watertightness on the source mesh. hangs=True: it is held from above or on a wall, so it is not asked to stand on the floor;
    look yourself that whatever holds it is there and touches it."""
    import bmesh

    errors, warns, stats = [], [], {"tris": 0, "objects": 0}
    meshes = [o for o in objs if o.type == "MESH"]
    lo, hi, c, size = bounds(meshes)
    stats["size_m"] = [round(v, 4) for v in size]
    dg = bpy.context.evaluated_depsgraph_get()
    low = math.inf  # from the real vertices: the box of a tilted object reaches lower than the object
    for o in meshes:
        stats["objects"] += 1
        if any(abs(v - 1) > 1e-4 for v in o.scale):
            warns.append(f"{o.name}: scale {tuple(round(v, 3) for v in o.scale)} not applied (apply before export, bevel, physics)")
        if any(v < 0 for v in o.scale):
            errors.append(f"{o.name}: negative scale flips normals on export")
        me = o.evaluated_get(dg).to_mesh()
        b = bmesh.new()
        b.from_mesh(me)
        low = min([low] + [(o.matrix_world @ v.co).z for v in b.verts])
        stats["tris"] += sum(len(f.verts) - 2 for f in b.faces)
        nm = sum(1 for e in b.edges if not e.is_manifold and not e.is_boundary)
        open_ = sum(1 for e in b.edges if e.is_boundary)
        if nm:
            warns.append(f"{o.name}: {nm} non-manifold edges")
        if open_ and round_trip:
            stats.setdefault("seam_splits", 0)
            stats["seam_splits"] += open_  # an imported GLB/FBX splits vertices at UV and normal seams
        elif open_:
            warns.append(f"{o.name}: {open_} open (boundary) edges: fine for a shell, not for printing or glass")
        shut, ajar, parts = _inside_out(me, weld=round_trip)
        if shut:
            errors.append(f"{o.name}: {shut} of {parts} loose parts inside out (normals point in): looks right in Blender, hollow in a browser, an engine or a printer")
        if ajar:
            warns.append(f"{o.name}: {ajar} of {parts} loose parts are open and seem inside out: right for a room seen from within, wrong for a thing seen from outside")
        b.free()
        o.evaluated_get(dg).to_mesh_clear()
        for i, slot in enumerate(o.material_slots):
            if slot.material is None:
                errors.append(f"{o.name}: material slot {i} empty (renders grey or magenta)")
                continue
            nt = slot.material.node_tree
            if not nt:
                continue
            for n in nt.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img = n.image
                    if img.source == "FILE" and not img.packed_file and not os.path.exists(bpy.path.abspath(img.filepath)):
                        errors.append(f"{slot.material.name}: missing texture {img.filepath}")
                    feeds = {l.to_socket.name for l in nt.links if l.from_node == n}
                    data_in = feeds & {"Roughness", "Metallic", "Normal", "Color"} and any(
                        l.to_node.type in {"NORMAL_MAP", "BUMP", "DISPLACEMENT"} or l.to_socket.name in {"Roughness", "Metallic"}
                        for l in nt.links if l.from_node == n)
                    if data_in and img.colorspace_settings.name not in {"Non-Color", "Raw", "Linear Rec.709", "Generic Data"}:
                        errors.append(f"{slot.material.name}: {img.name} feeds a data input but is tagged {img.colorspace_settings.name}")
    if not hangs and low < math.inf and abs(low - floor_z) > tol:
        (errors if low > floor_z else warns).append(f"lowest point at z={low:.4f}, floor at {floor_z}: "
                                                    + ("floats" if low > floor_z else "sinks into the floor"))
    return {"pass": not errors, "errors": errors, "warnings": warns, "stats": stats}


def count(objs):
    """{"faces", "tris", "parts"} of these objects with their modifiers: take it before a clean-up, a join or an export and again after, and ask of the file read back the same (`check_glb.py --parts N`).
    A repair tool may take faces away without a word: Mesh.validate() drops every face that names one point twice, prints nothing and only returns True."""
    dg, out = bpy.context.evaluated_depsgraph_get(), {"faces": 0, "tris": 0, "parts": 0}
    for o in objs:
        if o.type == "MESH":
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles()
            out["faces"] += len(me.polygons)
            out["tris"] += len(me.loop_triangles)
            out["parts"] += _inside_out(me, weld=True)[2]
            o.evaluated_get(dg).to_mesh_clear()
    return out


def _flat_picture(path, mat):
    """The scene in one flat material, one clean sample per pixel, everything as it was afterwards. Returns the picture (height, width, 4), sRGB 0 to 1, top row first."""
    import numpy as np

    sc = bpy.context.scene
    keep = (sc.render.engine, sc.render.filter_size, sc.render.use_motion_blur, sc.render.film_transparent)
    sc.render.engine, sc.render.use_motion_blur = "CYCLES", False
    cy = {k: getattr(sc.cycles, k) for k in ("samples", "use_denoising", "use_adaptive_sampling", "pixel_filter_type", "filter_width", "max_bounces")}
    for k, v in dict(samples=1, use_denoising=False, use_adaptive_sampling=False, pixel_filter_type="BOX", filter_width=.01, max_bounces=0).items():
        setattr(sc.cycles, k, v)
    try:
        with _Pass(mat):
            render_still(path)
    finally:
        for k, v in cy.items():
            setattr(sc.cycles, k, v)
        sc.render.engine, sc.render.filter_size, sc.render.use_motion_blur, sc.render.film_transparent = keep
    img = bpy.data.images.load(path, check_existing=False)
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(img.size[1], img.size[0], 4)[::-1].copy()
    bpy.data.images.remove(img)
    return px


def back_faces(path):
    """The picture as a browser, a game engine or a printer sees the model: fronts grey, the back of every face glowing red. Blender draws both sides and hides this fault. Any red on a thing seen from
    outside is a hole for them: turn those faces, or give a sheet its real thickness. Uses the scene's camera; look from several sides. Returns the share of the model's pixels that are red."""

    def build(nt, em):
        g, lw, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value, mx.inputs[7].default_value = (.45, .45, .45, 1), (.08, .08, .08, 1)
        nt.links.new(lw.outputs["Facing"], mx.inputs[0])
        rd = nt.nodes.new("ShaderNodeMix")
        rd.data_type = "RGBA"
        nt.links.new(g.outputs["Backfacing"], rd.inputs[0])
        nt.links.new(mx.outputs[2], rd.inputs[6])
        rd.inputs[7].default_value = (1, 0, 0, 1)
        nt.links.new(rd.outputs[2], em.inputs["Color"])

    m = _emit_material("Back faces", build)
    px = _flat_picture(path, m)
    bpy.data.materials.remove(m)
    red, grey = ((px[..., 0] > .8) & (px[..., 1] < .2)).sum(), (px[..., 1] > .2).sum()
    return round(float(red / max(1, red + grey)), 4)


def part_masks(objs, path):
    """Which pixels of the scene's camera show which object: {name: mask (height, width)}, for `proof.alike` and `proof.materials`. At most 200 objects; whatever else is in the scene hides them as in the picture. Writes the
    coloured map to path, to look at."""
    import numpy as np

    lv = (.0, .2, .4, .6, .8, 1.)
    codes = [(r, g, b) for r in lv for g in lv for b in lv][1:]
    if len(objs) > len(codes):
        raise ValueError(f"part_masks: {len(objs)} objects, at most {len(codes)}: give the neighbours you want to compare")
    lin = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in lv]
    keep = {o.name: tuple(o.color) for o in bpy.context.scene.objects}
    for o in bpy.context.scene.objects:
        o.color = (0, 0, 0, 1)
    step = max(1, len(codes) // max(1, len(objs)))
    for o, c in zip(objs, codes[::step]):
        o.color = (*(lin[lv.index(v)] for v in c), 1)
    m = _emit_material("Which part", lambda nt, em: nt.links.new(nt.nodes.new("ShaderNodeObjectInfo").outputs["Color"], em.inputs["Color"]))
    px = _flat_picture(path, m)
    bpy.data.materials.remove(m)
    for n, c in keep.items():
        bpy.data.objects[n].color = c
    return {o.name: (np.abs(px[..., :3] - np.array(c)) < .06).all(-1) for o, c in zip(objs, codes[::step])}


# ---------------------------------------------------------------------------------------------------------------
# Checking what came out


def check(path, data=False):
    """Numbers to read beside your own look at the picture: mean brightness, share of near-black and clipped
    pixels. A render with mean < 0.05 is black (no light, wrong camera, all hidden); clipped > 2% on a product
    means blown highlights. Under a second at 1080x1920 (numpy). `cast` is measured on the whole picture: a warm
    product (wood, copper) fills it with warm pixels by itself, so judge a cast on the backdrop and the whites."""
    import numpy as np

    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(-1, 4)
    lum = 0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]
    mean, black, clip = float(lum.mean()), float((lum < 0.02).mean()), float((lum > 0.98).mean())
    if data:  # depth, normal, mask: only an empty picture is wrong
        verdict = "empty" if (black > 0.995 or clip > 0.995) else "ok"
    else:
        verdict = "black" if mean < 0.05 else ("blown" if clip > 0.02 else ("dark" if mean < 0.12 else "ok"))
    r, g, b = (float(px[:, i].mean()) for i in range(3))
    cast = "warm" if r > b * 1.25 else ("cool" if b > r * 1.25 else "neutral")
    magenta = float(((px[:, 0] > 0.7) & (px[:, 2] > 0.7) & (px[:, 1] < 0.3)).mean())
    if not data and magenta > 0.005:
        verdict = "magenta"  # a missing texture: bm.qa() lists it
    return {"path": path, "size": [w, h], "mean": round(mean, 3), "black": round(black, 3),
            "clipped": round(clip, 3), "cast": cast, "magenta": round(magenta, 4), "verdict": verdict}


def save_blend(path, pack=False):
    """Save the scene. pack=True puts every texture, HDRI and font inside the .blend: do it before sending the
    file to another machine (a render tool, a farm, a colleague), or it renders with pink missing textures."""
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    if pack:
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True)
    return path


# ---------------------------------------------------------------------------------------------------------------
# Rendering a file someone else made


def render_audit(animation=None):
    """Read an opened .blend the way a render artist would before pressing Render: engine and device, samples and
    noise, denoiser, colour view, size, frame range and rate, output, camera, missing files, hidden-but-rendering
    surprises. Changes nothing. Returns {"settings": {...}, "problems": [...], "advice": [...]}: problems break or
    spoil the render (missing textures, no camera, CPU only, an output inside Blender's folder); advice costs time
    or quality (no denoiser at low samples, persistent data off on a clip). Say both to the user before changing
    anything; the look settings (colour view, exposure, samples raised on purpose) are theirs to keep."""
    sc = bpy.context.scene
    r, c = sc.render, getattr(sc, "cycles", None)
    moves = is_animated()
    anim = moves if animation is None else animation
    s = {"file": bpy.data.filepath, "blender": bpy.app.version_string, "engine": r.engine,
         "size": [r.resolution_x, r.resolution_y, r.resolution_percentage],
         "frames": [sc.frame_start, sc.frame_end, sc.frame_step], "fps": round(r.fps / r.fps_base, 3),
         "view": sc.view_settings.view_transform, "look": sc.view_settings.look,
         "exposure": sc.view_settings.exposure, "camera": sc.camera.name if sc.camera else None,
         "output": r.filepath, "format": r.image_settings.file_format,
         "media_type": getattr(r.image_settings, "media_type", None), "film_transparent": r.film_transparent,
         "motion_blur": r.use_motion_blur, "persistent_data": r.use_persistent_data,
         "objects": len(sc.objects), "lights": sum(1 for o in sc.objects if o.type == "LIGHT")}
    problems, advice = [], []
    if r.engine == "CYCLES" and c:
        s.update(samples=c.samples, adaptive=c.use_adaptive_sampling, noise_threshold=c.adaptive_threshold,
                 denoise=c.use_denoising, device=c.device, max_bounces=c.max_bounces,
                 animated_seed=getattr(c, "use_animated_seed", None))
        if c.device != "GPU":
            advice.append("Cycles is set to CPU: bm.gpu() turns on the GPU (10-100x faster); a file never carries "
                          "the machine's GPU choice, so a headless run starts on the CPU")
        if not c.use_denoising and c.samples < 1024:
            advice.append(f"denoiser off at {c.samples} samples: expect visible noise, or check that it was kept "
                          "off on purpose (fine detail it would smear)")
        if c.samples > 1024 and c.use_denoising:
            advice.append(f"{c.samples} samples with the denoiser on: 128-256 with it usually looks the same; time "
                          "one frame both ways")
        if not c.use_adaptive_sampling:
            advice.append("adaptive sampling off: on (threshold 0.01) saves time on simple areas")
        if anim and not getattr(c, "use_animated_seed", True):
            advice.append("seed not animated: the noise pattern stays fixed on screen in a clip")
    elif r.engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        s.update(samples=sc.eevee.taa_render_samples)
    if r.engine == "BLENDER_WORKBENCH":
        problems.append("the engine is Workbench (a viewport look, not a final render): ask before switching")
    if not sc.camera:
        problems.append("no active camera: nothing will render")
    out = bpy.path.abspath(r.filepath) if r.filepath else ""
    if not r.filepath or out.startswith(("/tmp", "\\tmp")) or "Blender Foundation" in out:
        problems.append(f"output path '{r.filepath}' is empty or a default: pass your own folder")
    if anim and s["media_type"] == "VIDEO":
        advice.append("renders straight to a video file: a crash loses all of it; render a PNG sequence and encode")
    if anim and not r.use_persistent_data and r.engine == "CYCLES":
        advice.append("persistent data off on a clip: on keeps the scene on the GPU between frames (2-3x faster)")
    if not moves and sc.frame_end > sc.frame_start:
        advice.append(f"frame range {sc.frame_start}-{sc.frame_end} but nothing is animated: a still (Blender's "
                      "default range), render one frame")
    s["animated"] = moves
    if r.resolution_percentage != 100:
        advice.append(f"resolution at {r.resolution_percentage}%: a preview setting left on, or meant?")
    missing = []
    for im in bpy.data.images:
        if im.source in {"FILE", "SEQUENCE", "MOVIE"} and not im.packed_file and im.filepath:
            if not os.path.exists(bpy.path.abspath(im.filepath)):
                missing.append(im.filepath)
    for lib in bpy.data.libraries:
        if not os.path.exists(bpy.path.abspath(lib.filepath)):
            missing.append(lib.filepath)
    if missing:
        problems.append(f"{len(missing)} missing files (render pink or empty): " + ", ".join(missing[:6]))
    sneaky = [o.name for o in sc.objects if o.hide_get() and not o.hide_render and o.type in {"MESH", "CURVE"}]
    if sneaky:
        advice.append(f"{len(sneaky)} objects hidden in the viewport still render: " + ", ".join(sneaky[:6]))
    s["missing_files"] = len(missing)
    return {"settings": s, "problems": problems, "advice": advice}


def is_animated():
    """True when anything in the scene moves over time: keyed objects, cameras, lights, materials, the world,
    shape keys, or a timeline camera switch. A file whose range is Blender's default 1-250 with nothing keyed is a
    still."""
    sc = bpy.context.scene
    blocks = list(sc.objects) + [o.data for o in sc.objects if o.data] + list(bpy.data.materials) + \
        list(bpy.data.worlds) + list(bpy.data.shape_keys) + list(bpy.data.node_groups)
    for b in blocks:
        ad = getattr(b, "animation_data", None)
        if ad and (ad.action or ad.drivers or len(getattr(ad, "nla_tracks", []))):
            return True
    return any(m.camera for m in sc.timeline_markers)


def time_frame(frame=None, folder=None):
    """Render one frame at the file's own settings and return (seconds, path), so the whole job can be estimated
    (seconds x frames) and told to the user before it starts."""
    import time

    sc = bpy.context.scene
    folder = folder or bpy.app.tempdir
    path = os.path.join(folder, f"test_{frame or sc.frame_current:04d}.png")
    t = time.time()
    render_still(path, frame=frame)
    return round(time.time() - t, 2), path


def edge_chips(ob, size=0.02, density=14, angle=50, depth=0.6, seed=0, break_mat=None, skip_floor=True):
    """Knock real chips out of an object's sharp outer edges, so its outline breaks the way worn stone, concrete or
    old wood does (wear painted in the shader never touches the silhouette). Picks convex edges sharper than
    `angle` degrees and drops irregular chunks along them: `density` per metre of edge, gathered toward the corners
    where knocks land, many small and a few up to `size` metres across, `depth` of each sunk into the solid; then
    cuts them all with one exact boolean, applied. `break_mat` (a lighter, rougher version of the surface) goes on
    the broken faces only: a fresh break is paler than the weathered skin. skip_floor leaves the edges resting on
    the ground alone. Run it on the sharp, closed mesh BEFORE bm.bevel (a bevelled edge is no longer one sharp
    edge, and the bevel then softens the rims). Close-ups of hard materials only: at a distance chips read as
    noise, on a clean product as damage. Returns how many chips were cut."""
    import bmesh
    import random

    rnd = random.Random(seed)
    apply_modifiers(ob)
    mw = ob.matrix_world
    b = bmesh.new()
    b.from_mesh(ob.data)
    b.normal_update()
    zmin = min((mw @ v.co).z for v in b.verts)
    cut = bmesh.new()
    n = 0
    lim = math.radians(angle)
    for e in b.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle_signed(0) < lim:  # outer corners only
            continue
        v0, v1 = (mw @ e.verts[0].co), (mw @ e.verts[1].co)
        if skip_floor and max(v0.z, v1.z) - zmin < size * 0.5:
            continue
        length = (v1 - v0).length
        out = (mw.to_3x3() @ (e.link_faces[0].normal + e.link_faces[1].normal)).normalized()
        for _ in range(int(length * density + rnd.random())):
            t = rnd.betavariate(0.55, 0.55)  # gathers toward both ends of the edge: the corners
            r = size / 2 * max(0.18, rnd.random() ** 2.2)  # many small chips, a few big ones
            centre = v0.lerp(v1, t) + out * r * (1 - 2 * depth)  # depth 0.5: centred on the edge
            vs = bmesh.ops.create_icosphere(cut, subdivisions=1, radius=r)["verts"]  # few, flat facets: a fracture
            sx, sy, sz = (0.5 + rnd.random() * 0.9 for _ in range(3))
            rot = Matrix.Rotation(rnd.random() * math.pi, 4, "Z") @ Matrix.Rotation(rnd.random() * math.pi, 4, "X")
            k = rnd.random() * 6
            for v in vs:  # a lumpy, flattened chunk, not a ball
                p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
                q = p / r
                p *= 1 + 0.45 * (math.sin(q.x * 2.7 + k) * math.cos(q.y * 2.1 - k) * math.sin(q.z * 2.4 + 1))
                v.co = rot @ p + centre
            n += 1
    b.free()
    if not n:
        cut.free()
        return 0
    me = bpy.data.meshes.new(ob.name + " chips")
    cut.to_mesh(me)
    cut.free()
    cutter = bpy.data.objects.new(ob.name + " chips", me)
    bpy.context.scene.collection.objects.link(cutter)
    if break_mat:
        if not ob.data.materials:
            ob.data.materials.append(None)
        me.materials.append(break_mat)
    mod = ob.modifiers.new("Chips", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    mod.use_self = True  # the chunks overlap each other
    if break_mat:
        mod.material_mode = "TRANSFER"  # the cut faces take the cutter's material: the fresh break
    apply_modifiers(ob)
    bpy.data.objects.remove(cutter)
    smooth(ob, 20)  # keeps the break faceted and sharp-creased; a higher angle rounds chips into scoops
    return n


# ---------------------------------------------------------------------------------------------------------------
# Daylight and photoreal detail (a product in a real place)


def sun_direction(lamp):
    """The way a sun lamp's light travels, from its rotation (not matrix_world, which is stale until the depsgraph
    updates, so a ray cast right after turning the lamp would aim at the old sun)."""
    return (lamp.rotation_euler.to_quaternion() @ Vector((0, 0, -1))).normalized()


def sun(elevation_deg=30, azimuth_deg=210, strength=15.0, angle_deg=0.53, k=5000, name="Sun"):
    """A real sun: a sun lamp `elevation_deg` above the horizon, from compass `azimuth_deg` (0 = from +Y, 90 = from
    +X), `strength` W/m2 with the sun's own size `angle_deg` (0.53: a crisp edge that softens with distance, as a
    real one does). Real sun is 3-4 stops over the shade: about 15 with an HDRI fill near 0.2 (bm.world_hdri);
    a weak sun gives grey, painted-on shadows. Light from the side or a rake, never from the camera's side: the
    product's own offset shadow must land where the camera sees it. Returns (lamp, direction it travels)."""
    data = bpy.data.lights.new(name, "SUN")
    data.energy = strength
    data.angle = math.radians(angle_deg)
    data.color = kelvin(k)
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    el, az = math.radians(elevation_deg), math.radians(azimuth_deg)
    to_sun = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    ob.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    return ob, -to_sun


def sun_reaches(lamp, points, ignore=()):
    """Whether the sun reaches each point (a ray cast from it toward the sun). Returns [(point, True or the name of
    what blocks it)]. Run it on the product's face and on the surface its shadow should fall on whenever a sunny
    scene comes out flat or unlit: a wall, a head or a canopy is often in the way. `ignore`: invisible-to-camera
    shadow casters you placed on purpose (a leaf canopy) still block; list their names to see past them. Start
    points are nudged 1 mm toward the sun so a surface does not hit itself."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    to_sun = -sun_direction(lamp)
    out = []
    for p in points:
        o = Vector(p) + to_sun * 0.001
        while True:
            hit, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, o, to_sun)
            if hit and (ob.name in ignore or not ob.visible_shadow):
                o = loc + to_sun * 0.0005
                continue
            break
        out.append((tuple(round(v, 4) for v in p), True if not hit else ob.name))
    return out


def leaf_canopy(sun_dir, target, distance=1.5, spread=1.2, count=800, seed=7, clear=None, clear_r=0.0,
                leaf=(0.035, 0.07), name="Leaf canopy"):
    """A tree out of shot whose dappled shadow falls over `target`: hundreds of real leaf shapes in 3D (pointed
    ovals `leaf` metres long, in 14 clumps with gaps between, each tilted at its own angle), a loose layer
    `spread` metres across, square to the sun, `distance` metres up the sun's ray from `target`. Its shadow is
    crisp near the branch and soft further off, with specks of light between, which a procedural gobo plane never
    gives (it reads as blobs). Seen by nothing but shadow rays. `clear` (a point, usually the product) with
    `clear_r` metres leaves a hole along the sun's ray to it, so only a few leaf edges touch the product."""
    import random
    import bmesh

    rnd = random.Random(seed)
    sun_dir = Vector(sun_dir).normalized()
    centre = Vector(target) - sun_dir * distance
    q = sun_dir.to_track_quat("-Z", "Y")
    u, v = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    clumps = [(rnd.uniform(-spread / 2, spread / 2), rnd.uniform(-spread / 2, spread / 2),
               rnd.uniform(0.07, 0.18) * spread) for _ in range(14)]
    b = bmesh.new()
    for _ in range(count):
        cx, cy, r = rnd.choice(clumps)
        a, d = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
        p = centre + u * (cx + d * math.cos(a)) + v * (cy + d * math.sin(a)) + sun_dir * rnd.uniform(-0.25, 0.25)
        if clear is not None:
            w = p - Vector(clear)
            w -= sun_dir * w.dot(sun_dir)
            if w.length < clear_r:
                continue
        length = rnd.uniform(*leaf)
        width = length * rnd.uniform(0.35, 0.5)
        turn, tilt = rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.9, 0.9)  # leaves hang at every angle
        ax = u * math.cos(turn) + v * math.sin(turn)
        side = sun_dir.cross(ax).normalized()
        side = (side * math.cos(tilt) + sun_dir * math.sin(tilt)).normalized()
        rim = [p + ax * (i / 12 - 0.5) * length + side * math.sin(math.pi * i / 12) * width / 2 for i in range(13)]
        rim += [p + ax * (i / 12 - 0.5) * length - side * math.sin(math.pi * i / 12) * width / 2
                for i in range(11, 0, -1)]
        b.faces.new([b.verts.new(c) for c in rim])  # a pointed oval, both tips sharp
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for attr in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission",
                 "visible_volume_scatter"):
        setattr(ob, attr, False)
    assign(ob, material(name, "clay", base="#2d3a1e", rough=0.6))
    return ob


def relief_patch(name, x0, x1, z0, z1, y, height_map, size_m, depth=0.015, step=0.004, mat=None):
    """Real relief where the camera sees it: a grid in a wall's plane (XZ, its face toward -Y, at `y`) every `step`
    metres, pushed out up to `depth` metres by a scan's height map, with UVs in the wall's own metres over the
    scan's tile size `size_m`. Give it the same scan as material on the same UVs:
    image_material(..., scale=1.0, uv=True) with the wall's grade. Keep the rest of the wall flat with the scan
    box-projected at 1 / size_m (the wall's origin at the world origin and no offset, so the two line up); put the
    patch a hair in front of that face. A normal map on a flat face goes flat in raking sun;
    this does not. Cost: (width / step) x (height / step) faces, so keep it to the part in shot."""
    nx, nz = max(2, int((x1 - x0) / step)), max(2, int((z1 - z0) / step))
    me = bpy.data.meshes.new(name)
    verts = [(x0 + (x1 - x0) * i / nx, y, z0 + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(nz) for i in range(nx)]
    me.from_pydata(verts, [], faces)
    me.update()
    for poly in me.polygons:  # the face toward -Y, the way the displacement pushes
        if poly.normal.y > 0:
            poly.flip()
        poly.use_smooth = True
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x / size_m, co.z / size_m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    img = bpy.data.images.load(height_map, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    tex = bpy.data.textures.new(name + " height", "IMAGE")
    tex.image = img
    mod = ob.modifiers.new("Relief", "DISPLACE")
    mod.texture, mod.texture_coords, mod.uv_layer = tex, "UV", "UVMap"
    mod.direction, mod.strength, mod.mid_level = "NORMAL", depth, 0.5
    if mat:
        assign(ob, mat)
    return ob


def smudge(mat, amount=0.1, scale=3.0):
    """Hands and weather on a painted or coated surface: its roughness drifts by +-`amount` over patches 1/`scale`
    metres wide. Shows at grazing angles, never as a pattern. Works on any material with a plain Roughness value."""
    nt = mat.node_tree
    bsdf = node(nt, "BSDF_PRINCIPLED")
    base = bsdf.inputs["Roughness"].default_value
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.0, base - amount)
    mr.inputs["To Max"].default_value = min(1.0, base + amount)
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def powder_coat(name, base="#2a2c2f", rough=0.52, peel=0.9, tone=0.06):
    """Powder-coated metal (door frames, railings, fixtures): paint, not bare metal. An orange-peel bump you can
    see in a close-up (`peel` strength at about 0.4 mm), a slight tone drift (`tone`), a thin coat; add
    bm.smudge() for handling. A smooth coat with no peel reads as plastic or CG."""
    m = bpy.data.materials.new(name)
    nt = _nodes(m)
    bsdf = node(nt, "BSDF_PRINCIPLED")
    col = srgb(base)
    _set(bsdf, "Roughness", rough)
    _set(bsdf, "Coat Weight", 0.06)
    _set(bsdf, "Coat Roughness", 0.1)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    drift = nt.nodes.new("ShaderNodeTexNoise")
    drift.inputs["Scale"].default_value = 6.0
    nt.links.new(coord.outputs["Object"], drift.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * (1 - tone) for c in col], 1)
    ramp.color_ramp.elements[1].color = (*[min(c * (1 + tone), 1) for c in col], 1)
    nt.links.new(drift.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 180.0
    fine.inputs["Detail"].default_value = 10
    nt.links.new(coord.outputs["Object"], fine.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = peel
    bp.inputs["Distance"].default_value = 0.0004
    nt.links.new(fine.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def screen_box(cam, objs, size=None):
    """The objects' box in the picture, in pixels (x0, y0, x1, y1), y from the top; for bm.clipped and crops."""
    from bpy_extras.object_utils import world_to_camera_view

    sc = bpy.context.scene
    bpy.context.view_layer.update()
    w, h = size or (sc.render.resolution_x * sc.render.resolution_percentage // 100,
                    sc.render.resolution_y * sc.render.resolution_percentage // 100)
    pts = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]
    xs = [min(max(p.x, 0), 1) for p in pts]
    ys = [min(max(p.y, 0), 1) for p in pts]
    return (int(min(xs) * w), int((1 - max(ys)) * h), int(math.ceil(max(xs) * w)), int(math.ceil((1 - min(ys)) * h)))


def clipped(path, box=None, mask=None, level=250):
    """Burnt pixels on the product: those whose every channel is at least `level` (of 255), inside `box` (pixels,
    from bm.screen_box) or where `mask` (a bm.mask_pass picture, white = product) is white. A white product must
    come out at zero: a handful of burnt pixels reads as a flat white sticker ("burnt white"). Fix with exposure,
    a weaker key or no bounce card on it, not in post. Returns {"pixels", "share", "of"}."""
    import numpy as np

    def load(p):
        img = bpy.data.images.load(p, check_existing=False)
        w, h = img.size
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        return a.reshape(h, w, 4)[::-1]  # rows from the top

    px = load(path)
    sel = np.ones(px.shape[:2], dtype=bool)
    if box:
        x0, y0, x1, y1 = box
        sel[:] = False
        sel[y0:y1, x0:x1] = True
    if mask:
        sel &= load(mask)[:, :, 0] > 0.5
    hot = (px[:, :, :3].min(axis=2) >= level / 255.0 - 1e-4) & sel
    n, of = int(hot.sum()), int(sel.sum())
    return {"pixels": n, "share": round(n / max(of, 1), 6), "of": of}


def tile(col, row, n=2, overlap=0.06):
    """Render only tile (col, row) of an n x n grid, cropped (border render), each overlapping its neighbours by
    `overlap` of the frame; col 0 is left, row 0 is top. For a big still a small card cannot finish in one go
    (a 4 GB card's denoiser fails at 4096, and on a second render in one Blender session): one tile per Blender
    process, then bm.stitch(). Returns the tile's border as fractions (x0, x1, y0, y1), y from the bottom."""
    r = bpy.context.scene.render
    step = 1.0 / n
    x0, x1 = max(0.0, col * step - overlap / 2), min(1.0, (col + 1) * step + overlap / 2)
    y1, y0 = min(1.0, 1 - row * step + overlap / 2), max(0.0, 1 - (row + 1) * step - overlap / 2)
    r.use_border, r.use_crop_to_border = True, True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
    return x0, x1, y0, y1


def stitch(paths, out, width, height, n=2, overlap=0.06):
    """Join the tiles bm.tile() rendered into one width x height picture, blending each overlap linearly so no
    seam shows (the denoiser differs a little at each tile's edge). `paths[row][col]`, row 0 at the top. Runs in
    any Blender (numpy, no PIL), e.g. a 20-line `blender -b --python` script after the tile renders."""
    import numpy as np

    acc = np.zeros((height, width, 4), dtype=np.float64)
    wsum = np.zeros((height, width, 1), dtype=np.float64)
    step = 1.0 / n
    ov = max(1, int(round(overlap * width)))
    for row in range(n):
        for col in range(n):
            img = bpy.data.images.load(paths[row][col], check_existing=False)
            w, h = img.size
            a = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            bpy.data.images.remove(img)
            a = a.reshape(h, w, 4)  # rows from the bottom, as Blender stores them
            x0 = int(round(max(0.0, col * step - overlap / 2) * width))
            y0 = int(round(max(0.0, 1 - (row + 1) * step - overlap / 2) * height))
            x0, y0 = min(x0, width - w), min(y0, height - h)

            def ramp(length, lo_edge, hi_edge):
                r = np.ones(length)
                k = min(ov, length // 2)
                if lo_edge:
                    r[:k] = np.linspace(0, 1, k + 2)[1:-1]
                if hi_edge:
                    r[-k:] = np.linspace(1, 0, k + 2)[1:-1]
                return r

            wx = ramp(w, x0 > 0, x0 + w < width)
            wy = ramp(h, y0 > 0, y0 + h < height)
            wt = (wy[:, None] * wx[None, :])[:, :, None]
            acc[y0:y0 + h, x0:x0 + w] += a * wt
            wsum[y0:y0 + h, x0:x0 + w] += wt
    pix = (acc / np.maximum(wsum, 1e-9)).astype(np.float32)
    img = bpy.data.images.new("stitched", width, height, alpha=True)
    img.pixels.foreach_set(pix.ravel())
    img.filepath_raw = os.path.abspath(out)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return out
