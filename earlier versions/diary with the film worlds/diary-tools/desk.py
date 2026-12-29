"""The open notebook with blank pages on Ajra and Tashfeen's desk, seen from the Kumoo camera.

  ../render/turn.sh small ./run.sh desk.py <out> look [size]     quick look
  ../render/turn.sh big   ./run.sh desk.py <out> final           still.exr, 2720 square
  ../render/turn.sh small ./run.sh desk.py <out> sun             sun.exr: where the window's sun falls on the page plane
Then: python3 post.py <out>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kumo import *

OUT, MODE = args()[0], args()[1]
SIZE = int(args()[2]) if len(args()) > 2 else {"look": 640, "final": 2720, "sun": 512}[MODE]
os.makedirs(OUT, exist_ok=True)
W, H = 5.0, 7.0
SUN = Vector((0.66, -0.5, -0.9)).normalized()
S = np.concatenate([np.linspace(0, 1.2, 40), np.linspace(1.24, W, 60)])
g = np.random.default_rng(4)


def rest(s):
    return 1.02 * np.exp(-s / 0.42) - 0.028


def curve():
    a = rest(S); ds = np.diff(S); m = (a[1:] + a[:-1]) / 2
    return np.concatenate([[0], np.cumsum(np.cos(m) * ds)]), 0.2 + np.concatenate([[0], np.cumsum(np.sin(m) * ds)])


def nodes(m):
    t = m.node_tree
    return t, next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), t.nodes.new, t.links.new


def bump(m, scale, strength, dist, detail=4, stretch=None, coord="Object"):
    t, b, n, l = nodes(m)
    no, bp, tc, mp = n("ShaderNodeTexNoise"), n("ShaderNodeBump"), n("ShaderNodeTexCoord"), n("ShaderNodeMapping")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, detail
    if stretch: mp.inputs["Scale"].default_value = stretch
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, dist
    l(tc.outputs[coord], mp.inputs[0]); l(mp.outputs[0], no.inputs["Vector"]); l(no.outputs[0], bp.inputs["Height"]); l(bp.outputs[0], b.inputs["Normal"])
    return no


def grid(name, us, vs, f, mat):
    V = [f(u, v) for v in vs for u in us]; n = len(us)
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(vs) - 1) for i in range(n - 1)]
    o = link(mesh_object(name, V, F, mat)); uv = o.data.uv_layers.new()
    uv.data.foreach_set("uv", np.array([(us[k % n], 1 - vs[k // n]) for p in F for k in p], dtype=np.float32).ravel())
    return o


def lathe(name, prof, mat, at=(0, 0, 0), k=96, rot=None):
    p = np.asarray(prof, float); a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    V = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], k, 1)], 2).reshape(-1, 3)
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(p) - 1) for j in range(k)]
    o = link(mesh_object(name, V, F, mat)); o.matrix_world = Matrix.Translation(at) @ (rot or Matrix.Identity(4))
    return o


def smooth(pts, n=80):
    """Rounded profile through the points."""
    p = np.asarray(pts, float); q = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, max(2, n // len(p)), endpoint=False):
            a, b, c, d = q[i - 1 : i + 3]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out + [p[-1]])


# ---------------------------------------------------------------- book

def book():
    paper = plain("paper", lin("#faf7f2"), rough=0.85)
    bump(paper, 420, 0.12, 0.01, coord="UV")
    edge = plain("edges", lin("#efe6d6"), rough=0.9)
    t, b, n, l = nodes(edge)
    tc, mp, no, mix = n("ShaderNodeTexCoord"), n("ShaderNodeMapping"), n("ShaderNodeTexNoise"), n("ShaderNodeMix")
    mp.inputs["Scale"].default_value = (0.6, 60, 1); mix.data_type = "RGBA"
    mix.inputs[6].default_value, mix.inputs[7].default_value = lin("#a08d78"), lin("#fbf4e6")
    l(tc.outputs["UV"], mp.inputs[0]); l(mp.outputs[0], no.inputs["Vector"]); l(no.outputs[0], mix.inputs[0]); l(mix.outputs[2], b.inputs["Base Color"])
    x, z = curve(); k = len(S); us, vs = np.linspace(0, 1, k), np.linspace(0, 1, 10)
    ix = lambda u: int(round(u * (k - 1))); flare = lambda v: 0.05 * (1 - v) ** 1.5
    for s in (1, -1):
        for y in (-H / 2, H / 2):
            grid("edge", us, vs, lambda u, v: (s * (x[ix(u)] + flare(1 - v) * u), y, 0.1 + (z[ix(u)] - 0.112) * (1 - v)), edge)
        grid("edge", np.linspace(0, 1, 30), vs, lambda u, v: (s * (x[-1] + flare(1 - v)), (u - 0.5) * H, 0.1 + (z[-1] - 0.112) * (1 - v)), edge)
        grid("page", us, np.linspace(0, 1, 36), lambda u, v: (s * x[ix(u)], (0.5 - v) * H, z[ix(u)] + 0.004), paper)
    cloth = plain("cloth", lin("#8a1420"), rough=0.92, sheen=0.4)
    t, b, n, l = nodes(cloth)     # a plain weave
    tc, bp = n("ShaderNodeTexCoord"), n("ShaderNodeBump"); prev = None
    for d in ("X", "Y"):
        w = n("ShaderNodeTexWave"); w.bands_direction = d; w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 0.6; w.inputs["Detail"].default_value = 3
        l(tc.outputs["Object"], w.inputs["Vector"])
        if prev:
            m = n("ShaderNodeMath"); m.operation = "ADD"; l(prev, m.inputs[0]); l(w.outputs[1], m.inputs[1]); prev = m.outputs[0]
        else: prev = w.outputs[1]
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.02
    l(prev, bp.inputs["Height"]); l(bp.outputs[0], b.inputs["Normal"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.055)); c = bpy.context.object
    c.scale = (2 * x[-1] + 0.5, H + 0.36, 0.09); bpy.ops.object.transform_apply(scale=True)
    m = c.modifiers.new("b", "BEVEL"); m.width, m.segments = 0.045, 4; c.data.materials.append(cloth)


def desk():
    bpy.ops.mesh.primitive_plane_add(size=60); o = bpy.context.object
    m = plain("teak", (1, 1, 1, 1), rough=0.42, coat=0.12); m_t, b, n, l = nodes(m)
    b.inputs["Coat Roughness"].default_value = 0.3
    tc, mp, mp2, grain, fine, brick = n("ShaderNodeTexCoord"), n("ShaderNodeMapping"), n("ShaderNodeMapping"), n("ShaderNodeTexNoise"), n("ShaderNodeTexNoise"), n("ShaderNodeTexBrick")
    mp.inputs["Scale"].default_value, mp2.inputs["Scale"].default_value = (0.09, 1.15, 1), (1.6, 46, 1)
    mp.inputs["Location"].default_value = (3.1, 1.7, 0)
    for q in (mp, mp2): l(tc.outputs["Object"], q.inputs[0])
    mp3 = n("ShaderNodeMapping"); mp3.inputs["Location"].default_value = (6.2, 1.1, 0); l(tc.outputs["Object"], mp3.inputs[0]); l(mp3.outputs[0], brick.inputs["Vector"]); l(mp.outputs[0], grain.inputs["Vector"]); l(mp2.outputs[0], fine.inputs["Vector"])
    grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value, grain.inputs["Distortion"].default_value = 1.7, 7, 1.1
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 1.8, 5
    brick.inputs["Scale"].default_value, brick.inputs["Brick Width"].default_value, brick.inputs["Row Height"].default_value = 1, 23, 3.3
    brick.inputs["Mortar Size"].default_value, brick.inputs["Mortar Smooth"].default_value = 0.014, 0.6
    brick.inputs["Color1"].default_value, brick.inputs["Color2"].default_value, brick.inputs["Mortar"].default_value = (1, 1, 1, 1), (0.82, 0.78, 0.74, 1), (0.12, 0.07, 0.05, 1)
    ramp = n("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.3, lin("#6d3a1c"); e[1].position, e[1].color = 0.7, lin("#b0713d")
    q = ramp.color_ramp.elements.new(0.48); q.color = lin("#91562c")
    l(grain.outputs[0], ramp.inputs[0])
    mr = n("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value = 0.35, 0.6, 0.8
    l(fine.outputs[0], mr.inputs[0]); prev = ramp.outputs[0]
    mp4, pore, pr = n("ShaderNodeMapping"), n("ShaderNodeTexNoise"), n("ShaderNodeMapRange")      # short dark pores along the grain
    mp4.inputs["Scale"].default_value = (2.6, 70, 1); l(tc.outputs["Object"], mp4.inputs[0]); l(mp4.outputs[0], pore.inputs["Vector"]); pore.inputs["Scale"].default_value, pore.inputs["Detail"].default_value = 1.5, 3
    pr.inputs[1].default_value, pr.inputs[2].default_value, pr.inputs[3].default_value = 0.34, 0.45, 0.62; l(pore.outputs[0], pr.inputs[0])
    for src in (mr.outputs[0], pr.outputs[0], brick.outputs[0]):
        k = n("ShaderNodeMix"); k.data_type, k.blend_type = "RGBA", "MULTIPLY"; k.inputs[0].default_value = 1
        l(prev, k.inputs[6]); l(src, k.inputs[7]); prev = k.outputs[2]
    l(prev, b.inputs["Base Color"]); bp = n("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.3, 0.03
    l(prev, bp.inputs["Height"]); l(bp.outputs[0], b.inputs["Normal"]); o.data.materials.append(m)


# ---------------------------------------------------------------- things on the desk

def dolls():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../render/film/sets/couple.blend")
    with bpy.data.libraries.load(f) as (a, b): b.objects = ["DOLL_SPIDER", "DOLL_KITTY"]
    for name, at, turn, scale, tilt in (("DOLL_SPIDER", (-6.35, 2.9, 0), 22, 8.7, -3), ("DOLL_KITTY", (6.15, 2.95, 0), -22, 7.0, 2)):
        o = link(bpy.data.objects[name])
        o.parent = None
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(-8), 4, "X") @ Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Scale(scale, 4)


def marigold(seed, color):
    """A full head: many frilled petals from the rim to the middle."""
    r = np.random.default_rng(seed); V, F, C = [], [], []
    rings = [(24, 0.5, 4, 0.0), (25, 0.49, 17, 0.04), (24, 0.45, 30, 0.08), (22, 0.4, 42, 0.12), (19, 0.33, 53, 0.15), (16, 0.27, 63, 0.18), (12, 0.2, 73, 0.2), (8, 0.14, 82, 0.22)]
    for n, L, lift, z in rings:
        off = r.uniform(0, 6)
        for i in range(n):
            a = off + (i + r.normal(0, 0.16)) / n * 2 * np.pi; e = math.radians(lift + r.normal(0, 7)); Ln = L * r.uniform(0.88, 1.1); w = Ln * r.uniform(0.25, 0.33)
            ca, sa = math.cos(a), math.sin(a); base = len(V); ph = r.uniform(0, 6)
            for iu in range(9):
                u = iu / 8; ang = e + 0.75 * u * u * (1 if lift < 50 else -0.35)
                for iv in range(11):
                    v = iv / 5 - 1; ww = w * math.sin(math.pi * min(0.5, 0.1 + 0.5 * u)) * (1 - 0.16 * u**4)
                    frill = 0.03 * u**3 * math.sin(v * 5.5 + ph) + 0.012 * u**3 * math.sin(v * 11 + 2 * ph); cup = 0.10 * v * v * u * (1 - 0.6 * u)
                    d = u * Ln * (1 - 0.24 * v * v * u + 0.03 * u * math.cos(v * 9 + ph)); rr = 0.03 + d * math.cos(ang); zz = z + d * math.sin(e + 0.4 * u * u) + frill + cup
                    V.append((rr * ca - v * ww * sa, rr * sa + v * ww * ca, zz)); C.append(0.5 + 0.5 * u + r.normal(0, 0.01))
            F += [(base + p * 11 + q, base + p * 11 + q + 1, base + (p + 1) * 11 + q + 1, base + (p + 1) * 11 + q) for p in range(8) for q in range(10)]
    m = plain("marigold", lin(color), rough=0.65, sss=0.0)
    t, b, n, l = nodes(m); out = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); tr, mix = n("ShaderNodeBsdfTranslucent"), n("ShaderNodeMixShader")
    tr.inputs[0].default_value = lin(color); mix.inputs[0].default_value = 0.35; l(b.outputs[0], mix.inputs[1]); l(tr.outputs[0], mix.inputs[2]); l(mix.outputs[0], out.inputs[0])
    vc, mx = n("ShaderNodeVertexColor"), n("ShaderNodeMix"); vc.layer_name = "tip"; mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = lin(color)
    l(vc.outputs[0], mx.inputs[7]); l(mx.outputs[2], b.inputs["Base Color"]); l(mx.outputs[2], tr.inputs[0])
    d = mesh_object("marigold", V, F, m).data; c = d.color_attributes.new("tip", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.array([(k, k**1.7, k**1.7, 1) for k in np.clip(C, 0, 1)], np.float32).ravel())
    return d


def garland(heads, pts, gap=0.62):
    p = smooth(pts, 400); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); c = np.concatenate([[0], np.cumsum(seg)])
    n = int(c[-1] / gap)
    for i in range(n + 1):
        s = i * c[-1] / n; q = np.array([np.interp(s, c, p[:, k]) for k in range(3)]); q2 = np.array([np.interp(min(s + 0.05, c[-1]), c, p[:, k]) for k in range(3)])
        d = Vector(q2 - q) if s < c[-1] else Vector((1, 0, 0)); d.normalize()
        up = Vector((d.x * 0.55 + g.normal(0, 0.28), d.y * 0.55 + g.normal(0, 0.28), 0.8)).normalized()
        o = link(bpy.data.objects.new("m", heads[g.integers(3) + (0 if (i // 3) % 2 else 3)])); k = g.uniform(0.86, 1.08)
        o.matrix_world = Matrix.Translation((q[0], q[1], q[2] + 0.12)) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6), 4, "Z") @ Matrix.Scale(k, 4)


def petals(heads):
    m = [plain("petal", lin(c), rough=0.6) for c in ("#f08a06", "#f6b90f")]
    for x, y in [(-3.9, -4.5), (-2.7, -5.3), (-1.2, -4.7), (-4.4, -6.1), (0.9, -5.7), (-0.6, 4.6), (4.3, -6.2), (-2.0, -6.8)]:
        a, L, w = g.uniform(0, 6), g.uniform(0.34, 0.46), g.uniform(0.14, 0.19)
        o = grid("petal", np.linspace(0, 1, 9), np.linspace(-1, 1, 9), lambda u, v: (u * L, v * w * math.sin(min(1, 0.2 + u) * math.pi / 2) * (1 - 0.25 * u**6), 0.03 + 0.22 * (u - 0.4) ** 2 + 0.1 * v * v * u + 0.015 * u * math.sin(v * 8)), m[g.integers(2)])
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")


def football(at, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1); o = bpy.context.object; o.name = "football"
    ph = (1 + 5**0.5) / 2; V = np.array([(0, a, b * ph) for a in (1, -1) for b in (1, -1)] + [(a, b * ph, 0) for a in (1, -1) for b in (1, -1)] + [(b * ph, 0, a) for a in (1, -1) for b in (1, -1)], float)
    fc = [(V[i] + V[j] + V[k]) for i in range(12) for j in range(i) for k in range(j) if all(abs(np.linalg.norm(V[a] - V[b]) - 2) < 0.01 for a, b in ((i, j), (j, k), (i, k)))]
    N = np.vstack([V, fc]); N /= np.linalg.norm(N, axis=1, keepdims=True); h = np.array([2.3274] * 12 + [2.2673] * 20)
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    d = co @ N.T / h; i = np.argsort(-d, axis=1); top = np.take_along_axis(d, i[:, :2], 1); seam = (top[:, 0] - top[:, 1]) * 5.2
    k = np.clip(seam / 0.075, 0, 1); co *= (1 - 0.035 * (1 - k) ** 2 * 1.0)[:, None]
    o.data.vertices.foreach_set("co", co.ravel()); at_ = o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    base = np.where((i[:, 0] < 12)[:, None], lin("#17171b")[:3], lin("#f1ece0")[:3]); base = base * (0.35 + 0.65 * np.clip(k * 2.2, 0, 1))[:, None]
    at_.data.foreach_set("color", np.hstack([base, np.ones((len(base), 1))]).astype(np.float32).ravel()); bpy.ops.object.shade_smooth()
    m = plain("ball", (1, 1, 1, 1), rough=0.42, coat=0.2); t, b, n, l = nodes(m); a = n("ShaderNodeVertexColor"); a.layer_name = "c"; l(a.outputs[0], b.inputs["Base Color"])
    bump(m, 90, 0.1, 0.01); o.data.materials.append(m)
    o.matrix_world = Matrix.Translation((at[0], at[1], r)) @ Matrix.Rotation(0.5, 4, "X") @ Matrix.Rotation(0.35, 4, "Y") @ Matrix.Scale(r, 4)


def tea(at):
    glaze = plain("glaze", lin("#f4ecdd"), rough=0.16, coat=0.7); red = plain("line", lin("#9c1c24"), rough=0.2, coat=0.6)
    lathe("saucer", smooth([(0, 0.1), (0.7, 0.1), (0.78, 0.02), (0.95, 0.02), (1.05, 0.12), (1.6, 0.26), (1.98, 0.42), (2.0, 0.46), (1.94, 0.47), (1.55, 0.34), (1.0, 0.2), (0.8, 0.17), (0, 0.17)], 130), glaze, at)
    lathe("cup", smooth([(0, 0.2), (0.6, 0.2), (0.66, 0.17), (0.72, 0.24), (0.95, 0.5), (1.14, 0.95), (1.24, 1.45), (1.27, 1.72), (1.24, 1.76), (1.2, 1.72), (1.17, 1.45), (1.07, 0.97), (0.85, 0.5), (0.5, 0.32), (0, 0.3)], 140), glaze, at)
    for r, z, w in ((1.262, 1.62, 0.018), (1.9, 0.415, 0.02)):
        a = np.linspace(0, 2 * np.pi, 120, endpoint=False); v, f = tube_mesh(np.stack([r * np.cos(a), r * np.sin(a), a * 0 + z], 1), w, 8, True); o = link(mesh_object("line", v, f, red)); o.location = at
    a = np.linspace(-1.15, 1.25, 40); v, f = tube_mesh(np.stack([1.12 + 0.62 * np.cos(a), a * 0, 0.98 + 0.46 * np.sin(a)], 1), 0.095, 16); o = link(mesh_object("handle", v, f, glaze)); o.location, o.rotation_euler = at, (0, 0, math.radians(-38))
    cha = plain("cha", lin("#b9753f"), rough=0.12, coat=0.4, sss=0.25)
    lathe("cha", [(0, 1.5), (0.6, 1.5), (1.1, 1.5), (1.15, 1.503), (1.178, 1.53)], cha, at)
    foam = plain("foam", lin("#dcae7c"), rough=0.3, coat=0.5)
    for _ in range(26):
        a, r, q = g.normal(2.2, 0.6), 1.12 - abs(g.normal(0, 0.05)), g.uniform(0.012, 0.045)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=q, segments=16, ring_count=8, location=(at[0] + r * math.cos(a), at[1] + r * math.sin(a), 1.5)); bpy.context.object.scale.z = 0.5; bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(foam)


def pen(at, angle):
    body = plain("lacquer", lin("#101a30"), rough=0.12, coat=1); gold = plain("gold", lin("#d9a441"), rough=0.2, metal=1)
    R = Matrix.Rotation(angle, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y"); p = (at[0], at[1], 0.19)
    lathe("barrel", smooth([(0, -2.35), (0.06, -2.34), (0.115, -2.2), (0.15, -1.6), (0.168, -0.6), (0.168, 0.1)], 60), body, p, 48, R)
    lathe("cap", smooth([(0.168, 0.1), (0.186, 0.12), (0.19, 0.5), (0.185, 1.4), (0.15, 2.0), (0.1, 2.12), (0, 2.14)], 60), body, p, 48, R)
    for z0, z1, r in ((0.1, 0.24, 0.198), (0.28, 0.32, 0.196), (1.92, 1.98, 0.172)): lathe("ring", [(r - 0.02, z0), (r, z0 + 0.01), (r, z1 - 0.01), (r - 0.02, z1)], gold, p, 48, R)
    v, f = tube_mesh([(-0.17, 0, 1.94), (-0.25, 0, 1.86), (-0.25, 0, 1.2), (-0.215, 0, 0.7), (-0.21, 0, 0.6)], [0.03, 0.035, 0.032, 0.04, 0.03], 12); o = link(mesh_object("clip", v, f, gold)); o.matrix_world = Matrix.Translation(p) @ R


# ---------------------------------------------------------------- light

def window():
    l = bpy.data.lights.new("sun", "SUN"); l.energy, l.angle, l.color = 5.0, math.radians(2.0), (1, 0.87, 0.69)
    o = link(bpy.data.objects.new("sun", l)); o.rotation_euler = SUN.to_track_quat("-Z", "Y").to_euler()
    r = np.random.default_rng(12); V, F = [], []
    def quad(cx, cy, w, h):
        k = len(V); V.extend((cx + a * w / 2, cy + b * h / 2, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))); F.append((k, k + 1, k + 2, k + 3))
    # the bars only cross the corners of the book
    for x in (-15.2, -5.4, 4.4, 14.2): quad(x, 0, 0.24, 40)
    for y in (-12.2, -4.3, 3.6, 11.5): quad(0, y, 40, 0.22)
    def leaf(c, a, L, w):
        k, n = len(V), 14
        for i in range(n):
            u = i / n * 2 * math.pi; x, y = L / 2 * math.cos(u), w * math.sin(u) * (1 - 0.4 * math.cos(u)); V.append((c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), 0))
        F.append(tuple(range(k, k + n)))
    def branch(p, a, n):
        p = np.array(p, float)
        for i in range(n):
            a += r.normal(0, 0.1); q = p + 0.8 * np.array([math.cos(a), math.sin(a)]); k = len(V); nx, ny = -math.sin(a) * 0.035, math.cos(a) * 0.035
            V.extend([(p[0] + nx, p[1] + ny, 0), (p[0] - nx, p[1] - ny, 0), (q[0] - nx, q[1] - ny, 0), (q[0] + nx, q[1] + ny, 0)]); F.append((k, k + 1, k + 2, k + 3)); p = q
            for s in (1, -1):
                b = a + s * r.uniform(0.45, 1.25); L = r.uniform(1.0, 1.9) * (1 - 0.35 * i / n); leaf(p + 0.5 * L * np.array([math.cos(b), math.sin(b)]), b, L, L * r.uniform(0.2, 0.27))
    k0 = len(V)
    for args_ in BRANCHES: branch(*args_)
    back = SUN.to_track_quat("Z", "Y").to_matrix().transposed()      # from the desk back up along the light to the window
    V[k0:] = [tuple((back @ Vector((x, y, 0.24))).xy) + (0,) for x, y, _ in V[k0:]]
    o = link(mesh_object("window", V, F, plain("gobo", (0, 0, 0, 1)), smooth=False)); o.matrix_world = Matrix.Translation(-SUN * 14) @ SUN.to_track_quat("Z", "Y").to_matrix().to_4x4(); o.visible_camera = False
    area((-9, 8, 9), (0, 0, 0), 9, 330, (0.82, 0.88, 1)); area((8, -9, 9), (0, 0, 0), 9, 160, (1, 0.9, 0.82))


# where the shadow of each branch starts on the desk, which way it grows, how many pairs of leaves
BRANCHES = [((6.0, 9.4), -2.05, 8), ((-0.8, 9.6), -1.9, 7), ((-9.4, -5.6), 0.42, 9), ((9.0, -7.2), 2.5, 6)]

s = reset(SIZE, SIZE, dict(look=48, final=160, sun=96)[MODE], transparent=False)
s.cycles.adaptive_threshold = 0.04 if MODE == "look" else 0.012
w = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND"); w.inputs[0].default_value, w.inputs[1].default_value = (0.95, 0.92, 0.97, 1), 0.33
s.view_settings.view_transform = "Raw"; s.render.image_settings.file_format = "OPEN_EXR"; s.render.image_settings.color_depth = "16"; s.render.image_settings.color_mode = "RGB"
window(); dolls()
heads = [marigold(i, c) for i, c in enumerate(["#f08a06", "#ee7d04", "#f39a10", "#f6b90f", "#f4ae0a", "#f8c420"])]
garland(heads, [(0.3, 5.05, 0.1), (1.6, 5.5, 0.1), (3.0, 5.15, 0.1), (4.4, 5.35, 0.1), (5.7, 4.6, 0.1)] if False else [(-0.4, 5.9, 0.1), (1.2, 5.25, 0.1), (3.0, 5.0, 0.1), (4.7, 5.35, 0.1), (5.3, 6.6, 0.1), (4.1, 7.5, 0.1), (2.2, 7.3, 0.1)])
garland(heads, [(6.05, 1.0, 0.1), (6.3, -0.3, 0.1), (6.0, -1.6, 0.1), (6.15, -2.9, 0.1), (6.0, -3.9, 0.1)])
petals(heads); football((-6.2, -1.9), 0.78); tea((-3.0, 5.85, 0)); pen((3.0, -4.75), 0.13)
if MODE == "sun":
    for o in s.objects:
        if o.type == "MESH": o.visible_camera = False
        if o.type == "LIGHT" and o.data.type != "SUN": o.hide_render = True
    w.inputs[1].default_value = 0; s.cycles.max_bounces = 0
    next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN").data.color = (1, 1, 1)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0.24)); bpy.context.object.data.materials.append(plain("w", (1, 1, 1, 1), rough=1)); bpy.context.object.visible_shadow = False
    camera((0, 0, 20), (0, 0.0001, 0), ortho=24); s.camera.rotation_euler = (0, 0, 0)
else:
    desk(); book(); camera((0, -9.6, 17.6), (0, -0.12, 0.1), lens=48.5)
if len(args()) > 3:      # look <full size> left right bottom top: one part of the picture, close
    s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = map(float, args()[3:7])
s.render.filepath = f"{OUT}/{dict(look='look', final='still', sun='sun')[MODE]}.exr"
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(s.render.filepath); px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px)
np.save(s.render.filepath.replace(".exr", ".npy"), px.reshape(im.size[1], im.size[0], -1)[::-1, :, :3].astype(np.float16))
