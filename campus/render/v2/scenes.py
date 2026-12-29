"""Every shot of the second version. Blender -b --python v2/scenes.py -- <shot> [--at 1,48] [--scale .5] [--samples 32] [--out dir]    without --at: the whole shot, pictures that exist are skipped
Shots: dawn front plan corridor bridge arrive steps | classroom gallery falgun boishakh audi audidark night"""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py')).read()); exec(open('v2/sky.py').read())
NAME = MY[0]; S_ = float(my('--scale', '1')); N_ = int(my('--samples', '32')); OUT_ = os.path.abspath(my('--out', 'out/v2/' + NAME)); os.makedirs(OUT_, exist_ok=True)
CARRY = float(my('--carry', '22')); LEN = dict(dawn=132, front=84, plan=1, corridor=72, bridge=72, arrive=108, steps=120, classroom=96, gallery=144, falgun=96, boishakh=96, audi=1, audidark=1, night=120)[NAME]
GOOD = [f'print_{i:03d}.jpg' for i in (17,18,19,20,21,22,23,24,28,30,31,34,35,37,38,39,41,44,45,46,47,50,51,52,53,58,59,60,62,66,67,70,71,73,74)]
SH = dict(PR); PRINTS = GOOD
def hang(emit=0):
    """Photographs on every blank sheet of the set."""
    pool = list(GOOD) * 12; use = {}
    P = sorted([o for o in bpy.data.objects if o.name.startswith('PHOTO_') and o.type == 'MESH' and not o.get('screen')], key=lambda o: o.name)
    for i, o in enumerate(P):
        w, h = o.get('width_m') or max(o.dimensions.x, o.dimensions.y), o.get('height_m') or o.dimensions.z
        if not w or not h: continue
        k = min(range(34), key=lambda q: abs(math.log(SH[str(int(pool[q][6:9]))]['a'] / (w / h))) + q * .012); f = pool.pop(k); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(use.setdefault(f, mat('ph', img=TEX + f, rough=.45, emit=emit))); fit(o, bpy.data.images[f])
def smooth(K, f, i):
    """Camera keys (frame, place, looking at, lens), eased at both ends."""
    a, b = next(((K[j], K[j + 1]) for j in range(len(K) - 1) if f <= K[j + 1][0]), (K[-2], K[-1])); t = max(0, min(1, (f - a[0]) / (b[0] - a[0]))); t = t * t * (3 - 2 * t) * .55 + t * .45
    return Vector(a[i]).lerp(Vector(b[i]), t) if i < 3 else a[i] + (b[i] - a[i]) * t
def move_cam(K, fstop=None, focus=None):
    c = look_at(K[0][1], K[0][2], K[0][3]); q0 = None
    for f in range(1, LEN + 1):
        p, q, l = smooth(K, f, 1), smooth(K, f, 2), smooth(K, f, 3); r = (q - p).to_track_quat('-Z', 'Y')
        if q0 and q0.dot(r) < 0: r.negate()
        q0 = r; c.location = p; c.rotation_quaternion = r; c.data.lens = l
        for d in ('location', 'rotation_quaternion'): c.keyframe_insert(d, frame=f)
        c.data.keyframe_insert('lens', frame=f)
        if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = (Vector(focus(f) if callable(focus) else focus or q) - p).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
    return c
def pose(who, act, loc, rz=0, at=0): return person(who, act, loc, math.radians(rz), at)
def after(rig, who, act, start, repeat=1, blend=10): return then(rig, who, act, start, repeat, blend)
def friend(n, act, loc, rz=0, at=0):
    global PEOPLE
    keep, PEOPLE = PEOPLE, F_ + '/sets/couple.blend'; r = person(f'FRIEND_{n}', act, loc, math.radians(rz), at); PEOPLE = keep; return r
