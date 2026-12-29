"""Second version: scenes on the original sets, path traced. Everything here builds on ../film/film.py (sets, people, cameras).
Blender -b --python v2/<scene file>.py -- <name> [--still 40] [--scale .5] [--samples 48] [--out folder] [--frames 1-96]"""
import bpy, sys, os, math, json, random, time
from mathutils import Vector, Matrix
HERE_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE_); MY = sys.argv[sys.argv.index('--') + 1:]
def my(k, d): return MY[MY.index(k) + 1] if k in MY else d
F_ = HERE_ + '/film'; src = open(F_ + '/film.py').read().split('# ---------- shots')[0].replace('HERE=os.path.dirname(os.path.abspath(__file__))', 'HERE=%r' % F_)
sys.argv = ['x', '--', 'steps', '--people', HERE_ + '/../characters/couple.blend']; exec(compile(src, 'film', 'exec'), globals())
def scene(file):
    """Open one of the sets, by itself, with everything it has."""
    global sc, col
    bpy.ops.wm.open_mainfile(filepath=file, use_scripts=False); sc = bpy.context.scene; col = sc.collection; return sc
def face(root, who, name):
    """The pair keeps one face at a time. name: smile blink glance laugh wonder cheeky"""
    X = dict(smile=(0, .5), blink=(1/3, .5), glance=(2/3, .5), laugh=(0, 0), wonder=(1/3, 0), cheeky=(2/3, 0))[name]
    m = next((m for m in bpy.data.materials if m.name.startswith({'AJRA': 'toonskin_ajra', 'TASHFEEN': 'toonskin_tash'}[who])), None)
    n = m and m.node_tree.nodes.get('FACE_MAP')
    if n: n.inputs['Location'].default_value = (*X, 0)
    return n
def sheet(o, img, emit=0.0, rough=.45):
    """A photograph or slide on a plane of a set, never stretched."""
    im = bpy.data.images.load(img, check_existing=True); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat('sheet', img=img, rough=rough, emit=emit)); fit(o, im)
def look_at(p, q, lens=35, fstop=None, focus=None, name='v2cam'):
    d = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, d); col.objects.link(o); sc.camera = o; d.sensor_width = 36; d.lens = lens; d.clip_start = .03; d.clip_end = 3000
    o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y')
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = (Vector(focus or q) - Vector(p)).length
    return o
def tracer(samples=48, w=1600, h=1120, scale=1.0, bounces=6):
    r = sc.render; r.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'METAL'
    c = sc.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    try: c.denoising_use_gpu = True
    except Exception: pass
    r.use_persistent_data = True; r.resolution_x = int(w * scale); r.resolution_y = int(h * scale); r.resolution_percentage = 100; r.fps = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    for o in bpy.data.objects:   # the baked helpers of the other renderer
        if o.type == 'LIGHT_PROBE': o.hide_render = True
def shoot(path, frame=None):
    t = time.time(); i = sc.render.image_settings; i.file_format = 'JPEG'; i.color_mode = 'RGB'; i.quality = 95
    if frame is not None: sc.frame_set(frame)
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('SHOT', os.path.basename(path), f'{time.time() - t:.0f}s', flush=True)
