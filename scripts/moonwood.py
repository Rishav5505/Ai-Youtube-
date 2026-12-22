"""Blender 4.5 LTS. Local look development and acting study."""
import json
import bpy as b, math, random, sys, time
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

rng = random.Random(193)
args = sys.argv[sys.argv.index("--") + 1 :]
name = next((n for n in ("Milo", "Luna") if n in args), "Finn")
design = json.loads(Path("packages/moonwood_cast.json").read_text())[name]
out = Path("output/moonwood").resolve()
out.mkdir(parents=True, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.render.engine = "CYCLES"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 50 if "test" in args else 100
scene.render.fps = 24
scene.cycles.samples = 5 if "film" in args else 12
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.denoising_use_gpu = True
scene.render.use_persistent_data = True
prefs = b.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.refresh_devices()
for dev in prefs.devices:
    dev.use = dev.type == "OPTIX"
    print("DEVICE", dev.name, dev.type, dev.use)
if any(d.use for d in prefs.devices):
    scene.cycles.device = "GPU"
scene.world = b.data.worlds.new("Dusk")
scene.world.color = (0.055, 0.1, 0.21)
scene.view_settings.look = "AgX - Medium High Contrast"


def make(name, col, rough=0.55, tex=0, glow=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    c = tuple((i / 255) ** 2.2 for i in bytes.fromhex(col)) + (1,)
    bs.inputs["Base Color"].default_value = c
    bs.inputs["Roughness"].default_value = rough
    if glow:
        bs.inputs["Emission Color"].default_value = c
        bs.inputs["Emission Strength"].default_value = glow
    if tex:
        bs.inputs["Sheen Weight"].default_value = 0.24
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = tex
        n.inputs["Detail"].default_value = 3
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.012
        link(n.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


fur = make("Cinnamon guard hairs", design["coat"], tex=100)
cream = make("Vanilla down", "FFE3BB", tex=90)
rust = make("Socks", "5D2623", tex=85)
pink = make("Ear velvet", "D56460", tex=42)
dark = make("Brows", "351523")
nose = make("Nose", "2B1621", 0.32, 42)
eye = make("Cornea", "100A18", 0.12)
iris = make("Amber", "914122", 0.21)
shine = make("Catchlight", "FFFBDA", glow=2)
cloth = make("Woven scarlet", design["scarf"], tex=140)
gold = make("Honey piping", "FFAA30", 0.28, 14)
blue = make("Midnight teal wool", design["tunic"], tex=86)
light = make("Firefly", "FFAD2E", glow=14)


def attach(o, m, parent=None):
    if parent:
        o.parent = parent
    if m:
        o.data.materials.append(m)
    if o.type == "MESH":
        for f in o.data.polygons:
            f.use_smooth = True
    return o


def joint(name, pos, parent=None):
    o = b.data.objects.new(name, None)
    b.context.collection.objects.link(o)
    o.location = pos
    return attach(o, None, parent)


def blob(pos, size, m, parent=None, r=(0, 0, 0)):
    b.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=pos)
    o = b.context.object
    o.scale = size
    o.rotation_euler = r
    return attach(o, m, parent)


def loft(name, rows, m, parent=None):
    vs = []
    fs = []
    n = 32
    for i, (x, y, z, w, d) in enumerate(rows):
        for j in range(n):
            a = j * 2 * pi / n
            vs.append((x + w * cos(a), y + d * sin(a), z))
            if i:
                k = (i - 1) * n + j
                l = (i - 1) * n + (j + 1) % n
                fs.append((k, l, l + n, k + n))
    mesh = b.data.meshes.new(name)
    mesh.from_pydata(vs, [], fs)
    o = b.data.objects.new(name, mesh)
    b.context.collection.objects.link(o)
    o.modifiers.new("Silhouette", "SUBSURF").render_levels = 2
    return attach(o, m, parent)


def stroke(points, m, width, parent=None):
    c = b.data.curves.new("sweep", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = width
    c.bevel_resolution = 3
    sp = c.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for p, pt in zip(sp.bezier_points, points):
        p.co = pt[:3]
        p.radius = pt[3] if len(pt) > 3 else 1
        p.handle_left_type = p.handle_right_type = "AUTO"
    o = b.data.objects.new("sweep", c)
    b.context.collection.objects.link(o)
    return attach(o, m, parent)


root = joint(name + " / spine", (0, 0, 0))
head = joint(name + " / neck", (0, -0.05, 1.73), root)
tail = joint(name + " / tail", (0, 0.29, 0.48), root)
if name == "Finn":
    brush = stroke(
        [
            (0, 0, 0, 0.22),
            (0.62, 0.18, -0.13, 0.82),
            (1.07, 0.14, 0.1, 1),
            (1.34, 0.05, 0.57, 0.76),
            (1.26, 0.06, 0.99, 0.01),
        ],
        fur,
        0.34,
        tail,
    )
    b.context.view_layer.objects.active = brush
    brush.select_set(True)
    b.ops.object.convert(target="MESH")
    brush = b.context.object
    brush.data.materials.append(cream)
    for f in brush.data.polygons:
        f.use_smooth = True
        if f.center.z > 0.41 + 0.04 * sin(f.center.y * 32):
            f.material_index = 1
    brush.select_set(False)
elif name == "Milo":
    stroke(
        [
            (0, 0, 0, 0.8),
            (0.57, 0.16, -0.33),
            (1, 0.12, -0.19),
            (1.07, 0.1, 0.22),
            (0.92, 0.06, 0.29, 0.1),
        ],
        pink,
        0.036,
        tail,
    )
loft(
    "Tunic",
    [
        (0, 0, 0.26, 0.01, 0.01),
        (0, 0, 0.35, 0.39, 0.29),
        (0, 0, 0.6, 0.51, 0.4),
        (0, 0, 1.14, 0.38, 0.3),
        (0, 0, 1.3, 0.12, 0.12),
    ],
    blue,
    root,
)
for i in range(3):
    blob((0, -0.39 + i * 0.024, 0.62 + i * 0.145), (0.035, 0.035, 0.035), gold, root)
eyes = []
ears = []
brows = []
arms = []
for s in [-1, 1]:
    blob((s * 0.23, 0, 0.29), (0.172, 0.165, 0.285), rust, root)
    blob((s * 0.24, -0.085, 0.132), (0.207, 0.28, 0.135), rust, root)
    arm = joint("Shoulder", (s * 0.35, 0, 1.02), root)
    arms.append(arm)
    if name != "Luna":
        blob((0, 0, -0.18), (0.147, 0.16, 0.285), blue, arm)
        blob((0, -0.01, -0.4), (0.145, 0.15, 0.08), gold, arm)
        blob((0, -0.035, -0.51), (0.128, 0.14, 0.16), rust, arm)
        blob((-s * 0.09, -0.12, -0.47), (0.07, 0.07, 0.1), rust, arm)
    else:
        for j in range(4):
            blob(
                (s * (0.06 + j * 0.059), -0.064, -0.24 + j * 0.022),
                (0.108, 0.152, 0.39 - j * 0.039),
                fur if j % 2 else blue,
                arm,
                (0, -s * 0.3, 0),
            )
for i in range(3):
    blob((0, -0.03, 1.1 + i * 0.075), (0.49, 0.432, 0.137), cloth, root, (0, 0.12 * (-1) ** i, 0))
stroke(
    [(-0.27, -0.33, 1.15), (-0.43, -0.36, 1.05), (-0.63, -0.31, 0.82), (-0.85, -0.25, 0.88, 0.1)],
    cloth,
    0.109,
    root,
)
blob((-0.255, -0.427, 1.1), (0.096, 0.039, 0.096), gold, root)
blob((-0.252, -0.46, 1.1), (0.056, 0.023, 0.056), blue, root)
loft(
    "Fox skull",
    [
        (0, 0, -0.57, 0.02, 0.02),
        (0, 0, -0.52, 0.46, 0.36),
        (0, -0.02, -0.25, 0.78, 0.57),
        (0, 0, 0.02, 0.73, 0.604),
        (0, 0.03, 0.42, 0.586, 0.485),
        (0, 0.04, 0.61, 0.285, 0.22),
        (0, 0.04, 0.63, 0.01, 0.01),
    ],
    fur,
    head,
)
for s in [-1, 1]:
    ear = joint("Pinna", (s * 0.42, 0, 0.3), head)
    ears.append(ear)
    if name == "Finn":
        for m, y, scale in [(fur, 0, 1), (pink, -0.123, 0.72)]:
            loft(
                "Ear",
                [
                    (s * x, y + d, z * scale, w * scale, h * scale)
                    for x, d, z, w, h in [
                        (0, 0, -0.15, 0.18, 0.11),
                        (0.02, 0, 0.11, 0.303, 0.19),
                        (0.16, 0, 0.51, 0.17, 0.1),
                        (0.235, 0.02, 0.76, 0.055, 0.038),
                        (0.24, 0.02, 0.78, 0.001, 0.001),
                    ]
                ],
                m,
                ear,
            )
    elif name == "Milo":
        blob((s * 0.15, 0, 0.17), (0.36, 0.14, 0.37), fur, ear)
        blob((s * 0.15, -0.052, 0.17), (0.278, 0.118, 0.285), pink, ear)
    else:
        blob((s * 0.31, -0.42, 0.007), (0.376, 0.146, 0.375), cream, head)
        stroke([(0, 0, 0), (0.159 * s, 0, 0.08, 0.77), (0.28 * s, 0, 0.275, 0.01)], fur, 0.122, ear)
    blob((s * 0.349, -0.344, -0.267), (0.401, 0.24, 0.222), cream, head, (0, -s * 0.21, 0))
    if name == "Finn":
        for j in range(3):
            stroke(
                [
                    (s * 0.47, -0.296, -0.32 + j * 0.086),
                    (s * 0.67, -0.207, -0.339 + j * 0.077, 0.76),
                    (s * (0.75 + j * 0.052), -0.12, -0.31 + j * 0.122, 0.01),
                ],
                cream if j < 2 else fur,
                0.118,
                head,
            )

    pivot = joint("Blink", (s * 0.315, -0.491, 0.015), head)
    eyes.append(pivot)
    blob((0, 0, 0), (0.19, 0.106, 0.232), dark, pivot)
    blob((0, -0.015, -0.012), (0.179, 0.106, 0.207), cream, pivot)
    blob((-s * 0.012 - 0.018, -0.059, -0.012), (0.146, 0.099, 0.178), iris, pivot)
    blob((-s * 0.017 - 0.019, -0.086, 0.004), (0.129, 0.091, 0.166), eye, pivot)
    for dx, dz, w in [(-0.05, 0.083, 0.038), (0.055, 0.024, 0.014)]:
        blob((dx, -0.17, dz), (w, 0.012, w), shine, pivot)
    brows.append(
        stroke(
            [
                (s * 0.19, -0.526, 0.245, 0.25),
                (s * 0.28, -0.498, 0.303),
                (s * 0.434, -0.376, 0.276, 0.06),
            ],
            rust,
            0.036,
            head,
        )
    )
    if name != "Luna":
        blob((s * 0.124, -0.572, -0.234), (0.205, 0.164, 0.129), cream, head)
        for j in range(3):
            blob(
                (s * (0.19 + j * 0.029), -0.719 + j * 0.013, -0.229 + 0.02 * (j % 2)),
                (0.009, 0.009, 0.009),
                rust,
                head,
            )
    if name == "Milo":
        for j in range(3):
            stroke(
                [
                    (s * 0.21, -0.69, -0.227),
                    (s * 0.39, -0.71, -0.21 - 0.033 * j),
                    (s * 0.6, -0.68, -0.18 - 0.075 * j, 0.01),
                ],
                rust,
                0.006,
                head,
            )
if name != "Luna":
    blob((0, -0.716, -0.147), (0.123, 0.083, 0.078), nose, head)
    stroke(
        [(-0.15, -0.65, -0.315, 0.02), (0, -0.69, -0.354), (0.15, -0.65, -0.315, 0.02)],
        dark,
        0.015,
        head,
    )
else:
    loft(
        "Bill",
        [
            (0, -0.77, -0.31, 0.001, 0.001),
            (0, -0.72, -0.18, 0.095, 0.099),
            (0, -0.615, -0.076, 0.138, 0.166),
            (0, -0.61, -0.052, 0.023, 0.025),
        ],
        gold,
        head,
    )
for i in range(3):
    stroke(
        [
            (-0.19 + i * 0.12, -0.13, 0.48),
            (i * 0.11, -0.09, 0.62, 0.78),
            (0.18 + i * 0.073, -0.09, 0.745 - i * 0.056, 0.01),
        ],
        fur,
        0.12,
        head,
    )


def lamp(name, pos, c, power, size, target=None):
    d = b.data.lights.new(name, "AREA" if target else "POINT")
    d.energy = power
    d.color = c
    o = b.data.objects.new(name, d)
    b.context.collection.objects.link(o)
    o.location = pos
    if target:
        d.shape = "DISK"
        d.size = size
        o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    else:
        d.shadow_soft_size = size
    return o


def ground():
    moss = make("Moss", "36715B", tex=72)
    bark = make("Bark", "253448", tex=22)
    green = make("Fern", "609F58", tex=14)
    jade = make("Jade", "1B8376", tex=23)
    cap = make("Cap", "FC7752", tex=40)
    aqua = make("Glow", "46FFE8", glow=2)
    blob((0, 0, -0.44), (6, 5, 0.45), moss)
    for i in range(37):
        x, y = rng.uniform(-12, 12), rng.uniform(3, 14)
        w = rng.uniform(0.18, 0.77)
        stroke([(x, y, -2, 1.7), (x, y, 1), (x + rng.uniform(-2, 2), y, 6), (x, y, 13)], bark, w)
        blob((x, y, 6 + rng.random() * 3), (2, 1.6, 1.5), jade)
    for i in range(72):
        x, y, z = rng.uniform(-7, 7), rng.uniform(1.9, 8), rng.uniform(0.2, 4.5)
        r = rng.uniform(0.008, 0.04)
        blob((x, y, z), (r, r, r), light if i % 4 else aqua)
    for i in range(58):
        x, y = rng.choice([-1, 1]) * rng.uniform(1.2, 4), rng.uniform(-1.9, 3)
        blob((x, y, -0.09), (0.57, 0.46, 0.24), moss)
        for k in range(4):
            a = rng.random() * 6.28
            h = rng.uniform(0.15, 0.55)
            stroke(
                [
                    (x, y, 0, 0.24),
                    (x + 0.19 * cos(a), y + 0.19 * sin(a), h * 0.8),
                    (x + 0.4 * cos(a), y + 0.4 * sin(a), h, 0.01),
                ],
                green if k % 2 else jade,
                0.07,
            )
    for x, y, h in [
        (-1.26, -0.28, 0.48),
        (-1.65, -0.09, 0.66),
        (-1.56, -0.48, 0.31),
        (1.6, -0.16, 0.36),
        (1.97, -0.13, 0.56),
    ]:
        blob((x, y, h / 2), (0.068, 0.068, h / 2), cream)
        blob((x, y, h), (0.26, 0.26, 0.087), aqua)
        blob((x, y, h + 0.07), (0.28, 0.28, 0.14), cap)
        for j in range(7):
            blob((x + 0.194 * cos(j), y + 0.194 * sin(j), h + 0.165), (0.032, 0.032, 0.021), cream)
        lamp("Glow", (x, y - 0.08, h - 0.11), (0.2, 1, 0.85), 3, 0.2)


ground()
lamp("Sky", (-4, -4, 6), (1, 0.72, 0.48), 650, 4, (0, 0, 1))
lamp("Rim", (2, 2, 4), (0.28, 0.65, 1), 1100, 3, (0, 0, 1.4))
lamp("Bounce", (2, -3, 2.5), (0.36, 0.65, 1), 135, 3, (0, 0, 1))
lamp("Grove", (-1, 4, 3), (0.14, 0.66, 1), 435, 2)
bug = joint("Wisp", (0, 0, 0))
blob((0, 0, 0), (0.063, 0.063, 0.076), light, bug)
wings = [
    blob((s * 0.064, 0, 0.064), (0.079, 0.023, 0.032), shine, bug, (0, -s * 0.42, 0))
    for s in [-1, 1]
]
lamp("Lantern", (0, 0, 0), (1, 0.37, 0.055), 19, 0.16).parent = bug
b.ops.object.camera_add()
cam = b.context.object
scene.camera = cam
cam.data.lens = 38
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 1.5
scene.use_nodes = True
nodes = scene.node_tree.nodes
links = scene.node_tree.links
glare = nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.quality = "MEDIUM"
links.new(nodes.get("Render Layers").outputs[0], glare.inputs[0])
links.new(glare.outputs[0], nodes.get("Composite").inputs[0])


def animate(frame):
    t = frame / 24
    u = min(1, t / 3)
    u = u * u * (3 - 2 * u)
    bug.location = (
        -1.23 + 0.48 * u + 0.157 * sin(t * 4),
        -0.74 - 0.22 * u,
        1.38 + 0.72 * u + 0.14 * sin(t * 5),
    )
    for s, w in zip([-1, 1], wings):
        w.rotation_euler.y = s * sin(42 * t) * 0.84
    root.rotation_euler.z = -0.18
    head.location.z = 1.73 + 0.019 * sin(t * 4)
    head.rotation_euler = (
        0.03 + 0.19 * u + 0.044 * sin(t * 4),
        -0.105 + 0.18 * sin(2 * t),
        -0.41 + 0.23 * u + 0.08 * cos(4 * t),
    )
    for j, o in enumerate(ears):
        o.rotation_euler.y = (j - 0.5) * (0.22 + 0.36 * math.exp(-55 * (t - 1.3 - j * 0.12) ** 2))
    for o in eyes:
        o.scale.z = 1 - 0.96 * math.exp(-170 * (t - 0.917) ** 2)
    for j, o in enumerate(brows):
        o.location.z = 0.05 * u + 0.022 * sin(t * 3 + j)
    arms[0].rotation_euler = (-0.26 - 1.34 * u, 0.24 + 0.3 * u, -0.83 * u)
    arms[1].rotation_euler = (-0.2, -0.22 - 0.07 * sin(t * 3), 0)
    tail.rotation_euler = (0.08, 0.12 * sin(4 * t), 0.27 * sin(2 * t))
    cam.location = (-1.35 + 1.77 * u, -6.28 + 0.46 * u, 1.52 + 0.33 * u)
    target = Vector((-0.18, -0.26, 1.46 + 0.04 * u))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (Vector((0, -0.59, 1.73)) - cam.location).length


scene.frame_start = 1
scene.frame_end = 72
animate(34)
if "sheet" in args:
    for obj in [bug, *bug.children]:
        obj.hide_render = True
    scene.render.resolution_x = 896
    scene.render.resolution_y = 1152
    scene.cycles.samples = 8
    cam.location = (0, -6.6, 1.52)
    cam.rotation_euler = (Vector((0, 0, 1.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 53
    cam.data.dof.focus_distance = 6.25
    head.rotation_euler = (0, 0, 0)
    for arm in arms:
        arm.rotation_euler.x = -0.16
    for j, a in enumerate([0, 0.9, 2.52]):
        root.rotation_euler.z = a
        scene.render.filepath = str(out / f"{name}-{j}.png")
        b.ops.render.render(write_still=True)
    root.rotation_euler.z = 0
    b.ops.wm.save_as_mainfile(filepath=str(out / (name + "-reference.blend")))
elif "save" in args:
    for i in range(1, 73):
        animate(i)
        for obj in [root, head, tail, cam, bug, *wings, *arms, *eyes, *ears, *brows]:
            for attr in ["location", "rotation_euler", "scale"]:
                obj.keyframe_insert(data_path=attr, frame=i)
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=i)
    b.ops.wm.save_as_mainfile(filepath=str(out / "Finn-acting.blend"))
for f in [] if "sheet" in args else range(1, 73) if "film" in args else [34]:
    path = out / (f"final{f:04}.png" if "film" in args else "look.png")
    if "film" in args and path.exists():
        continue
    if "bench" in args and f > 3:
        break
    if "save" in args:
        scene.frame_set(f)
    animate(f)
    scene.render.filepath = str(path)
    start = time.monotonic()
    b.ops.render.render(write_still=True)
    print("SECONDS", time.monotonic() - start, flush=True)