def linear(o):
    for fc in curves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def walk(who, a, b, at=0):
    """Walks from a to b over the whole shot, at the pace of the steps (0.04 m a picture)."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); o, g = person(who, 'walk', a, math.atan2(d.x, -d.y), at); o.location = a; o.keyframe_insert('location', frame=1); o.location = a + d * .04 * (LEN - 1); o.keyframe_insert('location', frame=LEN); linear(o); return o, g
def hush(*names):
    for o in bpy.data.objects:
        if any(o.name.startswith(n) for n in names): o.hide_render = True
def camera_prop(root):
    """The camera in Tashfeen's hands."""
    b = mat('cambody', (.012, .012, .013), rough=.45); g = mat('camglass', (.02, .03, .06), rough=.05); m = mat('camring', (.35, .35, .36), rough=.3); P = []
    P += [box('CAM_B', (-.068, -.045, -.045), (.068, .02, .045), b), box('CAM_T', (-.028, -.045, .045), (.028, .015, .068), b)]
    for r, y0, y1, k in ((.037, -.115, -.045, b), (.039, -.125, -.112, m), (.031, -.127, -.12, g)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=y1 - y0, location=(0, (y0 + y1) / 2, 0), rotation=(math.pi / 2, 0, 0), vertices=40); o = bpy.context.object; o.data.materials.append(k); P.append(o)
    e = bpy.data.objects.new('CAMERA_PROP', None); col.objects.link(e); e.parent = root
    for o in P: o.parent = e
    return e
def day_in_plaza(wetness=True, sunny=None):
    scene(F_ + '/sets/plaza.blend'); lighting('LIGHT_MORNING', 'LIGHT_DUSK', 'WORLD_MORNING', None, .3); hush('XBANNER', 'PHOTO_', 'CUPS', 'BICYCLE', 'ID_', 'LANYARD', 'NOTE')
    if wetness: wet()
# ---------------------------------------------------------------- the campus film
def aerial_base(elev, turn, mist, strength=.14):
    scene(F_ + '/sets/aerial.blend'); tracer(N_, scale=S_); suns_off(); hush('PHOTO_'); real_sky(elev, turn, strength, mist=mist)
def dawn():   # the city is still grey; the campus switches its windows on, group after group
    aerial_base(7, 60, .00075); lit(.06); sc.view_settings.exposure = .25
    for m in bpy.data.materials:
        if m.node_tree and 'LIT' in m.node_tree.nodes and m.name.startswith('city'): m.node_tree.nodes['LIT'].outputs[0].default_value = .22
        if m.node_tree and 'LIT' in m.node_tree.nodes and m.name.startswith('WINDOW_'): m.node_tree.nodes['LIT'].outputs[0].default_value = .8
    for i in range(1, 7):
        o = bpy.data.objects.get(f'WINDOWS_{i}'); f = 22 + [0, 3, 1, 5, 2, 4][i - 1] * 12
        if o:
            for q, v in ((1, .03), (f, .03), (f + 7, 1.3), (f + 16, 1.0)): o.color[0] = v; o.keyframe_insert('color', frame=q)
    move_cam([(1, (-262, -150, 122), (-14, 0, 0), 40), (LEN, (-196, -92, 72), (-48, 4, 4), 36)])
def front():
    aerial_base(9, 215, .0009, .17); lit(.55); sc.view_settings.exposure = .2; move_cam([(1, (-134, -10, 9), (-92, 1, 15), 23), (LEN, (-128, -3, 4.5), (-92, 0, 13), 24)])
def plan():
    aerial_base(38, 130, 0, .16); lit(.35); sc.view_settings.exposure = -.1; c = look_at((2, 0, 185), (2, .01, 0), 30); c.rotation_mode = 'XYZ'; c.rotation_euler = (0, 0, 0)
def corridor():
    scene(F_ + '/sets/corridor.blend'); tracer(N_, scale=S_); sc.view_settings.exposure = .4; hang(); walk('AJRA', (.25, 12.5, 0), (.25, 0, 0)); move_cam([(1, (.75, 5.1, 1.25), (.05, 12, 1.2), 32), (LEN, (.62, 4.5, 1.3), (.1, 10, 1.22), 34)], 3.2, lambda f: (.25, 12.5 - .04 * f, 1.4))
def bridge():
    scene(F_ + '/sets/bridge.blend'); tracer(N_, scale=S_); sc.view_settings.exposure = .55; hang(); hush('BRIDGE_GLASS'); walk('TASHFEEN', (-.25, -6.5, 0), (-.25, 9, 0), 6); move_cam([(1, (.75, .6, 1.3), (-.1, -7, 1.3), 32), (LEN, (.62, 1.2, 1.36), (-.1, -6, 1.36), 34)], 3.2, lambda f: (-.25, -6.5 + .04 * f, 1.5))
