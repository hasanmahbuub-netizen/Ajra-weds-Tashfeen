"""Look-around pictures of a campus set, with depth, for the website.
Blender -b --python pano.py -- <place.json> <out folder> [--size 2048] [--samples 32] [--only 1,2] [--engine CYCLES]
place.json: {set, mood, prep:[...], points:[[x,y,z],...], exposure}
"""
import bpy, sys, os, json, math, time
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]
MY = list(A)
def myopt(k, d): return MY[MY.index(k) + 1] if k in MY else d
opt = myopt
HERE_ = os.path.dirname(os.path.abspath(__file__))
MODE = opt('--do', 'both')   # depth (processor) and pictures (graphics chip) can run side by side
SPEC = json.load(open(A[0])); OUT = os.path.abspath(A[1]); FOLDER = OUT; SIZE = int(opt('--size', 2048)); N = int(opt('--samples', 32))
ONLY = [int(x) for x in opt('--only', '').split(',') if x]
SETS = os.path.dirname(os.path.abspath(__file__)) + '/film/'   # film.py, its sets and its textures
os.makedirs(OUT, exist_ok=True)

# the lighting and staging helpers written for the film
src = open(SETS + 'film.py').read().split('def crowd(')[0]
sys.argv = ['x', '--', SPEC.get('shot', 'steps'), '--empty']
exec(compile(src.replace("HERE=os.path.dirname(os.path.abspath(__file__))", "HERE=%r" % SETS.rstrip('/')), 'film', 'exec'))
OUT = FOLDER; opt = myopt
if SPEC['set'].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=SPEC['set'], use_scripts=False); sc = bpy.context.scene; col = sc.collection
else: bring(SPEC['set'])
for line in SPEC.get('prep', []): exec(line)
sc = bpy.context.scene
bpy.context.view_layer.update()

