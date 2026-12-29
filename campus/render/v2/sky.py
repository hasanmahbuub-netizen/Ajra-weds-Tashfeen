def real_sky(elev=6, turn=100, strength=.12, sun=True, haze=1.5, mist=0.0, box=None):
    """A physical sky with its sun. turn: degrees, where the sun stands. mist: density of a real volume."""
    w = bpy.data.worlds.new('REAL'); w.use_nodes = True; nt = w.node_tree; B = nt.nodes['Background']; s = nt.nodes.new('ShaderNodeTexSky')
    kinds = [i.identifier for i in s.bl_rna.properties['sky_type'].enum_items]; s.sky_type = next(k for k in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING') if k in kinds)
    s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(turn); s.sun_disc = sun; s.sun_size = math.radians(1.2)
    for k, v in (('air_density', 1.0), ('dust_density', haze), ('aerosol_density', haze), ('ozone_density', 1.6)):
        if hasattr(s, k): setattr(s, k, v)
    nt.links.new(s.outputs[0], B.inputs[0]); B.inputs[1].default_value = strength; sc.world = w
    if mist:
        lo, hi = box or ((-420, -420, -6), (420, 420, 60)); m = bpy.data.materials.new('mist'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); v = t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = mist; v.inputs['Anisotropy'].default_value = .62; v.inputs['Color'].default_value = (1, .95, .9, 1); t.links.new(v.outputs[0], o.inputs['Volume']); globals()['box']('MISTBOX', lo, hi, m); sc.cycles.volume_bounces = 0
    return w
def suns_off():
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.hide_render = True
def lit(gain, share=None):
    """Windows of the campus and of the city."""
    for m in bpy.data.materials:
        if m.node_tree and 'LIT' in m.node_tree.nodes: m.node_tree.nodes['LIT'].outputs[0].default_value = share if share is not None and m.name.startswith('WINDOW_') else gain
    for i in range(1, 7):
        o = bpy.data.objects.get(f'WINDOWS_{i}')
        if o: o.color[0] = gain
def wet(names=('paver', 'granite', 'ring_dark', 'ring_cream', 'asphalt'), much=.62):
    """The paving after a night of rain: puddles that mirror, between stones that are only damp."""
    for n in names:
        m = bpy.data.materials.get(n)
        if not m: continue
        nt = m.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        g = nt.nodes.new('ShaderNodeNewGeometry'); z = nt.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = .32; z.inputs['Detail'].default_value = 4; nt.links.new(g.outputs['Position'], z.inputs['Vector']); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .46; r.inputs[2].default_value = .56; nt.links.new(z.outputs[0], r.inputs[0])
        def blend(sock, to, k=1.0):
            old = sock.links[0].from_socket if sock.is_linked else None; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'FLOAT'
            if old: nt.links.new(old, x.inputs[2])
            else: x.inputs[2].default_value = sock.default_value
            x.inputs[3].default_value = to; nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(x.outputs[0], sock)
        blend(b.inputs['Roughness'], .04); c = b.inputs['Base Color']
        if c.is_linked:
            h = nt.nodes.new('ShaderNodeHueSaturation'); f = c.links[0].from_socket; nt.links.new(f, h.inputs['Color']); q = nt.nodes.new('ShaderNodeMapRange'); q.inputs[3].default_value = .85; q.inputs[4].default_value = much; nt.links.new(r.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], h.inputs['Value']); nt.links.new(h.outputs[0], c)
        n_ = b.inputs['Normal']
        if n_.is_linked:
            k = n_.links[0].from_node
            if k.type == 'NORMAL_MAP': q = nt.nodes.new('ShaderNodeMapRange'); q.inputs[3].default_value = k.inputs['Strength'].default_value; q.inputs[4].default_value = .02; nt.links.new(r.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], k.inputs['Strength'])