def arrive():   # two ways into the same place
    day_in_plaza(); tracer(N_, scale=S_); walk('AJRA', (-5.7, -4.7, -.64), (0, -1.9, -.64)); walk('TASHFEEN', (5.9, -4.9, -.64), (0, -2.0, -.64), 9); move_cam([(1, (.3, -16.5, .05), (0, 1, 2.3), 25), (LEN, (.1, -13.4, .35), (0, 1, 1.7), 26)])
def steps():
    day_in_plaza(); tracer(N_, scale=S_); A_, a = pose('AJRA', 'sit_steps', (-.36, 0, 0), 6); T_, t = pose('TASHFEEN', 'sit_steps', (.36, 0, 0), -6, 11); hush('CUPS'); move_cam([(1, (.3, -7.6, .9), (0, .3, 1.15), 32), (LEN, (.08, -4.3, 1.2), (0, .3, 1.0), 38)], 2.8, (0, .1, 1.05))
# ---------------------------------------------------------------- the pages
def classroom():
    scene(F_ + '/sets/classroom.blend'); tracer(N_, scale=S_, bounces=7); sc.view_settings.exposure = .42; hush('BOARD_WRITING', 'BAG_'); hang(); fans_on()
    pose('AJRA', 'sit_chair_write', (-.06, -.02, 0)); pose('TASHFEEN', 'sit_chair_look_up', (.69, -.02, 0), 0, 17)
    for n, (x, y) in zip((1, 2, 3, 4, 5, 6), ((-1.55, -1.0), (-.83, -1.0), (1.45, -1.1), (.64, -2.0), (-1.59, -2.0), (-2.29, -.02))): friend(n, 'sit_steps', (x, y + .06, .13), 0, n * 29)
    move_cam([(1, (1.35, 3.2, 1.95), (-.55, -3.4, 1.35), 24), (LEN, (1.35, 3.2, 1.95), (-.55, -3.4, 1.35), 24)])
def fans_on():
    for o in bpy.data.objects:
        if o.name.startswith('FAN_'): z = o.rotation_euler[2]; o.keyframe_insert('rotation_euler', frame=1); o.rotation_euler[2] = z + math.pi * 2 * 4; o.keyframe_insert('rotation_euler', frame=LEN + 1); linear(o)
def gallery():
    scene(HERE_ + '/sets/gallery/gallery.blend'); tracer(N_, scale=S_, bounces=7); hush('EASEL', 'PHOTO_'); A_, a = pose('AJRA', 'sit_steps', (-2.75, .02, .1), 24); T_, t = pose('TASHFEEN', 'sit_steps', (-2.1, .02, .1), -24, 11)
    move_cam([(1, (.6, -6.4, 1.5), (-1.5, 2.5, 1.6), 26), (LEN, (-1.7, -2.7, 1.32), (-2.42, .3, 1.05), 38)], 2.8, (-2.42, .1, 1.1))
def dressed(which, booths, gold_):
    scene(F_ + '/sets/plaza.blend'); lighting('LIGHT_MORNING', 'LIGHT_DUSK', 'WORLD_MORNING', None, .3); globals()['sc'] = sc
    for f in ('light.py', 'dress.py', 'wear.py'): exec(open(f).read(), globals())
    golden(*gold_); wear(which, booths); hush('XBANNER', 'BICYCLE', 'BIN', 'NOTICE'); tracer(N_, scale=S_)
def falgun():
    dressed('DRESS_FALGUN', False, ((-.35, -.60, -.55), 9, (1, .78, .52), 1.4, 1.2, False)); hush('BOOTH_', 'FALGUN_BOOTH', 'FALGUN_PHOTO', 'FALGUN_FRAME', 'PHOTO_', 'FALGUN_MAST', 'FALGUN_CLOTH', 'FASCIA')
    pose('AJRA', 'idle_stand', (-2.2, -9.75, -.6), 146); T_, t = pose('TASHFEEN', 'carry', (-2.45, -7.0, -.6), 6)
    if t:   # he stands still and holds it
        s = t.animation_data.nla_tracks[0].strips[0]; s.repeat = 1; s.action_frame_start = CARRY; s.action_frame_end = CARRY + .01; s.frame_start = 1; s.scale = 1; s.extrapolation = 'HOLD'
    p = camera_prop(T_); p.location = (0, -.34, 1.42); p.scale = (1.25,) * 3; sc.view_settings.exposure = .45; move_cam([(1, (2.6, -8.1, .8), (-4.2, -8.55, .95), 29), (LEN, (2.6, -8.1, .8), (-4.2, -8.55, .95), 29)])