# every picture place becomes plain white paper; the page puts the photographs on them
white = mat('paper', (.86, .86, .86), rough=.6)
if SPEC.get('paperglow'):   # indoors the prints keep an even light
    q = next(n for n in white.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Emission Color'].default_value = (1, .95, .88, 1); q.inputs['Emission Strength'].default_value = SPEC['paperglow']
P = [o for o in bpy.data.objects if o.name.startswith('PHOTO_') and o.type == 'MESH' and not o.hide_render]
places = []
for o in P:
    if o.name in SPEC.get('keep', []): continue
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(white)
    m = o.matrix_world; uv = o.data.uv_layers.active.data; c = {}
    for l in o.data.loops:
        c[tuple(round(x) for x in uv[l.index].uv)] = [round(x, 4) for x in m @ o.data.vertices[l.vertex_index].co]
    if len(c) == 4: places.append(dict(name=o.name, bl=c[(0, 0)], br=c[(1, 0)], tr=c[(1, 1)], tl=c[(0, 1)], **({'screen': 1} if o.get('screen') else {})))
    else: print('odd uv', o.name, len(c))

sc.render.engine = 'CYCLES' if opt('--engine', '') == 'CYCLES' else 'BLENDER_EEVEE'
if sc.render.engine == 'CYCLES':
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = 'GPU'; sc.cycles.samples = N; sc.cycles.use_denoising = True; sc.cycles.adaptive_threshold = .03
    try: sc.cycles.denoising_use_gpu = True
    except Exception: pass
else:
    e = sc.eevee; e.taa_render_samples = N; e.use_raytracing = SPEC.get('bounce', True); e.use_shadows = True; e.shadow_pool_size = '1024'
    e.use_overscan = True; e.overscan_size = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = SPEC.get('exposure', sc.view_settings.exposure)
r = sc.render; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.use_persistent_data = True
cam = bpy.data.cameras.new('pano'); C = bpy.data.objects.new('pano', cam); sc.collection.objects.link(C); sc.camera = C
cam.sensor_fit = 'HORIZONTAL'; cam.angle = math.pi / 2; cam.clip_start = .03; cam.clip_end = 2000
C.rotation_mode = 'QUATERNION'
b = lambda x, y, z: Vector((x, -z, y))   # page axes -> Blender axes
FACES = dict(px=(b(-1, 0, 0), b(0, 1, 0)), nx=(b(1, 0, 0), b(0, 1, 0)), py=(b(0, 1, 0), b(0, 0, -1)), ny=(b(0, -1, 0), b(0, 0, 1)), pz=(b(0, 0, 1), b(0, 1, 0)), nz=(b(0, 0, -1), b(0, 1, 0)))

def look(f, u):
    s = f.cross(u); return Matrix((s, u, -f)).transposed().to_quaternion()

DW, DH = 1280, 641
def depth(p):
    """Distance to whatever is seen in every direction; glass is looked through."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = np.full((DH, DW), 400, np.float32); clear = {}
    for j in range(DH):
        th = math.pi * j / (DH - 1); st, y = math.sin(th), math.cos(th)
        for i in range(DW):
            a = 2 * math.pi * i / DW; d = b(st * math.sin(a), y, -st * math.cos(a)); q = p.copy(); total = 0
            for _ in range(4):
                hit, loc, _n, fi, ob, _m = sc.ray_cast(dg, q, d)
                if not hit: total = 400; break
                k = ob.name
                if k not in clear: clear[k] = any(w in k.upper() for w in ('GLASS', 'REFLECTION')) or ob.hide_render
                total = (loc - p).length
                if not clear[k]: break
                q = loc + d * .002
            out[j, i] = min(total, 400)
    return out

DIST = None
def fast_depth(p, path, S=1536):
    """The same distances, but drawn by the graphics chip: every surface glows with its distance from the eye."""
    global DIST
    vl = bpy.context.view_layer
    if DIST is None:
        DIST = bpy.data.materials.new('distance'); DIST.use_nodes = True; nt = DIST.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeCameraData'); nt.links.new(c.outputs['View Distance'], e.inputs['Strength']); nt.links.new(e.outputs[0], o.inputs[0])
    clear = [o for o in bpy.data.objects if any(w in o.name.upper() for w in ('GLASS', 'REFLECTION')) and not o.hide_render]
    ee = sc.eevee; vs = sc.view_settings; keep = (sc.render.engine, vs.view_transform, vs.look, vs.exposure, r.film_transparent, r.filter_size, r.resolution_x, ee.taa_render_samples, ee.use_raytracing, ee.use_overscan, r.image_settings.quality)
    for o in clear: o.hide_render = True
    vl.material_override = DIST; r.engine = 'BLENDER_EEVEE'; vs.view_transform = 'Raw'; vs.look = 'None'; vs.exposure = 0; r.film_transparent = True; r.filter_size = 0; ee.taa_render_samples = 1; ee.use_raytracing = False; ee.use_overscan = False
    r.resolution_x = r.resolution_y = S; im = r.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGBA'; im.color_depth = '32'; F = {}; tmp = path + '.exr'
    for name, (f, u) in FACES.items():
        C.location = p; C.rotation_quaternion = look(f, u); r.filepath = tmp; bpy.ops.render.render(write_still=True)
        g = bpy.data.images.load(tmp); a = np.empty(S * S * 4, np.float32); g.pixels.foreach_get(a); bpy.data.images.remove(g); a = a.reshape(S, S, 4)[::-1]; F[name] = np.where(a[..., 3] > .5, a[..., 0], 400)
    os.remove(tmp)
    for o in clear: o.hide_render = False
    vl.material_override = None; im.file_format = 'JPEG'; im.color_mode = 'RGB'
    (r.engine, vs.view_transform, vs.look, vs.exposure, r.film_transparent, r.filter_size, _x, ee.taa_render_samples, ee.use_raytracing, ee.use_overscan, im.quality) = keep
    th = np.pi * np.arange(DH)[:, None] / (DH - 1); az = 2 * np.pi * np.arange(DW)[None] / DW; d = np.stack([np.sin(th) * np.sin(az), np.cos(th) + 0 * az, -np.sin(th) * np.cos(az)], -1); out = np.full((DH, DW), 400, np.float32); best = np.full((DH, DW), -1.)
    for name, (f, u) in FACES.items():
        q = lambda v: np.array([v.x, v.z, -v.y]); f_, u_ = q(f), q(u); s_ = q(f.cross(u)); k = d @ f_; ok = k > best; kk = np.maximum(k, 1e-6)
        x = np.clip(((d @ s_) / kk * .5 + .5) * S, 0, S - 1).astype(int); y = np.clip((.5 - (d @ u_) / kk * .5) * S, 0, S - 1).astype(int); out = np.where(ok, F[name][y, x], out); best = np.where(ok, k, best)
    return np.clip(out, .02, 400).astype(np.float32)

json.dump(dict(points=SPEC['points'], photos=places, dw=DW, dh=DH), open(OUT + '/place.json', 'w'))
for i, pt in enumerate(SPEC['points'], 1):
    if ONLY and i not in ONLY: continue
    p = Vector(pt); t = time.time()
    if MODE != 'pictures' and not os.path.exists(f'{OUT}/{i:02d}_depth.bin'): (depth(p) if '--rays' in MY else fast_depth(p, f'{OUT}/{i:02d}_d')).tofile(f'{OUT}/{i:02d}_depth.bin')
    t1 = time.time()
    if MODE == 'depth': print(f'POINT {i} depth {t1-t:.0f}s', flush=True); continue
    for name, (f, u) in FACES.items():
        path = f'{OUT}/{i:02d}_{name}.jpg'
        if os.path.exists(path): continue
        w = time.time()   # a full render steps aside while somebody takes a quick look: two at once are slower than one after the other
        while SIZE > 1000 and os.path.isdir(HERE_ + '/.turn_small') and time.time() - w < 12: time.sleep(1)
        C.location = p; C.rotation_quaternion = look(f, u)
        r.resolution_x = r.resolution_y = SIZE; r.filepath = path; bpy.ops.render.render(write_still=True)
    print(f'POINT {i} depth {t1-t:.0f}s pictures {time.time()-t1:.0f}s', flush=True)
