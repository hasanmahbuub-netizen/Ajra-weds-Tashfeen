"""Composed stills of the campus for the page: one camera, one picture, with the places where photographs hang.
Blender -b --python shots.py -- <shots.json> <place> <out folder> [--width 640] [--samples 24] [--engine CYCLES] [--only name,name]
Per shot it writes <name>.jpg (papers white), <name>_ids.exr (which paper is seen where) and <name>_z.exr (distance).
"""
import bpy, sys, os, json, math, time
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; HERE_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE_)
def myopt(k, d): return MY[MY.index(k) + 1] if k in MY else d
MY = list(A); PLACE = A[1]; SHOTS = {k: v for k, v in json.load(open(A[0])).items() if v['place'] == PLACE}; FOLDER = os.path.abspath(A[2]); WIDE_ = int(myopt('--width', 640)); SAMP_ = int(myopt('--samples', 24)); ONLY = [x for x in myopt('--only', '').split(',') if x]
SPEC = json.load(open(f'specs/{PLACE}.json')); os.makedirs(FOLDER, exist_ok=True); SETS = HERE_ + '/film/'
src = open(SETS + 'film.py').read().split('def crowd(')[0]; sys.argv = ['x', '--', SPEC.get('shot', 'steps'), '--empty']
exec(compile(src.replace("HERE=os.path.dirname(os.path.abspath(__file__))", "HERE=%r" % SETS.rstrip('/')), 'film', 'exec'))
if SPEC['set'].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=SPEC['set'], use_scripts=False); sc = bpy.context.scene; col = sc.collection
else: bring(SPEC['set'])
for line in SPEC.get('prep', []): exec(line)
sc = bpy.context.scene; bpy.context.view_layer.update(); r = sc.render; vs = sc.view_settings; ee = sc.eevee
white = mat('paper', (.86, .86, .86), rough=.6)
if SPEC.get('paperglow'):
    q = next(n for n in white.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Emission Color'].default_value = (1, .95, .88, 1); q.inputs['Emission Strength'].default_value = SPEC['paperglow']
P = {o.name: o for o in bpy.data.objects if o.name.startswith('PHOTO_') and o.type == 'MESH' and not o.hide_render}
def corners(o):
    c = {}; uv = o.data.uv_layers.active.data
    for l in o.data.loops: c[tuple(round(x) for x in uv[l.index].uv)] = o.matrix_world @ o.data.vertices[l.vertex_index].co
    return [c.get(k) for k in ((0, 1), (1, 1), (1, 0), (0, 0))]
for o in P.values(): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(white)
r.resolution_percentage = 100; r.use_persistent_data = True; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'
cam = bpy.data.cameras.new('shot'); C = bpy.data.objects.new('shot', cam); sc.collection.objects.link(C); sc.camera = C; cam.sensor_fit = 'HORIZONTAL'; cam.clip_start = .03; cam.clip_end = 2000; C.rotation_mode = 'QUATERNION'
def engine():
    if '--engine' in MY:
        r.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for d in pr.devices: d.use = True
        sc.cycles.device = 'GPU'; sc.cycles.samples = SAMP_; sc.cycles.use_denoising = True; sc.cycles.adaptive_threshold = .03
    else: r.engine = 'BLENDER_EEVEE'; ee.taa_render_samples = SAMP_; ee.use_raytracing = SPEC.get('bounce', True); ee.use_shadows = True; ee.shadow_pool_size = '1024'; ee.use_overscan = True; ee.overscan_size = 12
def emit(name, colour=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0], o.inputs[0])
    if colour: e.inputs['Color'].default_value = (*colour, 1)
    else: c = t.nodes.new('ShaderNodeCameraData'); t.links.new(c.outputs['View Z Depth'], e.inputs['Strength'])
    return m
def spot(v):   # a mark is a point, or the name of a thing
    if not isinstance(v, str): return Vector(v)
    if '+' in v: n, z = v.split('+'); return spot(n) + Vector((0, 0, float(z)))
    b = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.name == v for c in o.bound_box]; return sum(b, Vector()) / len(b)