def boishakh():
    dressed('DRESS_BOISHAKH', False, ((-.42, -.38, -.62), 9, (1, .84, .62), 1.4, 1.2, False)); hush('BOISHAKH_STALL_2', 'BOISHAKH_POLES', 'BOISHAKH_MASKS', 'BOISHAKH_GATE', 'PHOTO_'); sc.view_settings.exposure = .75
    pose('AJRA', 'idle_stand', (-4.75, -13.45, -.6), 28); pose('TASHFEEN', 'idle_stand', (-4.95, -12.72, -.6), 22, 31); move_cam([(1, (-.3, -13.5, .85), (-7.4, -14.35, .72), 27), (LEN, (-.3, -13.5, .85), (-7.4, -14.35, .72), 27)])
def hall_base():
    scene(HERE_ + '/sets/audi/audi.blend'); tracer(N_, scale=S_, bounces=8); hush('NOTES', 'XBANNER', 'ROLL', 'BANNER', 'STAND', 'PHOTO_'); [setattr(o, 'hide_render', False) for o in bpy.data.objects if o.get('screen')]; look_at((0, 11.6, 3.75), (0, -4.9, 2.55), 27); pose('AJRA', 'sit_chair_look_up', (.29, 6.98, .735), 0); pose('TASHFEEN', 'sit_chair_look_up', (-.29, 6.98, .735), 0, 17)
def audi(): hall_base(); sc.view_settings.exposure = .35
def audidark():   # only the projector and what it throws back
    hall_base(); sc.view_settings.exposure = .35
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= .035
    for m in bpy.data.materials:
        b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and b.inputs['Emission Strength'].default_value > 0: b.inputs['Emission Strength'].default_value *= .05
    area((0, -4.6, 3.1), (0, 8, 1.4), 4.5, 760, (1, .84, .66)); m = mat('beamair', (1, 1, 1)); t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); v = t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = .0045; v.inputs['Anisotropy'].default_value = .5; t.links.new(v.outputs[0], o.inputs['Volume']); box('AIR', (-9, -4.4, 0), (9, 15, 6.4), m)
    l = bpy.data.lights.new('beam', 'SPOT'); l.energy = 2600; l.color = (1, .93, .82); l.spot_size = math.radians(19); l.spot_blend = .06; l.shadow_soft_size = .02; o = bpy.data.objects.new('beam', l); o.location = (0, 13.8, 5.6); o.rotation_euler = (Vector((0, -4.9, 3.1)) - o.location).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
def night():   # the last evening: the whole campus lit, from the same height the film began
    scene(F_ + '/sets/aerial.blend'); tracer(N_, scale=S_); hush('PHOTO_'); lit(1.15, .93); sc.view_settings.exposure = .7; move_cam([(1, (-168, -112, 92), (-6, 0, 2), 30), (LEN, (-196, -132, 112), (-4, 0, 0), 30)])
globals()[NAME](); print('READY', NAME, flush=True); at = my('--at', '')
for f in ([int(x) for x in at.split(',')] if at else range(1, LEN + 1)):
    p = f'{OUT_}/{NAME}_{f:03d}.jpg' if at else f'{OUT_}/{f:03d}.jpg'
    if at or not os.path.exists(p): shoot(p, f)
cam = sc.camera   # where things are in the first picture, for the page
from bpy_extras.object_utils import world_to_camera_view as wc
def see(v): q = wc(sc, cam, Vector(v)); return [round(q.x, 4), round(1 - q.y, 4)]
M = dict(classroom=dict(screen=[see(v) for v in ((-1.36, -5.18, 2.69), (-3.48, -5.18, 2.69), (-3.48, -5.18, 1.27), (-1.36, -5.18, 1.27))], board=[see(v) for v in ((2.60, -5.49, 2.24), (-1.18, -5.49, 2.24), (-1.18, -5.49, .98), (2.60, -5.49, .98))]), audi=dict(screen=[see(v) for v in ((3, -4.95, 4.795), (-3, -4.95, 4.795), (-3, -4.95, 1.42), (3, -4.95, 1.42))]))
if NAME in M: json.dump(M[NAME], open(OUT_ + '/marks.json', 'w'))
