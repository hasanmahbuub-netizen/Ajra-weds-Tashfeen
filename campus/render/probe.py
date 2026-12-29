# probe.py place point: the same view with different settings of the baked light, to find what smudges the walls
import bpy, sys, json, os, math
Z = sys.argv[sys.argv.index('--') + 1:]; sys.argv = ['x', '--', f'specs/{Z[0]}.json', f'out/tests/probe_{Z[0]}', '--do', 'pictures', '--only', '999', '--size', '512', '--samples', '12']; os.makedirs(sys.argv[3], exist_ok=True)
exec(open('pano.py').read(), globals())
P = [o for o in bpy.data.objects if o.type == 'LIGHT_PROBE' and o.data.type == 'VOLUME']
for o in P: print('PROBE', o.name, [(k, getattr(o.data, k)) for k in dir(o.data) if 'grid' in k or 'bias' in k or 'thres' in k or 'intens' in k], [round(x, 2) for x in o.dimensions])
print('EEVEE', [(k, getattr(sc.eevee, k)) for k in dir(sc.eevee) if 'gi' in k or 'ray' in k or 'horizon' in k])
C.location = SPEC['points'][int(Z[1]) - 1]; f, u = FACES[Z[2]]; C.rotation_quaternion = look(f, u); r.resolution_x = r.resolution_y = 512
def shot(n): r.filepath = os.path.join(OUT, n + '.jpg'); bpy.ops.render.render(write_still=True)
def al(k, v):
    for o in P:
        if hasattr(o.data, k): setattr(o.data, k, v)
shot('a_now')
al('normal_bias', .6); shot('b_normal'); al('normal_bias', .1)
al('visibility_buffer_bias', 3.0); al('visibility_bleed_bias', .3); shot('c_visible')
al('validity_threshold', .8); al('dilation_threshold', .1); al('facing_bias', 0.0); al('normal_bias', .3); shot('d_all')
al('intensity', 0); shot('e_none')
import time; t = time.time(); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.device = 'GPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.adaptive_threshold = .05; shot('f_cycles'); print('EEVEE cycles', time.time() - t)