DIST = emit('distance'); IDS = [emit(f'id{i}', ((i + 1) / 128, 1, 0)) for i in range(120)]; vl = bpy.context.view_layer
def exr(path): i = r.image_settings; i.file_format = 'OPEN_EXR'; i.color_mode = 'RGBA'; i.color_depth = '32'; r.filepath = path; bpy.ops.render.render(write_still=True)
for name, S in SHOTS.items():
    if (ONLY and name not in ONLY) or ('to' in S and not ONLY): continue
    t0 = time.time(); extra = []; env = globals()
    for line in S.get('prep', []): exec(line, env)
    use = {}
    for k, o in P.items():
        on = S.get('all') or k[6:] in S.get('photos', {}); o.hide_render = not on
        if on: use[k[6:]] = o
        z = S.get('photos', {}); z = z.get(k[6:], 1) if isinstance(z, dict) else 1; o.scale = (1, 1, 1)
        if on and z != 1:
            c = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices); o['m'] = 1; o.matrix_world = Matrix.Translation(c) @ Matrix.Scale(z, 4) @ Matrix.Translation(-c) @ o.matrix_world
    for a in S.get('add', []):   # a new print: where its middle is, which way its right side and its top point
        c, R_, U = Vector(a['c']), Vector(a['right']).normalized(), Vector(a.get('up', (0, 0, 1))).normalized(); w, h = a['w'] / 2, a['h'] / 2
        o = quad('PHOTO_' + a['name'], [c - R_ * w - U * h, c + R_ * w - U * h, c + R_ * w + U * h, c - R_ * w + U * h], white); extra.append(o); use[a['name']] = o
    away = [o for o in bpy.data.objects if not o.hide_render and any(o.name.startswith(h) for h in S.get('hide', []))]
    for o in away: o.hide_render = True
    bpy.context.view_layer.update()
    p, q = Vector(S['cam']), Vector(S['look']); f = (q - p).normalized(); u0 = Vector(S.get('up', (0, 0, 1))); s = f.cross(u0).normalized(); C.location = p; C.rotation_quaternion = Matrix((s, s.cross(f), -f)).transposed().to_quaternion(); cam.angle = math.radians(S['fov'])
    cam.dof.use_dof = 'fstop' in S
    if 'fstop' in S: cam.dof.aperture_fstop = S['fstop']; cam.dof.focus_distance = S['focus']
    a = S['size'][0] / S['size'][1]; k_ = float(myopt('--scale', .22)); r.resolution_x = round(S['size'][0] * k_); r.resolution_y = round(r.resolution_x / a); engine(); vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = S.get('exposure', SPEC.get('exposure', 0)); r.film_transparent = False
    if 'to' in S:   # a camera move: every picture of it, then the same pictures again with only the hanging photograph in them
        n = int(myopt('--frames', 48)); D_ = f'{FOLDER}/{name}'; os.makedirs(D_, exist_ok=True); im = r.image_settings; im.file_format = 'JPEG'; im.color_mode = 'RGB'; im.quality = 93; pose = []; tt = math.tan(cam.angle / 2); mark = {k: spot(v) for k, v in S.get('marks', {}).items()}
        for i in range(n):
            t = i / (n - 1); t = t * t * (3 - 2 * t) * .6 + t * .4; p = Vector(S['cam']).lerp(Vector(S['to']['cam']), t); f = (Vector(S['look']).lerp(Vector(S['to']['look']), t) - p).normalized(); s = f.cross(Vector((0, 0, 1))).normalized(); pose.append((p, Matrix((s, s.cross(f), -f)).transposed().to_quaternion()))
        def at_(v, i): v = Matrix.LocRotScale(*pose[i], None).inverted() @ v; return [round(.5 + v.x / -v.z / tt / 2, 5), round(.5 - v.y / -v.z / tt / 2 * a, 5)]
        json.dump(dict(size=[r.resolution_x, r.resolution_y], n=n, photos={k: dict(id=0, wide=S['add'][0]['w'], high=S['add'][0]['h']) for k in use}, quads=[[at_(v, i) for v in corners(use[k])] for i in range(n) for k in use], marks={k: [at_(v, i) for i in range(n)] for k, v in mark.items()}), open(f'{D_}/move.json', 'w'))
        for i in range(n):
            if '--again' in MY or not os.path.exists(f'{D_}/{i:03d}.jpg'): C.location, C.rotation_quaternion = pose[i]; r.filepath = f'{D_}/{i:03d}.jpg'; bpy.ops.render.render(write_still=True)
        print(f'MOVE {name} {n} pictures {time.time() - t0:.0f}s', flush=True)
        if use:
            r.engine = 'BLENDER_EEVEE'; vs.view_transform = 'Raw'; vs.look = 'None'; vs.exposure = 0; r.film_transparent = True; ee.taa_render_samples = 8; ee.use_raytracing = False; ee.use_overscan = False
            for o in use.values(): o.data.materials[0] = IDS[0]
            for o in bpy.data.objects:
                if o not in use.values() and o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE') and not o.hide_render: o.is_holdout = True
            for i in range(n): C.location, C.rotation_quaternion = pose[i]; exr(f'{D_}/{i:03d}.exr')
            for o in bpy.data.objects: o.is_holdout = False
            for o in use.values(): o.data.materials[0] = white
        for o in away: o.hide_render = False
        for o in extra: bpy.data.objects.remove(o)
        print(f'MOVE {name} done {time.time() - t0:.0f}s', flush=True); continue
    im = r.image_settings; im.file_format = 'JPEG'; im.color_mode = 'RGB'; im.quality = 95; r.filepath = f'{FOLDER}/{name}.jpg'; bpy.ops.render.render(write_still=True); t1 = time.time()
    # measuring pictures: distance, and which paper is seen where
    keep = r.filter_size; clear = [o for o in bpy.data.objects if any(k in o.name.upper() for k in ('GLASS', 'REFLECTION', 'MIST', 'GLOW')) and not o.hide_render]
    for o in clear: o.hide_render = True
    r.engine = 'BLENDER_EEVEE'; vs.view_transform = 'Raw'; vs.look = 'None'; vs.exposure = 0; r.film_transparent = True; ee.taa_render_samples = 1; ee.use_raytracing = False; ee.use_overscan = False; r.filter_size = 0; cam.dof.use_dof = False; vl.material_override = DIST; exr(f'{FOLDER}/{name}_z.exr'); vl.material_override = None
    ee.taa_render_samples = 16; r.filter_size = keep; order = sorted(use); held = []   # soft edges: green is how much paper, red / green is which
    for i, k in enumerate(order): use[k].data.materials[0] = IDS[i]
    for o in bpy.data.objects:
        if o not in use.values() and not o.is_holdout and o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE'): o.is_holdout = True; held.append(o)
    exr(f'{FOLDER}/{name}_ids.exr')
    for o in held: o.is_holdout = False
    for k in order: use[k].data.materials[0] = white
    for o in clear: o.hide_render = False
    r.filter_size = keep; m = C.matrix_world.inverted() if False else Matrix.LocRotScale(C.location, C.rotation_quaternion, None).inverted(); tt = math.tan(cam.angle / 2)
    def see(v): v = m @ v; return [round(.5 + v.x / -v.z / tt / 2, 5), round(.5 - v.y / -v.z / tt / 2 * a, 5)] if v.z < -.02 else None
    json.dump(dict(size=[r.resolution_x, r.resolution_y], photos={k: dict(id=i, at=[see(v) for v in corners(use[k])], wide=(corners(use[k])[0] - corners(use[k])[1]).length, high=(corners(use[k])[0] - corners(use[k])[3]).length) for i, k in enumerate(order)}, marks={k: see(spot(v)) for k, v in S.get('marks', {}).items()}), open(f'{FOLDER}/{name}.json', 'w'))
    for o in away: o.hide_render = False
    for o in extra: bpy.data.objects.remove(o)
    if '--names' in MY: print('NAMES', sorted({o.name for o in bpy.data.objects if not o.hide_render and any((o.matrix_world.translation - Vector(c)).length < d for c, d in S.get('near', []))}))
    print(f'SHOT {name} picture {t1 - t0:.0f}s rest {time.time() - t1:.0f}s', flush=True)
