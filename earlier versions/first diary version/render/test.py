import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read()); exec(open('v2/sky.py').read())
O = my('--out', '/tmp'); W = MY[0].split(','); S = float(my('--scale', '.5')); N = int(my('--samples', '32'))
def aerial():
    scene(F_ + '/sets/aerial.blend'); tracer(N, scale=S); bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.collections['CAMPUS'].objects if o.type == 'MESH' for c in o.bound_box]; print('BOUNDS', [round(min(p[i] for p in pts)) for i in range(3)], [round(max(p[i] for p in pts)) for i in range(3)])
    print('LETTERS', [(o.name, [round(x, 1) for x in (o.matrix_world @ Vector(o.bound_box[0]))]) for o in bpy.data.objects if o.type == 'MESH' and any(s.material and s.material.name == 'letter' for s in o.material_slots)][:8]); print('LIGHTS', [(o.name, o.data.type, round(o.data.energy, 1)) for o in bpy.data.objects if o.type == 'LIGHT'])
    for n, p, q, l in (('front', (-135, 8, 26), (-40, 0, 12), 30), ('high', (-150, -110, 110), (10, 0, 5), 32), ('hero', (60, -32, 64), (10, 5, 10), 24)): look_at(p, q, l); shoot(f'{O}/aerial_{n}.jpg')
def plaza():
    scene(F_ + '/sets/plaza.blend'); lighting('LIGHT_MORNING', 'LIGHT_DUSK', 'WORLD_MORNING', None, .3); tracer(N, scale=S)
    person('AJRA', 'sit_steps', (-.42, 0, 0)); person('TASHFEEN', 'sit_steps', (.34, 0, 0), 0, 11)
    look_at((.3, -5.2, 1.3), (0, .4, .95), 40, 2.8, (0, .1, 1)); shoot(f'{O}/plaza_near.jpg', 40); look_at((2, -26, 9), (0, 2, 3), 28); shoot(f'{O}/plaza_far.jpg', 40)
def classroom():
    scene(F_ + '/sets/classroom.blend'); tracer(N, scale=S, bounces=8); sc.view_settings.exposure = .4
    person('AJRA', 'sit_chair_write', (0, 0, 0)); person('TASHFEEN', 'sit_chair_look_up', (.75, 0, 0), 0, 17)
    look_at((2.4, 2.9, 1.75), (-1.2, -3.5, 1.25), 24); shoot(f'{O}/class_back.jpg', 40); look_at((-1.6, -2.3, 1.35), (.35, .1, .95), 32, 2.8); shoot(f'{O}/class_pair.jpg', 40)
def audi():
    scene(HERE_ + '/sets/audi/audi.blend'); tracer(N, scale=S, bounces=8); sc.view_settings.exposure = .35
    print('SEATS', [(o.name, [round(x, 2) for x in o.matrix_world.translation]) for o in bpy.data.objects if o.name.startswith('SEAT_')][:20]); print('SCREEN', [(o.name, dict(w=o.get('width_m'), h=o.get('height_m')), [round(x, 2) for x in o.matrix_world @ Vector(o.bound_box[0])]) for o in bpy.data.objects if o.get('screen')])
    look_at((-.3, 13.5, 4.1), (0, -4, 2.2), 24); shoot(f'{O}/audi_all.jpg')
def gallery():
    scene(HERE_ + '/sets/gallery/gallery.blend'); tracer(N, scale=S, bounces=8)
    person('AJRA', 'lean_together', (-1.0, -.3, .2)); person('TASHFEEN', 'lean_together', (-.35, -.3, .2)); look_at((1.6, -7.5, 1.7), (-.2, 3, 1.9), 26); shoot(f'{O}/gallery.jpg', 40)
def dawn():
    scene(F_ + '/sets/aerial.blend'); tracer(N, scale=S); suns_off(); real_sky(5, 60, .14, mist=.0022); lit(.7); sc.view_settings.exposure = .1
    for n, p, q, l in (('high', (-190, -120, 105), (0, 0, 0), 32), ('front', (-172, -14, 7), (-60, 0, 15), 30), ('top', (0, 0, 190), (0, .1, 0), 30)): look_at(p, q, l); shoot(f'{O}/dawn_{n}.jpg')
def steps2():
    scene(F_ + '/sets/plaza.blend'); lighting('LIGHT_MORNING', 'LIGHT_DUSK', 'WORLD_MORNING', None, .3); wet(); tracer(N, scale=S); person('AJRA', 'sit_steps', (-.42, 0, 0)); person('TASHFEEN', 'sit_steps', (.34, 0, 0), 0, 11)
    look_at((.8, -15, .35), (0, 1, 2.0), 26); shoot(f'{O}/wet_plaza.jpg', 40)
def corr():
    scene(F_ + '/sets/corridor.blend'); tracer(N, scale=S); sc.view_settings.exposure = .35; person('AJRA', 'walk', (.2, 10, 0), 0); look_at((.5, 5.2, 1.35), (-.1, 14, 1.25), 30); shoot(f'{O}/corr.jpg', 12)
def brid():
    scene(F_ + '/sets/bridge.blend'); tracer(N, scale=S); sc.view_settings.exposure = .6; person('TASHFEEN', 'walk', (-.2, 0, 0), 0)
    for o in bpy.data.objects:
        if o.name.startswith('BRIDGE_GLASS'): o.hide_render = True
    look_at((.55, -5.4, 1.35), (0, 3, 1.35), 30); shoot(f'{O}/brid.jpg', 12)
def friends():
    scene(F_ + '/sets/classroom.blend'); tracer(N, scale=S, bounces=8); sc.view_settings.exposure = .4
    for i in range(1, 7): person(f'FRIEND_{i}', 'sit_steps', (-2.2 + .75 * i, 0, .13))
    look_at((0, -3.4, 1.4), (0, 0, .95), 26); shoot(f'{O}/friends.jpg', 40)
for w in W: globals()[w]()
