"""Finished product scenes built with the kit: start from the nearest one and change it.

    blender -b --factory-startup --python-exit-code 1 --python scenes.py -- <scene> <out folder> [percent] [samples] [cpu]

glass    perfume_dark (black, lit from behind), field_white (bright field, mirror floor), water_rock (rock in still water),
         oil_morning (dark bottle on a sunny counter), oil_dark (the same bottle, liquid lit from behind)
matte    jar_stone (travertine, leaf shadows), pump_bath (round plinth), candle_dusk (dark oak, books, blue hour, a flame)
cloth    speaker_dark (dark sweep), living_lamp (sideboard, lamp and dusk), street (wet road at night)
metal    watch_slate, linen_watch, phone_metal, phone_desk (lying on oak in the sun), can_cold (cold can, hard sun), arch_noon (can in a plaster arch)
soft     bag_window (a coffee bag, simulated film), tube_bath (squeeze tube, tiled wall), serum_set (dropper and carton)
device   earbuds_desk (open case, hinged lid)
small    ring_stone, lipstick_set, soap_stack, sunglasses_sun
food     iced_drink (amber drink, ice, backlight), chocolate_foil (snapped bar, dark)
bake     cookies
hot      hot_coffee (steam, dark wall, window from behind)
lamp     lantern_night (a lit lantern on a stone, moonlit wood, campfire and tent)
shoe     runner_shoe
kitchen  kettle_kitchen
bag      leather_bag
pouch    standup_pouch
make-up  powder_compact (mirror, pressed powder, a brush)
winter   snow_flask (low sun, firs)
toy      wooden_toy (sawn blocks, turned wheels, floorboards)
textile  towels_shelf, knitwear
room     living_room (lounge chair, rug, window sun)
nature   meadow_rock (on a boulder), flask_rock (steel bottle, wind), meadow_tube (grass and daisies), wood_serum (autumn leaves), wood_rain (after rain); all from code
place    mug_morning (kitchen), headphones_floor (oak boards), desert (low sun), beach_overcast (no sun),
         can_terrace, watch_terrace (lit by a real 360-degree photo: turn it until the sun comes from the side)

Those with shade.scan or props.model use CC0 assets from the local library; a missing one stops with the
fetch_asset.py command that brings it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from mathutils import Vector

import bm
from kit import cam, finish, light, props, sets, shade

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PCT, SPP = int(A[2]) if len(A) > 2 else 100, int(A[3]) if len(A) > 3 else 160
SCENES = {}


def scene(f):
    SCENES[f.__name__] = f
    return f


def start(size=(1080, 1350)):
    bm.reset(size=size, fps=24)
    if "cpu" not in A:
        bm.gpu()
    bm.cycles(SPP, 0.02, bounces=14)
    c = bpy.context.scene.cycles
    c.transmission_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = 14, 16, 8
    if "cpu" in A:
        c.device = "CPU"
    bm.colour("AgX", "Medium High Contrast")
    bpy.context.scene.render.resolution_percentage = PCT


@scene
def perfume_dark():
    start((1080, 1350))
    o = props.place(props.perfume(brand='NAME', cap='gold', ink='foil'), turn=-20)
    t = props.block('Slab', 0.5, 0.4, 0.03, 0.002, 0.0015, shade.marble('Black marble', '#121213', '#8d8478', 0.06, 0.045), z=-0.03)
    t.rotation_euler.z = 0.2
    bm.world_colour((0.0015, 0.0016, 0.002))
    c = cam.hero(o, 100, -6, 7, 0.6, 11, at=(0.5, 0.46))
    light.rig_glass_dark(c, o, 5200, 14, glow=0.9)
    s, ce, lo, hi = light.size_of(o)
    light.highlight(c, o, 0.3, 0.88, 0.05, 0.16, 0.3, 10, name='Cap light', edge=0.5)
    light.meter(c, o, 0.12, 3)
    return (c, o)


@scene
def jar_stone():
    start((1080, 1350))
    tr = shade.scan('Travertine', 'Travertine009', 0.42, value=0.92, bump=1.2, rough=0.12)
    st = sets.podium('steps', tr, 0.1)
    o = props.place(props.jar(brand='NAME'), st['top'], -10)
    f = props.block('Floor', 3, 3, 0.02, 0.001, 0.001, shade.scan('Floor', 'white_rough_plaster', tint='#cdbba4'), z=-0.02)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'white_rough_plaster', 1.4, tint='#c2ab8f', offset=(0.3, 0.2, 0.1)))
    w.location.y = 0.42
    bm.world_colour((0.42, 0.5, 0.62), 0.55)
    lamp, d = bm.sun(38, 262, 9, 0.53, 4700)
    light.gobo_leaves(d, (0.02, 0.15, 0.12), distance=0.9, spread=0.75, count=170, clear=st['top'] + Vector((0, 0, 0.03)), clear_r=0.035)
    c = cam.hero(o, 85, -10, 9, 0.46, 9, at=(0.47, 0.47))
    light.meter(c, o, 0.34, 1.0)
    return (c, o)


@scene
def speaker_dark():
    start((1080, 1350))
    o = props.place(props.speaker(), turn=-28)
    bm.backdrop(5, 4, 3, 0.8, shade.soft_touch('Sweep', '#26282c', 0.55))
    bm.world_colour((0.002, 0.002, 0.0025))
    c = cam.hero(o, 90, 0, 13, 0.6, 11, at=(0.5, 0.47))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Key', ce + Vector((-0.42, 0.1, 0.3)), ce, 0.22, 0.42, 24, 5200, 0.5, hot=0.3)
    light.softbox('Rim', ce + Vector((0.34, 0.3, 0.16)), ce, 0.06, 0.42, 34, 5900, 0.5, only=o)
    light.softbox('Top', ce + Vector((0.03, 0.22, 0.46)), ce, 0.42, 0.22, 7, 5600, 0.7, grad='y')
    light.softbox('Wall glow', (-0.1, 1.0, 0.5), (0, 2.6, 0.55), 0.9, 0.9, 4, 4300, 1.0)
    light.softbox('Fill', ce + Vector((0.25, -0.75, 0.25)), ce, 0.5, 0.5, 0.9, 5400, 0.8)
    light.meter(c, o, 0.055, 0.9)
    return (c, o)


@scene
def watch_slate():
    start((1080, 1350))
    o = props.watch(brand='NAME')
    props.place(o, (0, 0, 0), 24)
    props.block('Slate', 0.6, 0.5, 0.02, 0.002, 0.001, shade.stone('Slate', '#3b3d40', 0.55, 1.6, 0.7), z=-0.02)
    c = cam.hero([x for x in o if x.name.startswith(('Case', 'Bezel', 'Dial', 'Crown'))], 100, -4, 50, 0.56, 13, at=(0.5, 0.5))
    bm.world_colour((0.012, 0.013, 0.015))
    dial = [x for x in o if x.name.startswith('Dial')]
    s, ce, lo, hi = light.size_of([x for x in o if x.name.startswith('Case')])
    light.softbox('Key', ce + Vector((-0.13, 0.06, 0.11)), ce, 0.1, 0.13, 12, 5400, 0.5, grad='x')
    light.softbox('Pane', (-1.1, -0.4, 0.9), (0, 0.86, 0.35), 0.8, 0.6, 7, 5600, 0.4)
    light.softbox('Strip', ce + Vector((0.12, 0.09, 0.05)), ce, 0.025, 0.16, 18, 6000, 0.5)
    p = light.pick(c, 0.42, 0.56)
    light.softbox('Dial gradient', light.aim_reflection(c, Vector((ce.x, ce.y, 0.01)), Vector((0, 0, 1)), 0.16) + Vector((-0.05, 0.02, 0)), ce, 0.1, 0.1, 1.2, 5600, 0.9, grad='-x')
    light.softbox('Broad', ce + Vector((0.02, -0.1, 0.3)), ce, 0.22, 0.1, 5, 5600, 0.8)
    light.meter(c, [x for x in o if x.name.startswith(('Case', 'Bezel', 'Dial'))], 0.16)
    return (c, o)


@scene
def mug_morning():
    start((1080, 1350))
    o = props.place(props.mug(), turn=-32)
    sets.table(shade.scan('Oak', 'oak_veneer_01', 1.1, turn=90, value=0.9, bump=1.5, rough=-0.05), None, 1.7, 0.78, 0.034, 0.34)
    k = props.block('Back wall', 6, 0.05, 3, 0.001, 0.001, shade.scan('Kitchen wall', 'plastered_wall_04', tint='#cfc9bc'), z=-0.8)
    k.location.y = 2.7
    sets.shelf_blur(2.35, -0.16, seed=4)
    cb = props.block('Cabinet', 5, 0.6, 0.8, 0.003, 0.002, shade.soft_touch('Cabinet', '#5f6f66', 0.45), z=-0.98)
    cb.location.y = 2.3
    props.model('wooden_bowl_01', 0.075, (0.17, 0.2, 0), 20)
    x = props.orange(0.037, seed=2)
    props.place(x, (0.15, 0.185, 0.022), 30)
    y = props.orange(0.035, seed=5)
    props.place(y, (0.205, 0.215, 0.024), 80, ('Y', 40))
    bm.world_colour((0.55, 0.62, 0.74), 0.25)
    light.window((-1.1, 0.85, 0.62), (0, 0, 0.05), 1.0, 1.3, 26, 5600)
    c = cam.hero(o, 65, 8, 21, 0.5, 4, at=(0.42, 0.46))
    light.meter(c, o, 0.24, 0.95)
    return (c, o)


@scene
def can_cold():
    start((1080, 1350))
    o = props.place(props.can(brand='NAME'), turn=-10)
    d = props.drops(o[0], 2600, seed=2)
    o2 = o + [d]
    bm.backdrop(3, 3, 2, 0.5, shade.plaster('Sun wall', '#e5a13b', 0.75, 0.12))
    a = props.orange(0.036, cut=True, seed=1)
    props.place(a, (0.062, -0.03, 0.0), 40, ('X', 14))
    b = props.orange(0.037, seed=6)
    props.place(b, (-0.068, 0.045, 0), 0)
    bm.world_colour((0.55, 0.62, 0.72), 0.5)
    bm.sun(41, 262, 9, 0.53, 5000)
    c = cam.hero(o, 90, 6, 8, 0.66, 11, at=(0.48, 0.5))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Edge', ce + Vector((0.18, 0.06, 0.02)), ce, 0.05, 0.22, 9, 5600, 0.5)
    light.softbox('Face', ce + Vector((-0.22, -0.16, 0.05)), ce, 0.1, 0.24, 6, 5400, 0.6)
    light.flag('Dark L', ce + Vector((-0.17, 0.02, 0.0)), ce, 0.1, 0.3)
    light.flag('Dark front', ce + Vector((0.1, -0.3, 0.02)), ce, 0.1, 0.34)
    light.flag('Lid flag', ce + Vector((0, 0.2, 0.16)), ce, 0.3, 0.12)
    light.meter(c, o, 0.2, 1.3)
    return (c, o)


@scene
def street():
    start((1080, 1350))
    st = sets.street_night(0.9, 3)
    z = max((v.co.z for v in st['near'][0].data.vertices if math.hypot(v.co.x, v.co.y) < 0.045)) - 0.0008
    o = props.place(props.speaker('#23262b'), (0, 0, z + 0.001), -30)
    c = cam.hero(o, 60, 4, 5, 0.46, 2.8, at=(0.5, 0.44))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Sign red', ce + Vector((-0.45, 0.22, 0.2)), ce, 0.4, 0.4, 60, 2300, 0.4)
    light.softbox('Sign blue', ce + Vector((0.5, 0.15, 0.25)), ce, 0.25, 0.5, 45, 11000, 0.4)
    light.softbox('Shop fill', ce + Vector((-0.4, -0.8, 0.6)), ce, 0.6, 0.4, 5, 3600, 0.7)
    light.meter(c, o, 0.05, 0.9, scene=1.2)
    return (c, o)


@scene
def desert():
    start((1080, 1350))
    o = props.perfume(brand='NAME', tint='#e0a04a', cap='gold', ink='#3a2a18')
    sand, h = sets.ripple_sand(dent=[(0, 0, 0.037)])
    z = sand['height0']
    props.place(o, (0, 0, z - 0.004), -18, ('Y', 4))
    sets.dunes(seed=2)
    r = props.rock('Rock', (0.07, 0.055, 0.035), 3, shade.stone('Sandstone', '#a9764a', 0.85, 0.8, 0.6), facet=0.7)
    r.location = (-0.085, 0.06, z - 0.008)
    r = props.rock('Rock', (0.03, 0.025, 0.016), 5, shade.stone('Sandstone', '#a9764a', 0.85, 0.8, 0.6), facet=0.7)
    r.location = (0.075, -0.02, z - 0.004)
    light.sky('golden', float(os.environ.get('AZ', 55)), 1, 4)
    c = cam.hero(o, 85, 5, 6, 0.5, 6.3, at=(0.46, 0.47))
    light.meter(c, o, 0.2, 1.6)
    return (c, o)


@scene
def living_lamp():
    start((1080, 1350))
    sets.table(shade.scan('Walnut', 'oak_veneer_01', 1.1, turn=90, tint='#5d3d27', bump=1.4, rough=-0.08), None, 1.8, 0.46, 0.03, 0.22)
    k = props.block('Wall', 6, 0.05, 3, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.6, tint='#8f8a7a'), z=-1)
    k.location.y = 0.62
    o = props.place(props.speaker('#c9c1b2'), (0, 0, 0), -24)
    props.model('ceramic_vase_01', 0.27, (0.235, 0.1, 0), 30)
    sh = props.lathe('Shade', [(0.085, 0.2), (0.125, 0.02), (0.1245, 0.02), (0.0845, 0.2)], shade.paper('Lampshade', '#efe0c4', 0.9, 0), subdiv=0)
    sh.location = (-0.27, 0.13, 0.2)
    base = props.lathe('Lamp foot', [(0, 0), (0.06, 0), (0.062, 0.006), (0.012, 0.014), (0.007, 0.03), (0.007, 0.3), (0, 0.3)], shade.metal('Brass', (0.86, 0.62, 0.32), 0.28))
    base.location = (-0.27, 0.13, 0)
    light.practical((-0.27, 0.13, 0.31), 2700, 7, 0.025)
    bm.world_colour((0.05, 0.075, 0.13), 1.0)
    light.softbox('Dusk window', (1.5, -0.6, 0.9), (0, 0, 0.1), 1.0, 1.4, 2.0, 7500, 0.3)
    c = cam.hero(o, 60, 6, 9, 0.52, 3.6, at=(0.5, 0.46))
    light.meter(c, o, 0.2, 1.2, scene=2.5)
    return (c, o)


@scene
def water_rock():
    start((1080, 1350))
    st = shade.stone('Wet rock', '#4c4a45', 0.38, 1.2, 0.8)
    r = props.rock('Hero rock', (0.2, 0.17, 0.13), 11, st, rough=0.3, facet=0.3, sub=6)
    r.location.z = -0.062
    bpy.context.view_layer.update()
    h = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((0, 0, 1)), Vector((0, 0, -1)))[1]
    o = props.place(props.jar('amber', 'black', brand='NAME'), (0, 0, h.z - 0.0012), -6)
    for i, (x, y, k) in enumerate(((-0.19, 0.12, 0.1), (0.22, 0.2, 0.14), (0.14, -0.1, 0.05), (-0.13, -0.12, 0.04), (-0.42, 0.5, 0.3), (0.5, 0.7, 0.35))):
        q = props.rock('Rock', (k, k * 0.8, k * 0.55), 20 + i, st, rough=0.35, facet=0.4)
        q.location = (x, y, -0.028)
    peb = [props.rock('Pebble', (0.022, 0.017, 0.01), 40 + i, shade.stone('Pb', c_, 0.5, 3, 0.2), sub=3) for i, c_ in enumerate(('#6d675c', '#4a4742', '#8c8069', '#59504a'))]
    props.scatter(peb, 1500, (-0.7, 0.7, -0.35, 1.3), z=-0.05, seed=2)
    f = sets.grid('Bed', -1.6, 1.6, -0.6, 3.4, 0.02, lambda X, Y: -0.05 + 0.012 * (sets.fbm(X * 3, Y * 3) - 0.5), shade.stone('Bed', '#5a5348', 0.7, 3))
    sets.shallow_water(-1.6, 1.6, -0.6, 3.4, 0.008, 0, [(0, 0, 1.1), (-0.19, 0.12, 0.5), (0.22, 0.2, 0.5)], 0.0011)
    light.sky('golden', 66, 1)
    c = cam.hero(o, 85, -6, 9, 0.42, 5.6, at=(0.5, 0.5))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Bounce card', ce + Vector((-0.22, -0.3, 0.1)), ce, 0.34, 0.26, 110, 4300, 0.6)
    light.softbox('Lid card', ce + Vector((0.12, 0.1, 0.28)), ce, 0.22, 0.14, 60, 5200, 0.8)
    light.meter(c, o, 0.18, scene=1.3)
    return (c, o)


@scene
def field_white():
    start((1080, 1350))
    o = props.place(props.perfume(brand='NAME', tint='#e8b7a5', cap='wood', ink='#2b2220'), turn=-14)
    t = props.block('Acrylic', 0.6, 0.5, 0.01, 0.002, 0.001, shade.gloss('Acrylic', '#e9e7e4', 0.07), z=-0.01)
    bm.world_colour((0.25, 0.26, 0.28))
    c = cam.hero(o, 100, -2, 4, 0.62, 14, at=(0.5, 0.47))
    light.rig_glass_bright(c, o, 5600, 3.0)
    light.meter(c, o, 0.42, 2.0, scene=1.4)
    return (c, o)


@scene
def linen_watch():
    start((1080, 1350))
    tb = props.block('Table', 0.8, 0.8, 0.04, 0.002, 0.001, shade.wood('Ash', '#a98a62'), z=-0.04)
    cl = sets.cloth(0.44, 0.4, (0, 0.02, 0.055), over=[tb], mat=shade.weave('Linen', '#d9d2c3', 1500), seed=5, crumple=0.1, slack=0.12, stiff=14, n=120, frames=60)
    dg = bpy.context.evaluated_depsgraph_get()
    zs = [bpy.context.scene.ray_cast(dg, Vector((x * 0.012, y * 0.012, 1)), Vector((0, 0, -1)))[1].z for x in range(-2, 3) for y in range(-6, 7)]
    o = props.watch(brand='NAME', dial='#e9e4d8', strap='#2f3b33', ink='#2a2a28')
    props.place(o, (0, 0, max(zs) - 0.003), -28)
    h = [x for x in o if x.name.startswith(('Case', 'Bezel', 'Dial', 'Crown'))]
    bm.world_colour((0.55, 0.62, 0.74), 0.35)
    light.window((-0.75, 0.45, 0.42), (0, 0, 0), 0.7, 0.9, 40, 5400)
    c = cam.hero(h, 100, 4, 46, 0.4, 11, at=(0.5, 0.5))
    light.meter(c, h, 0.3, scene=1.0)
    return (c, h)


@scene
def pump_bath():
    start((1080, 1350))
    st = sets.podium('disc', shade.scan('Travertine', 'Travertine009', 0.42, rough=0.1), 0.1)
    o = props.place(shade.lived_in(props.pump(brand='NAME'), seam='Y'), st['top'], -10)
    f = props.block('Floor', 3, 3, 0.02, 0.001, 0.001, shade.scan('Floor', 'plastered_wall_04', 1.6, tint='#cfd3cc'), z=-0.02)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.6, tint='#b9c1b8', offset=(0.3, 0.2, 0.1)))
    w.location.y = 0.5
    bm.world_colour((0.55, 0.6, 0.66), 0.25)
    c = cam.hero(o, 85, 4, 8, 0.58, 9, at=(0.5, 0.47))
    light.rig_matte(c, o, 5200, -1, 0.75, 0.1)
    light.meter(c, o, 0.3, 0.95)
    return (c, o)


@scene
def candle_dusk():
    start((1080, 1350))
    st = sets.table(shade.scan('Dark oak', 'white_oak_veneer', 0.9, turn=90, tint='#553a27', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#6d6258', offset=(0.1, 0.5, 0.3)), wall_gap=0.25)
    o = props.place(shade.lived_in(props.candle(brand='NAME'), 0.6), (0, 0, 0), 10)
    b = props.place(props.book(cover='#5a3328', seed=3), (-0.17, 0.13, 0), 28)
    props.place(props.book(0.14, 0.2, 0.018, cover='#39444a', seed=5), (-0.165, 0.135, 0.0225), 17)
    light.sky('dusk', strength=4)
    light.softbox('Last light', (-1.6, 0.5, 0.8), (0, 0, 0.08), 0.9, 1.1, 60, 8000, 0.4)
    c = cam.hero(o, 85, 5, 20, 0.46, 5.6, at=(0.52, 0.46))
    light.meter(c, o, 0.1, 6, scene=8)
    return (c, o)


@scene
def phone_metal():
    start((1080, 1350))
    o = shade.lived_in(props.phone(), 0.3, 0.8, 0.5)
    o = props.place(o, (0, 0, 0.001), 24)
    bm.backdrop(mat=shade.soft_touch('Sweep', '#a9adb3', 0.6))
    bm.world_colour((0.02, 0.021, 0.024))
    c = cam.hero(o, 100, 0, 9, 0.62, 11)
    light.rig_metal(c, o, 5600, 8)
    sh = light.highlight(c, o, 0.72, 0.8, 0.3, 0.5, 0.6, 14, name='Glass sheen', edge=0.05, grad='x')
    sh.rotation_euler.rotate_axis('Z', math.radians(28))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Edge L', ce + Vector((-0.34, 0.1, 0.1)), ce, 0.05, 0.34, 16, 6200, 0.6, only=o)
    light.meter(c, o, 0.16, 1.4)
    return (c, o)


@scene
def headphones_floor():
    start((1080, 1350))
    sets.boards_floor(3.0, 5.0, 0.14, shade.scan('Oak floor', 'oak_veneer_01', 1.83, tint='#8d6a47', bump=1.4, each=True))
    o = props.place(shade.lived_in(props.headphones(), 1.4, 1.4, 1), (0, 0, 0), -28, ('X', -66), rest=True)
    w = props.block('Wall', 6, 0.1, 3, 0.002, 0.001, shade.scan('Wall', 'plastered_wall_04', 2.2, tint='#c4bdb0'))
    w.location.y = 2.4
    props.model('potted_plant_02', 0.85, (0.62, 1.75, 0), 60)
    bm.world_colour((0.4, 0.48, 0.6), 0.18)
    light.window((-1.9, 0.9, 1.2), (0, 0.3, 0.1), 1.2, 1.6, 30, 5400)
    c = cam.hero(o, 70, 6, 10, 0.5, 4, at=(0.46, 0.42))
    light.meter(c, o, 0.26, 1.1)
    return (c, o)


@scene
def beach_overcast():
    start((1080, 1350))
    s0 = sets.dunes(3.0, amp=0.8)
    g = sets.ripple_sand(dent=[(0, 0, 0.05)])
    o = props.place(props.pump(body='#2f5f60', head='#d9cdb8', brand='NAME', line='sun milk  300 ml'), (0, 0, 0.004), -14)
    light.sky('overcast', strength=0.8)
    r1 = props.rock('Rock', (0.12, 0.09, 0.07), 3, shade.scan('Rock', 'sandstone_blocks_08', 1.1))
    r1.location = (0.17, 0.16, 0.01)
    c = cam.hero(o, 70, -6, 7, 0.5, 7, at=(0.45, 0.45))
    light.meter(c, o, 0.3, 1.2)
    return (c, o)


@scene
def arch_noon():
    start((1080, 1350))
    st = sets.podium('arch', shade.scan('Plaster', 'white_rough_plaster', 2.0, tint='#d9a58b', bump=0.6), 0.11)
    o = props.place(shade.lived_in(props.can(brand='NAME', base='#1f6f78'), 0.6), st['top'], 12)
    f = props.block('Ground', 4, 4, 0.02, 0.001, 0.001, shade.scan('Ground', 'white_rough_plaster', 2.0, tint='#dcae93', bump=0.6), z=-0.02)
    light.sky('afternoon', 205)
    c = cam.hero(o, 75, 10, 8, 0.52, 9, at=(0.5, 0.45))
    light.meter(c, o, 0.26, 1.0)
    return (c, o)


@scene
def can_terrace():
    start((1080, 1350))
    o = props.place(shade.lived_in(props.can(brand='NAME', base='#c8452f'), 0.6), (0, 0, 0), 14)
    sets.table(shade.scan('Oak', 'oak_veneer_01', 0.9, turn=90, tint='#7d5c3c', bump=1.6, rough=0.02, worn=1), None, 1.6, 0.8, 0.034, 0.34)
    light.place_photo('quadrangle_sunny', 200)
    c = cam.hero(o, 75, 8, 9, 0.52, 3.5, at=(0.5, 0.45))
    light.meter(c, o, 0.24, 1.0)
    return (c, o)


@scene
def watch_terrace():
    start((1080, 1350))
    o = props.place(shade.lived_in(props.watch(brand='NAME', dial='#1d4f8c', strap='#7a4a2c'), 0.3, 0.6, 0.6), (0, 0, 0), -24)
    t = props.block('Slab', 0.7, 0.6, 0.03, 0.002, 0.0015, shade.scan('Slate', 'oak_veneer_01', 1.2, tint='#4a3427', bump=1.6, rough=-0.05), z=-0.03)
    light.place_photo('quadrangle_sunny', 200)
    c = cam.hero(o, 90, 0, 42, 0.62, 11)
    light.meter(c, o, 0.15, 1.0, scene=1.0)
    return (c, o)


@scene
def oil_morning():
    start((1080, 1350))
    o = props.place(props.bottle(lines=[('NAME', 0.0165, 0.05), ('extra virgin olive oil', 0.0046, 0.035), ('first cold pressing', 0.0038, 0.027), ('500 ml', 0.0036, 0.009)]), (0, 0, 0), 2)
    lab = [x for x in o if x.name.startswith('Label')]
    gl = o[:2]
    t = props.block('Counter', 1.8, 0.62, 0.04, 0.004, 0.0025, shade.scan('Travertine', 'Travertine009', 0.55, rough=0.14, tint='#d3c2a6'), z=-0.04)
    t.location.y = 0.03
    w = props.block('Wall', 4, 0.05, 2.4, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#e3d9c6', bump=1.6), z=-0.8)
    w.location.y = 0.365
    props.place(props.sprig('Olive branch', 0.26, 13, (0.052, 0.011), '#56652f', 0.25, 0.6, 4, '#6d5a3c', 0.6, 0.9), (-0.2, 0.045, 0), -18)
    [props.place(props.olive(1, i), (x, y, 0)) for i, (x, y) in enumerate(((-0.078, -0.045), (-0.102, -0.012), (0.085, -0.055)))]
    dish = props.revolve('Dish', [(0, 0.004), (0.03, 0.002), (0.034, 0), (0.04, 0.002), (0.054, 0.018), (0.06, 0.034), (0.0592, 0.0358), (0.0565, 0.035), (0.05, 0.02), (0.038, 0.009), (0, 0.008)], shade.ceramic('Dish glaze', '#d8cbb4', 0.28, 0.9, 0.4, 0.7), 128, 60)
    dish.location = (0.122, 0.075, 0)
    [props.place(props.olive(0.95, 10 + i), (0.122 + 0.031 * math.sqrt((i % 11 + 0.3) / 11) * math.cos(i * 2.4), 0.075 + 0.031 * math.sqrt((i % 11 + 0.3) / 11) * math.sin(i * 2.4), 0.008 + (0.012 if i > 10 else 0))) for i in range(16)]
    props.model('ceramic_vase_04', 0.17, (-0.155, 0.22, 0), 25)
    [props.place(props.sprig('Jug branch', L, 12, (0.046, 0.01), '#56652f', 0.3, 0.7, sd, '#6d5a3c', 0.6, 0.9), (-0.155, 0.22, 0.14), tn, ('Y', tl)) for tl, tn, sd, L in ((-76, 12, 11, 0.19), (-60, 160, 7, 0.17), (-84, -70, 2, 0.21), (-48, 8, 9, 0.15))]
    bm.world_colour((0.62, 0.68, 0.8), 0.55)
    lamp, d = bm.sun(32, 266, 11, 0.53, 4400)
    light.gobo_leaves(d, (0.06, 0.34, 0.2), distance=0.7, spread=0.8, count=380, clear=Vector((0, 0, 0.13)), clear_r=0.19, seed=5)
    c = cam.hero(o, 85, 3, 11, 0.66, 7.1, at=(0.47, 0.475))
    s, ce, lo, hi = light.size_of(o)
    light.softbox('Glass window', ce + Vector((-0.45, -0.22, 0.06)), ce, 0.12, 0.45, 3, 5600, 0.4, only=gl)
    light.softbox('Glass edge', ce + Vector((0.3, 0.16, 0.05)), ce, 0.04, 0.42, 9, 5600, 0.5, only=gl)
    light.softbox('Through', ce + Vector((0.1, 0.22, -0.01)), ce, 0.12, 0.22, 28, 3800, 0.9, only=gl)
    light.meter(c, lab, 0.58, 1.25, 2.0)
    return (c, o)


@scene
def oil_dark():
    start((1080, 1350))
    o = props.place(props.bottle(tint='#2e6a30', density=190, oil='#aeb51a', oil_density=45, lines=[('NAME', 0.0165, 0.05), ('extra virgin olive oil', 0.0046, 0.035), ('first cold pressing', 0.0038, 0.027), ('500 ml', 0.0036, 0.009)]), (0, 0, 0), -6)
    lab = [x for x in o if x.name.startswith('Label')]
    gl = o[:2]
    t = props.block('Slab', 1.4, 0.6, 0.04, 0.003, 0.002, shade.marble('Black marble', '#0e0e0f', '#4a443a', 0.08, 0.3), z=-0.04)
    t.location.y = 0.04
    w = props.block('Wall', 4, 0.05, 2.4, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#2a2723', bump=1.8), z=-0.8)
    w.location.y = 0.55
    props.place(props.sprig('Olive branch', 0.23, 12, (0.05, 0.011), '#4b5a2a', 0.2, 0.7, 9, '#5d4a30', 0.6, 0.9), (0.03, 0.075, 0), 8)
    ol = [props.place(props.olive(1, 20 + i), (x, y, 0))[0] for i, (x, y) in enumerate(((0.07, -0.03), (0.098, 0.004), (-0.082, -0.038)))]
    bm.world_colour((0.004, 0.004, 0.004))
    c = cam.hero(o, 100, -4, 8, 0.68, 8, at=(0.5, 0.485))
    s, ce, lo, hi = light.size_of(o)
    V = Vector
    light.softbox('Rim L', ce + V((-0.3, 0.17, 0.04)), ce, 0.07, 0.55, 16, 4600, 0.5, only=o[:3])
    light.softbox('Rim R', ce + V((0.3, 0.2, 0.04)), ce, 0.05, 0.55, 10, 5200, 0.5, only=o[:3])
    light.softbox('Key', ce + V((-0.5, -0.3, 0.28)), ce, 0.22, 0.34, 11, 4300, 0.7, hot=0.3, only=lab + [o[2]])
    light.softbox('Top', ce + V((0.02, 0.12, 0.42)), ce, 0.3, 0.16, 4, 4800, 0.8)
    light.softbox('Through', ce + V((0.035, 0.14, -0.01)), ce, 0.1, 0.2, 1.6, 5000, 1, only=gl)
    light.softbox('Wall pool', (0.3, 0.02, 0.55), (0.02, 0.52, 0.14), 0.34, 0.34, 22, 3800, 1)
    light.softbox('Prop kiss', ce + V((-0.34, -0.18, 0.02)), (0, 0, 0.01), 0.14, 0.14, 4, 4200, 0.9, only=ol)
    light.meter(c, lab, 0.3, 0.85, 1.0)
    return (c, o)


@scene
def bag_window():
    start((1080, 1350))
    o = shade.lived_in(props.place(props.bag(film='#7a3524', brand='NAME'), (0, 0, 0), -15), 0.4, 0.8, 0.25, 0)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#7d5c3c', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#b9b2a2', bump=1.5), 1.6, 0.62, 0.034, 0.3)
    props.place(props.mug(glaze='#d8cfbe', clay='#8d6b4d'), (0.155, 0.085, 0), 150)
    props.beans(17, (-0.17, 0.13, -0.125, -0.055), 3, avoid=[(0, -0.02, 0.085)])
    props.model('ceramic_vase_01', 0.2, (-0.21, 0.2, 0), 30)
    bm.world_colour((0.6, 0.68, 0.8), 0.42)
    bm.sun(33, 222, 7.5, 1.4, 4700)
    c = cam.hero(o, 80, 0, 9, 0.56, 6.3, at=(0.46, 0.47))
    light.meter(c, o[:1], 0.13, 1.0, scene=2.0)
    return (c, o)


@scene
def serum_set():
    start((1080, 1350))
    st = sets.table(shade.scan('Travertine', 'Travertine009', 0.42, rough=0.05, worn=0.6), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#c9bba6', bump=1.1), wall_gap=0.1)
    a = props.place(shade.lived_in(props.carton('#ddd3c2', 'NAME'), 0.4, 0.5), (0.04, 0.062, 0), -22)
    o = props.place(shade.lived_in(props.dropper(brand='NAME'), 0.5), (-0.022, -0.018, 0), 10)
    bm.world_colour((0.62, 0.69, 0.8), 0.42)
    _, d = bm.sun(34, 248, 7.5, 0.55, 4900)
    light.gobo_leaves(d, (0.05, 0.3, 0.2), distance=0.8, spread=0.8, count=300, clear=Vector((0, 0, 0.06)), clear_r=0.13)
    c = cam.hero(o + a, 90, 0, 9, 0.6, 9)
    cam.focus_on(c, o)
    light.meter(c, o + a, 0.3, 0.9, scene=1.6)
    return (c, o)


@scene
def tube_bath():
    start((1080, 1350))
    st = sets.table(shade.scan('Travertine', 'Travertine009', 0.42, rough=0.0, worn=0.8), None)
    sets.tile_wall(0.26, (-0.5, 0.5), (0, 0.6), (0.1, 0.1), colour='#cfd8d0', bond=0)
    o = props.place(shade.lived_in(props.tube(brand='NAME'), 0.5), (0, 0, 0), 14)
    props.model('ceramic_vase_04', 0.15, (0.16, 0.12, 0), 30)
    bm.world_colour((0.62, 0.69, 0.8), 0.4)
    bm.sun(36, 244, 7.0, 0.55, 5000)
    c = cam.hero(o, 85, 0, 7, 0.58, 8, at=(0.45, 0.47))
    light.meter(c, o[:1], 0.3, 0.8, scene=1.0)
    return (c, o)


@scene
def phone_desk():
    start((1080, 1350))
    st = sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#9a7450', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#b9b2a4'), wall_gap=0.1)
    o = shade.lived_in(props.phone(glow=2.6), 0.8, 0.8, 0.5)
    piv = bpy.data.objects.new('Lay', None)
    bpy.context.scene.collection.objects.link(piv)
    for q in o:
        q.parent = piv
    piv.rotation_euler = (math.radians(-90), 0, math.radians(-14))
    piv.location = (0.032, -0.085, 0.0043)
    bpy.context.view_layer.update()
    props.place(props.mug(glaze='#d8cfbe', clay='#8d6b4d'), (-0.085, 0.125, 0), 200)
    props.place(props.book(cover='#4d5a52', seed=5), (0.215, 0.125, 0), -9)
    bm.world_colour((0.62, 0.69, 0.8), 0.45)
    bm.sun(27, 246, 7.0, 1.4, 4700)
    c = cam.hero(o, 80, -6, 42, 0.54, 13, at=(0.5, 0.44))
    light.highlight(c, o, 0.7, 0.66, 0.55, 0.6, 0.75, 5, name='Window on glass', edge=0.1, grad='x')
    light.meter(c, o, 0.27, 0.9, scene=1.3)
    return (c, o)


@scene
def earbuds_desk():
    from kit import parts
    start((1080, 1350))
    e = parts.earbuds('NAME')
    o = e['objs']
    shade.lived_in([x for x in o if x.name.startswith(('Case base', 'Lid', 'Bud'))], 0.15, 0.35, 0.2, 0.15)
    root = parts.hinge(o + [e['lid']], (0, 0, 0), 'Turn')
    root.rotation_euler.z = math.radians(-9)
    bpy.context.view_layer.update()
    sets.table(shade.scan('Desk', 'white_oak_veneer', 0.9, turn=90, tint='#7d5a3c', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#b9ae9d'), wall_gap=0.3)
    props.place(props.book(0.14, 0.2, 0.016, '#3f5149', seed=2), (-0.108, 0.13, 0), 30)
    props.place(props.mug(glaze='#c9bda6', clay='#7d5f45'), (0.092, 0.27, 0), 165)
    bm.world_colour((0.55, 0.6, 0.7), 0.35)
    lamp, d = bm.sun(30, 280, 5, 2, 4700)
    light.gobo_leaves(d, (0, 0.1, 0), distance=0.8, spread=1.1, count=260, clear=Vector((0, 0, 0.03)), clear_r=0.085, seed=11)
    light.softbox('Window', (-0.62, 0.1, 0.34), (0, 0, 0.03), 0.34, 0.44, 9.5, 6000, 0.45, grad='y')
    light.softbox('Top', (0.05, 0.02, 0.45), (0, 0, 0.02), 0.35, 0.22, 2.2, 5600, 0.8)
    light.softbox('Rim', (0.33, 0.28, 0.2), (0, 0.01, 0.03), 0.1, 0.34, 7, 4300, 0.6)
    c = cam.hero(o, 80, -5, 22, 0.6, 8, at=(0.5, 0.455))
    light.meter(c, o, 0.4, 1.2, scene=2.4)
    return (c, o)


@scene
def meadow_tube():
    from kit import nature
    start((1080, 1350))
    n = nature.meadow(clear=0.032, sun_el=30, sun_az=128, height=0.1)
    o = nature.stand(shade.lived_in(props.tube(brand='NAME'), 0.6, 0.6, 0.5), n, turn=-14, tilt=('Y', 3))
    nature.sun(n, 9, 4900, sky=1.1)
    c = cam.hero(o, 85, -4, 10, 0.5, 6.3, at=(0.5, 0.48))
    light.meter(c, o, 0.56, 1.7, scene=2.6)
    return (c, o)


@scene
def wood_serum():
    from kit import nature
    start((1080, 1350))
    n = nature.wood(clear=0.032, sun_el=30, sun_az=128)
    o = nature.stand(shade.lived_in(props.dropper(brand='NAME'), 0.5, 0.7, 0.5), n, turn=-8)
    nature.sun(n, 9, 4700, sky=1.5)
    c = cam.hero(o, 85, -4, 13, 0.46, 5.6, at=(0.5, 0.47))
    light.meter(c, o, 0.3, 1.7, scene=2.2)
    return (c, o)


@scene
def wood_rain():
    from kit import nature
    start((1080, 1350))
    n = nature.wood(clear=0.042, sun_el=28, sun_az=-126, palette=nature.LATE, wet=0.7, haze=0.014, seed=23)
    o = nature.stand(shade.lived_in(props.bottle(lines=[('NAME', 0.0165, 0.05), ('extra virgin olive oil', 0.0046, 0.035), ('first cold pressing', 0.0038, 0.027), ('500 ml', 0.0036, 0.009)]), 0.5, 0.7, 0.5), n, turn=4, sink=0.008)
    nature.sun(n, 7.5, 4900, sky=1.6)
    c = cam.hero(o, 70, 3, 8, 0.58, 5.6, at=(0.5, 0.47))
    light.meter(c, [x for x in o if x.name.startswith('Label')], 0.45, 1.6, scene=2.2)
    return (c, o)


@scene
def meadow_rock():
    from kit import nature
    start((1080, 1350))
    n = nature.meadow(clear=0.12, sun_el=32, sun_az=128, height=0.1, flowers=260)
    r, z = nature.boulder((0.27, 0.21, 0.12), 3)
    r.location.z = -0.035
    r.rotation_euler.z = 0.3
    bpy.context.view_layer.update()
    r2, _ = nature.boulder((0.15, 0.12, 0.08), 8)
    r2.location = (0.27, 0.2, -0.02)
    r2.rotation_euler.z = 1.1
    o = props.place(shade.lived_in(props.dropper(brand='NAME'), 0.5, 0.7, 0.5), (0, 0, z - 0.0365), -8)
    nature.sun(n, 9, 4900, sky=1.1)
    c = cam.hero(o, 85, -4, 11, 0.36, 6.3, at=(0.5, 0.44))
    light.meter(c, o, 0.3, 1.5, scene=2.4)
    return (c, o)


@scene
def ring_stone():
    from kit import goods
    start((1080, 1350))
    o = props.place(shade.lived_in(goods.ring(), 0.3, 0.5, 1, 0.3), turn=24)
    props.block('Stone', 0.3, 0.26, 0.03, 0.003, 0.002, shade.scan('Travertine', 'Travertine009', 0.16, bump=1.3, tint='#c9b7a0'), z=-0.03)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'white_rough_plaster', 0.9, tint='#a8917a'), z=-0.5)
    w.location.y = 0.3
    bm.world_colour((0.42, 0.5, 0.62), 0.35)
    lamp, d = bm.sun(34, 250, 7, 1.0, 4600)
    light.gobo_leaves(d, (0.0, 0.02, 0.01), distance=0.5, spread=0.5, count=170, clear=Vector((0, 0, 0.015)), clear_r=0.018, seed=4)
    c = cam.hero(o, 100, -4, 16, 0.42, 16, at=(0.5, 0.47))
    light.softbox('Sky card', (-0.1, -0.02, 0.16), (0, 0, 0.015), 0.1, 0.1, 5, 6000, 0.5)
    light.softbox('Warm card', (0.12, 0.06, 0.07), (0, 0, 0.015), 0.03, 0.1, 9, 4200, 0.5)
    [light.softbox('Fire', (x, y, z), (0, 0, 0.023), 0.014, 0.014, 420, 5600, 0.1, only=[a for a in o if a.name.startswith('Stone')]) for x, y, z in ((-0.05, -0.06, 0.11), (0.07, -0.03, 0.12), (0.01, 0.05, 0.13))]
    light.meter(c, o, 0.3, 2.5)
    return (c, o)


@scene
def lipstick_set():
    from kit import goods
    start((1080, 1350))
    L = shade.lived_in(goods.lipstick('#8e2230', brand='NAME'), 0.5, 1.2, 0.8, 0.4)
    cap = [x for x in L if x.name.startswith('Lipstick cap')]
    for x in cap:
        x.rotation_euler = (math.radians(-90), 0, math.radians(-38))
        x.location = (0.03, -0.004, 0.0099)
    o = props.place(L, (0, 0, 0), -10)
    props.block('Slab', 0.3, 0.22, 0.03, 0.003, 0.002, shade.scan('Travertine', 'Travertine009', 0.2, bump=1.3, tint='#d3bfae'), z=-0.03)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.2, tint='#a8695c'), z=-0.5)
    w.location.y = 0.3
    bm.world_colour((0.55, 0.6, 0.7), 0.35)
    lamp, d = bm.sun(34, 250, 6, 1.1, 4600)
    light.gobo_leaves(d, (0.0, 0.05, 0.04), distance=0.6, spread=0.7, count=170, clear=Vector((0, 0, 0.035)), clear_r=0.034, seed=6)
    light.softbox('Side', (-0.26, -0.06, 0.12), (0, 0, 0.035), 0.1, 0.46, 9, 5600, 0.8, grad='x')
    light.softbox('Rim', (0.22, 0.1, 0.12), (0, 0, 0.035), 0.06, 0.4, 7, 4600, 0.8)
    c = cam.hero(o, 100, -6, 13, 0.56, 11, at=(0.5, 0.5))
    light.meter(c, o, 0.1, 0.85, scene=1.5)
    return (c, o)


@scene
def iced_drink():
    from kit import goods
    start((1080, 1350))
    o = goods.tumbler('tea', r=0.035, h=0.128, ice=11, level=0.84, straw=False, seed=2)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#6f5136', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#8d9484'), 1.9, 1.1, 0.034, 0.6)
    s = props.place(props.orange(0.034, cut=False, seed=5), (0, 0, 0), 0, tilt=('X', 14))
    props.place(s, (0.082, 0.105, 0), 24, rest=True)
    bm.world_colour((0.7, 0.74, 0.8), 0.9)
    bm.sun(32, 238, 15, 1.2, 4900)
    c = cam.hero(o[:1], 85, 0, 10, 0.62, 8, at=(0.42, 0.43))
    light.softbox('Side', (-0.4, 0.1, 0.25), (0, 0, 0.05), 0.15, 0.4, 6, 5800, 0.5)
    light.softbox('Behind', (0.015, 0.24, 0.05), (0, 0, 0.052), 0.1, 0.095, 9, 5200, 0.9, grad='y', only=o)
    light.meter(c, o[:1], 0.16, 3, scene=0.8)
    return (c, o)


@scene
def flask_rock():
    from kit import nature, goods
    start((1080, 1350))
    n = nature.meadow(clear=0.15, sun_el=32, sun_az=126, height=0.11, flowers=150, dry=0.32)
    nature.wind(1)
    r, z = nature.boulder((0.36, 0.28, 0.2), 21)
    r.location.z = -0.05
    bpy.context.view_layer.update()
    for i, (x, y, s) in enumerate(((-0.3, 0.16, 0.15), (0.34, 0.3, 0.2), (0.23, -0.06, 0.08))):
        q, _ = nature.boulder((s, s * 0.8, s * 0.6), 30 + i, detail=6)
        q.location = (x, y, -0.02)
        q.rotation_euler.z = i * 1.3
    P = [[(-0.017, 0), (-0.0045, 0.019), (0.001, 0.0105), (-0.0016, 0.0105), (-0.0045, 0.0145), (-0.0125, 0.0025)], [(-0.0035, 0.001), (0.0065, 0.0165), (0.017, 0), (0.0128, 0.001), (0.0065, 0.0112), (0.0002, 0.0012)]]
    o = props.place(shade.lived_in(goods.flask('#2f5d50', 'NAME', 'TRAIL STEEL  750 ML', logo=P), 0.4, 0.9, 0.9, 0.8), (0, 0, z - 0.0515), -7)
    lamp, d = nature.sun(n, 10, 4700, 1.6, sky=1.2)
    c = cam.hero(o, 85, -5, 9, 0.54, 6.3, at=(0.5, 0.53))
    light.meter(c, o[:1], 0.115, 0.8, scene=1.7)
    return (c, o)


@scene
def chocolate_foil():
    from kit import goods
    start((1080, 1350))
    o = props.place(goods.chocolate(brand='NAME'), (0, 0, 0), 14)
    sets.table(shade.scan('Table', 'white_oak_veneer', 0.9, turn=90, tint='#54402f', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#6f6358'), wall_gap=0.3)
    bm.world_colour((0.55, 0.6, 0.7), 0.22)
    light.softbox('Window', (-0.42, 0.34, 0.3), (0, 0.02, 0), 0.34, 0.3, 16, 5400, 0.5, grad='x')
    light.softbox('Fill', (0.4, -0.1, 0.3), (0, 0.02, 0), 0.3, 0.3, 1.2, 5000, 0.8)
    c = cam.hero(o[:2], 90, -3, 34, 0.7, 7.1, at=(0.5, 0.52))
    light.meter(c, o[:2], 0.035, 0.5, scene=0.95)
    return (c, o)


@scene
def soap_stack():
    from kit import goods
    start((1080, 1350))
    a = goods.soap(brand='NAME', line='olive and sage  110 g', seed=1)
    b = goods.soap('#b9a184', band=False, seed=4, specks='#6b4a2c')
    d = goods.soap('#aeb79a', band=False, seed=7)
    props.place(d, (0.004, 0.004, 0), 12)
    props.place(b, (-0.002, 0, 0.0274), -9)
    props.place(a, (0.001, -0.001, 0.0548), 5)
    o = a + b + d
    props.block('Slab', 0.34, 0.24, 0.03, 0.003, 0.002, shade.scan('Travertine', 'Travertine009', 0.22, bump=1.3), z=-0.03)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'white_rough_plaster', 0.9, tint='#b9b29e'), z=-0.5)
    w.location.y = 0.3
    s = props.sprig(length=0.17, seed=3)
    props.place(s if isinstance(s, list) else [s], (0.085, 0.035, 0.004), 40)
    bm.world_colour((0.5, 0.57, 0.68), 0.4)
    lamp, dr = bm.sun(33, 248, 7, 1.2, 4700)
    light.gobo_leaves(dr, (0.0, 0.06, 0.04), distance=0.7, spread=0.8, count=200, clear=Vector((0, 0, 0.05)), clear_r=0.05, seed=9)
    c = cam.hero(o, 90, -4, 17, 0.6, 9, at=(0.5, 0.5))
    light.meter(c, o, 0.34, 1.4, scene=2.2)
    return (c, o)


@scene
def sunglasses_sun():
    from kit import goods
    start((1080, 1350))
    o = props.place(goods.sunglasses(brand='NAME'), (0, 0, 0), -24)
    props.block('Slab', 0.34, 0.3, 0.03, 0.003, 0.002, shade.scan('Travertine', 'Travertine009', 0.24, bump=1.3), z=-0.03)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#c98f6a'), z=-0.5)
    w.location.y = 0.42
    bm.world_colour((0.55, 0.62, 0.74), 0.5)
    lamp, dr = bm.sun(36, 238, 9, 0.9, 4800)
    light.gobo_leaves(dr, (0, 0.06, 0.02), distance=0.8, spread=0.8, count=170, clear=Vector((0, 0, 0.03)), clear_r=0.07, seed=5)
    light.softbox('Window', (-0.5, -0.5, 0.35), (0, 0, 0.03), 0.35, 0.35, 6, 5800, 0.5, grad='x')
    c = cam.hero(o, 85, -2, 14, 0.74, 10, at=(0.5, 0.52))
    light.meter(c, o, 0.1, 1.6, scene=1.7)
    return (c, o)


@scene
def living_room():
    from kit import room
    start((1080, 1350))
    o = props.place(room.lounge_chair('#8a6242', '#cfc4ae'), (0, 0, 0), -8)
    WY = 1.05
    sets.boards_floor(6.4, 5.4, 0.16, shade.scan('Floor oak', 'white_oak_veneer', 0.9, tint='#8a6a4a', bump=1.2, rough=0.05, each=True), seed=2, y0=-4.0)
    props.block('Under floor', 7, 6, 0.02, 0.001, 0.001, shade.soft_touch('Gap', '#2a1e14', 0.8), z=-0.045).location.y = -1.2
    w = props.block('Wall', 7, 0.06, 3.2, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 2.6, tint='#cfc6b6', bump=0.5), z=0)
    w.location.y = WY + 0.03
    k = props.block('Skirting', 7, 0.018, 0.09, 0.002, 0.002, shade.soft_touch('Skirt', '#d9d3c6', 0.45), z=0)
    k.location.y = WY - 0.009
    room.rug(1.9, 1.35, (0.05, -0.05))
    room.side_table((0.7, 0.22), wood='#8a6242')
    room.picture(0.46, 1.2, WY)
    room.curtain(-1.35, -0.45, 0.93)
    props.model('ceramic_vase_04', 0.25, (0.75, 0.27, 0.5), 20)
    for i, (tl, tr, ln) in enumerate(((-72, 10, 0.3), (-66, 160, 0.25), (-82, 260, 0.37))):
        props.place(props.sprig(length=ln, leaves=13, leaf=(0.026, 0.022), base='#6c7658', bloom=0.4, bend=0.45, seed=3 + i), (0.75, 0.27, 0.7), tr, ('Y', tl))
    props.place(props.book(0.17, 0.23, 0.026, '#6f7565', seed=2), (0.62, 0.15, 0.5), 14)
    props.place(props.mug(glaze='#d8cfbc', r=0.037, h=0.075), (0.62, 0.15, 0.526), 200)
    props.model('potted_plant_02', 0.92, (-0.72, 0.55, 0), 70)
    c = cam.hero(o, 58, -27, 13, 0.66, 4, at=(0.49, 0.45))
    bm.world_colour((0.55, 0.6, 0.7), 0.32)
    s = light.window((-2.3, -0.55, 1.55), (0.1, 0.25, 0.45), 1.1, 1.3, 38, 5400, bars=(2, 3), sun=(31, 254, 8.5))[-1]
    s.data.color = bm.kelvin(4400)
    s.data.angle = math.radians(1.2)
    light.softbox('Room bounce', (1.6, -2.6, 1.7), (0, 0, 0.45), 2.2, 1.6, 14, 5200, 0.6)
    light.meter(c, o, 0.24, scene=1.8)
    return (c, o)


@scene
def towels_shelf():
    from kit import textile
    start((1080, 1350))
    o = textile.towels(['#6f7a68', '#8d5b41', '#c4b79f', '#e9e2d5'], brand='NAME')
    o = props.place(o, (0, 0, 0), -14)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#a4825c', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.6, tint='#cfc7b8', bump=0.9), 1.8, 0.95, 0.036, 0.62)
    props.model('ceramic_vase_01', 0.2, (0.235, 0.17, 0), 30)
    for i, (tl, tr, ln) in enumerate(((-70, 150, 0.26), (-62, 215, 0.24))):
        props.place(props.sprig(length=ln, seed=5 + i), (0.235, 0.17, 0.185), tr, ('Y', tl))
    bm.world_colour((0.6, 0.67, 0.78), 0.45)
    bm.sun(32, 246, 7.0, 1.2, 4700)
    c = cam.hero(o, 85, 0, 15, 0.8, 8, at=(0.47, 0.47))
    light.meter(c, o[-6:], 0.42, 1.2, scene=2.0)
    return (c, o)


@scene
def knitwear():
    from kit import textile
    start((1080, 1350))
    o = textile.knits(['#4f5a4a', '#a4532f', '#ddd2bd'], brand='NAME')
    o = props.place(o, (0, 0, 0), 16)
    sets.table(shade.scan('Dark wood', 'dark_wood', 0.8, turn=90, bump=1.3, rough=0.05, worn=0.6), shade.scan('Wall', 'plastered_wall_04', 1.6, tint='#b9b1a4', bump=1.0), 1.8, 0.95, 0.036, 0.62)
    props.place(props.mug(glaze='#cfc6b4'), (-0.215, 0.1, 0), 60)
    bm.world_colour((0.6, 0.67, 0.78), 0.4)
    bm.sun(27, 112, 6.5, 1.4, 4400)
    c = cam.hero(o, 85, 0, 15, 0.78, 8, at=(0.53, 0.47))
    light.meter(c, o[-6:], 0.36, 1.2, scene=2.0)
    return (c, o)


@scene
def cookies():
    from kit import bake
    start((1080, 1350))
    o = bake.cookies(6, seed=2)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#6f5136', bump=2.2, rough=-0.16, coat=0.12, fine=2.2, worn=2), shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#a89f92', bump=1.0), 1.7, 0.95, 0.034, 0.45)
    props.place(props.mug(glaze='#ded6c6', drink='milk'), (0.115, 0.125, 0), 160)
    bm.world_colour((0.6, 0.67, 0.78), 0.36)
    bm.sun(34, 232, 6.5, 1.6, 4700)
    big = [q for q in o if q.name.startswith(('Cookie', 'Chunk'))]
    c = cam.hero(big, 90, 0, 15, 0.66, 8, at=(0.47, 0.5))
    cam.focus_on(c, [q for q in big if q.name.startswith('Cookie')][-1:])
    light.meter(c, big, 0.24, 1.2, scene=1.8)
    return (c, o)


@scene
def runner_shoe():
    from kit import shoe
    start((1350, 1080))
    o = shoe.runner(brand='NAME')
    props.place(o, (-0.14, 0, 0), 0)
    o = props.place(o, (0, 0, 0), -24)
    sets.table(shade.scan('Concrete', 'plastered_wall_04', 1.1, tint='#a9a59c', bump=1.4, worn=1), shade.scan('Wall', 'plastered_wall_04', 1.6, tint='#8fa09a', bump=1.0), 1.9, 1.0, 0.04, 0.55)
    bm.world_colour((0.6, 0.67, 0.78), 0.42)
    bm.sun(30, 235, 7.4, 1.0, 4700)
    c = cam.hero(o, 85, 0, 14, 0.84, 9, at=(0.5, 0.52))
    light.meter(c, o[:4], 0.44, 1.3, scene=2.2)
    return (c, o)


@scene
def kettle_kitchen():
    from kit import kitchen
    start((1080, 1350))
    o = props.place(kitchen.kettle(brand='NAME'), (0, 0, 0), 24)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#6f5136', bump=2.2, rough=-0.16, coat=0.12, fine=2.8, worn=1.2), None, 2.6, 2.4, 0.034, 0.86)
    sets.tile_wall(y=0.86, x=(-1.3, 1.3), z=(0, 1.2), tile=(0.15, 0.075), colour='#a9b0a0', seed=3, hand=2.2)
    props.place(props.mug(glaze='#c9bfae', drink='coffee'), (0.2, 0.2, 0), 200)
    pl = props.book(0.15, 0.21, 0.022, '#6d5a48')
    props.place(pl, (-0.3, 0.4, 0), 12)
    bm.world_colour((0.6, 0.67, 0.78), 0.3)
    bm.sun(27, 292, 5.6, 1.6, 4300)
    light.softbox('Window', (-0.8, -0.1, 0.4), (0, 0, 0.09), 0.4, 0.9, 12, 5800, 0.3, grad='x', only=o)
    light.softbox('Pane', (-1.1, -0.4, 0.9), (0, 0.86, 0.35), 0.8, 0.6, 7, 5600, 0.4)
    light.softbox('Strip', (0.55, 0.02, 0.22), (0, 0, 0.1), 0.07, 0.6, 26, 5600, 0.15, only=o)
    light.softbox('Back', (0.5, 0.72, 0.42), (0, 0, 0.05), 0.12, 0.5, 13, 4600, 0.3)
    c = cam.hero(o[:9], 85, 0, 9, 0.88, 10, at=(0.5, 0.46))
    light.meter(c, o[:9], 0.08, 0.9, scene=1.0)
    return (c, o)


@scene
def leather_bag():
    from kit import bag
    start((1080, 1350))
    o = props.place(bag.satchel(brand='NAME'), (0, 0, 0), 14)
    sets.table(shade.scan('Walnut', 'white_oak_veneer', 0.9, turn=90, tint='#4e3a2a', bump=1.5, rough=0.04, worn=1), shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#a39b8c', bump=1.0), 2.0, 1.15, 0.034, 0.62)
    bm.world_colour((0.6, 0.67, 0.78), 0.4)
    s, d = bm.sun(30, 236, 6.4, 1.4, 4500)
    light.window_shadow if 0 else None
    c = cam.hero(o, 85, 0, 9, 0.7, 8, at=(0.5, 0.47))
    light.meter(c, o, 0.13, 0.9, scene=1.3)
    return (c, o)


@scene
def standup_pouch():
    start((1080, 1350))
    o = props.place(props.bag('#2f3b34', 'NAME', kind='pouch', w=0.134, h=0.205, d=0.074, lumps=0.5, seed=3), (0, 0, 0), 14)
    sets.table(shade.scan('Travertine', 'Travertine009', 0.6, bump=1.3, rough=0.08, worn=0.6), shade.scan('Wall', 'plastered_wall_04', 1.5, tint='#b79f86', bump=1.1), 2.0, 1.15, 0.04, 0.62)
    props.beans(26, (0.1, 0.19, -0.1, -0.02), 5, avoid=[(0, -0.02, 0.085)])
    props.place(props.mug(glaze='#cfc4b2', drink='coffee'), (-0.185, 0.16, 0), 30)
    bm.world_colour((0.6, 0.67, 0.78), 0.4)
    bm.sun(33, 232, 6.6, 1.3, 4600)
    c = cam.hero(o, 85, 0, 9, 0.7, 8, at=(0.5, 0.48))
    light.meter(c, o[:1], 0.09, 1.0, scene=1.5)
    return (c, o)


@scene
def powder_compact():
    from kit import goods
    start((1080, 1350))
    L = shade.lived_in(goods.compact('#c98a6c', case='#3a2226', brand='NAME', open=99, seed=2), 0.4, 1.3, 0.7, 0.4)
    o = props.place(L, (0, 0, 0), 24)
    props.place(goods.powder_brush(seed=1), (0.052, -0.034, 0), 196)
    props.block('Slab', 0.34, 0.24, 0.03, 0.003, 0.002, shade.scan('Travertine', 'Travertine009', 0.22, bump=1.3, tint='#c9b7a6'), z=-0.03)
    w = props.block('Wall', 3, 0.04, 2, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.2, tint='#a58a7c'), z=-0.5)
    w.location.y = 0.34
    bm.world_colour((0.6, 0.65, 0.74), 0.55)
    bm.sun(38, 245, 6, 1.4, 4700)
    light.softbox('Side', (-0.3, -0.06, 0.16), (0, 0, 0.03), 0.14, 0.4, 6, 5600, 0.8, grad='x')
    c = cam.hero(o, 90, 0, 24, 0.74, 10, at=(0.5, 0.48))
    light.meter(c, o[3:4], 0.4, 2, scene=1.4)
    return (c, o)


@scene
def snow_flask():
    from kit import snow, goods
    start((1080, 1350))
    z = snow.field(clear=0.042, seed=4)
    P = [[(-0.017, 0), (-0.0045, 0.019), (0.001, 0.0105), (-0.0016, 0.0105), (-0.0045, 0.0145), (-0.0125, 0.0025)], [(-0.0035, 0.001), (0.0065, 0.0165), (0.017, 0), (0.0128, 0.001), (0.0065, 0.0112), (0.0002, 0.0012)]]
    o = props.place(shade.lived_in(goods.flask('#b4491c', 'NAME', 'TRAIL STEEL  750 ML', logo=P), 0.4, 0.9, 0.9, 0.8), (0, 0, z - 0.008), -7, tilt=('Y', 2.5))
    snow.crumbs(150, r0=0.05, seed=2, size=(0.0008, 0.0075))
    snow.firs(26, seed=1)
    for k, x in enumerate(o):
        if x.type == 'MESH' and (not x.name.startswith('Print')):
            snow.dusting(x, 420, seed=k)
    bm.world_colour((0.36, 0.5, 0.74), 0.9)
    bm.sun(17, 292, 9, 0.9, 3900)
    c = cam.hero(o, 85, 0, 7, 0.66, 6.3, at=(0.5, 0.51))
    light.meter(c, o[:1], 0.14, 1.4, scene=1.8)
    return (c, o)


@scene
def wooden_toy():
    from kit import parts
    start((1080, 1350))
    R = 0.0195
    o = []
    beech, paint = (shade.wood('Beech', '#c8955f', dark=0.62, along='X', rough=0.4, coat=0.12), shade.wood('Stain', '#7d8f6a', dark=0.7, along='X', rough=0.42, coat=0.08))
    walnut, maple = (shade.wood('Walnut', '#62381f', dark=0.45, along='Y', rough=0.36, coat=0.18), shade.wood('Maple', '#e0bd8a', dark=0.75, along='Y', rough=0.4, coat=0.08))
    o += [parts.sawn('Body', [(-0.082, 0.013, 0.006), (0.066, 0.013, 0.008), (0.066, 0.041, 0.015), (-0.082, 0.041, 0.008)], 0.054, beech, 0.0034)]
    o += [parts.sawn('Cab', [(0.004, 0.0407, 0.002), (0.052, 0.0407, 0.002), (0.044, 0.079, 0.012), (0.004, 0.079, 0.009)], 0.048, paint, 0.003, holes=[(0.026, 0.0615, 0.0095)], inside=maple)]
    o += [parts.sawn('Bed side', [(-0.08, 0.0407, 0.002), (0.001, 0.0407, 0.002), (0.001, 0.054, 0.003), (-0.08, 0.054, 0.006)], 0.006, paint, 0.0018) for _ in (0, 1)]
    o[-1].location.y, o[-2].location.y = (0.023, -0.023)
    for k, x in enumerate((-0.064, -0.04, -0.017)):
        g = props.revolve('Log', [(0, -0.0195), (0.0072, -0.0195), (0.0078, -0.0185), (0.0078, 0.0185), (0.0072, 0.0195), (0, 0.0195)], maple, 64, 40)
        g.data.transform(bm.Matrix.Rotation(math.pi / 2, 4, 'X'))
        g.location, g.rotation_euler.y = ((x, 0.0004 * k, 0.0492), k * 1.9)
        o.append(g)
    wh = []
    for k, (x, sd) in enumerate(((-0.052, -1), (0.04, -1), (-0.052, 1), (0.04, 1))):
        w = props.revolve('Wheel', [(0, -0.0072), (R - 0.003, -0.0072), (R - 0.0008, -0.0062), (R, -0.0042), (R, 0.0042), (R - 0.0008, 0.0062), (R - 0.003, 0.0072), (0.0146, 0.0072), (0.0138, 0.0061), (0.0126, 0.0061), (0.0118, 0.0072), (0.0062, 0.0072), (0.006, 0.009), (0.0046, 0.0101), (0, 0.0105)], walnut, 128, 40)
        w.data.transform(bm.Matrix.Rotation(-sd * math.pi / 2, 4, 'X'))
        w.location, w.rotation_euler = ((x, sd * (0.0356 + 0.0003 * k), R), (0, k * 1.37, sd * 0.006 * (k - 1)))
        wh.append(w)
    o += wh
    shade.lived_in(o, 0.5, 0.7, 0.6, 0.5)
    piv = bpy.data.objects.new('Truck', None)
    bpy.context.scene.collection.objects.link(piv)
    for q in o:
        q.parent = piv
    piv.rotation_euler.z = -0.62
    sets.boards_floor(w=3.0, d=2.6, bw=0.095, mat=shade.scan('Floor', 'white_oak_veneer', 0.55, tint='#6e4c31', bump=1.6, rough=0.02, worn=1.0, each=True), seed=3, y0=-1.2)
    w = props.block('Wall', 6, 0.04, 2.4, 0.001, 0.001, shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#c2b8a6', bump=0.8))
    w.location.y = 1.15
    k = props.block('Skirting', 6, 0.02, 0.09, 0.002, 0.002, shade.soft_touch('Skirt', '#ded7ca', 0.5))
    k.location.y = 1.12
    bm.world_colour((0.6, 0.67, 0.78), 0.42)
    bm.sun(24, 246, 6.2, 1.5, 4300)
    c = cam.hero(o, 85, 0, 13, 0.74, 5.6, at=(0.5, 0.43))
    light.meter(c, o, 0.19, 1.3, scene=1.3)
    return (c, o)


@scene
def hot_coffee():
    from kit import reveal
    start((1080, 1350))
    o = props.place(props.mug(glaze='#c9bfae', drink='coffee'), (0, 0, 0), 205)
    sets.table(shade.scan('Oak', 'white_oak_veneer', 0.9, turn=90, tint='#4a3424', bump=2.6, rough=-0.12, coat=0.08, fine=3.0, worn=0.9), shade.scan('Wall', 'plastered_wall_04', 1.4, tint='#4a5048'), 2.4, 1.6, 0.034, 0.6)
    bm.world_colour((0.55, 0.62, 0.74), 0.16)
    bm.sun(24, 318, 5.5, 1.4, 4000)
    light.softbox('Window', (-0.7, 0.25, 0.4), (0, 0, 0.08), 0.5, 0.7, 9, 5600, 0.4, grad='x')
    light.softbox('Back', (0.45, 0.75, 0.3), (0, 0, 0.12), 0.1, 0.45, 11, 4600, 0.3)
    c = cam.hero(o, 85, 0, 13, 0.56, 10, at=(0.44, 0.33))
    light.meter(c, o, 0.24, 1.6, scene=1.1)
    reveal.steam((0, 0, bm.bounds(o)[1].z - 0.012), r=0.028, height=0.17, lean=(0.03, 0), seed=5, density=0.55)
    return (c, o)


@scene
def lantern_night():
    from kit import camp, nature
    start((1080, 1350))
    n = nature.wood(clear=0.2, log=False, leaves=800, moss=0.7, palette=nature.LATE, wet=0.35, haze=0, sun_el=34, sun_az=55, trees=130)
    st = nature.boulder((0.3, 0.22, 0.12), seed=3, base='#77726a', moss=0.9, lichen=0.7)[0]
    st.location.z -= 0.04
    z = camp.rest(st, 0.043)
    o = props.place(camp.lantern(), (0, 0, z))
    g = camp.solid(o)
    camp.moonlit(n, 1.6, 0.17)
    c = cam.hero(g, 70, 0, 9, 0.52, 3.2, at=(0.5, 0.5))
    camp.fire(c, 0.13, 6.0)
    camp.tent(c, 0.88, 5.6)
    camp.cards((0, 0, z + 0.09), 0.8)
    camp.spill((0, 0, z + 0.09), 0.5, 0.35)
    shade.lived_in([x for x in g if x.name.startswith(('Body', 'Cap', 'Lid'))], 0.4, 0.6, 0.8, 0.5)
    light.meter(c, g, 0.075, 3.0, scene=0.45)
    return (c, g)


if __name__ == "__main__":
    which, folder = A[0], A[1]
    camera, product = SCENES[which]()  # every scene returns its camera and the objects that are the product
    if which not in ("desert", "water_rock", "street", "beach_overcast"):
        props.dust(product, 90 if "watch" in which else 220, seed=4, fibres=1)
    path = os.path.join(os.path.abspath(folder), which + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bm.render_still(path)
    finish.develop(path)
    print("DONE", path, bm.check(path))
