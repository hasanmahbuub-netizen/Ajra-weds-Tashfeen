# used from a spec: exec(open('light.py').read()); golden(...)
from mathutils import Vector
def golden(d=(.55,-.35,-.76), e=11, c=(1,.74,.46), fill=1.5, ang=1.2, paving=True):
    """A lower, warmer sun that reaches the lane between the buildings, with a brighter sky behind it."""
    o=bpy.data.objects['SUN_MORNING']; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).normalized().to_track_quat('-Z','Y'); o.data.energy=e; o.data.color=c; o.data.angle=math.radians(ang)
    for n in ('SKY_EAST','SKY_WEST','SKY_ZENITH'):
        l=bpy.data.objects.get(n)
        if l: l.data.energy*=fill
    if paving:   # the black ring in the paving, sun-worn
        for n,g in (('ring_dark',2.6),('granite',1.25)):
            m=bpy.data.materials.get(n)
            if not m: continue
            nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); s=b.inputs[0]
            if s.is_linked:
                f=s.links[0].from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=g; nt.links.new(f,h.inputs['Color']); nt.links.new(h.outputs[0],s)
