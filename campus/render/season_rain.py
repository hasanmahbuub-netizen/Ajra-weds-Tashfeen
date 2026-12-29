# season_rain.py: monsoon. Wet paving that mirrors the lamps, soft gray-green light, umbrellas left open. The page adds the falling rain.
def wet(name,dark,sheen,pud=(.475,.535)):
    """Rain on one material: darker, shinier, with puddles where the ground is low."""
    m=bpy.data.materials.get(name)
    if not m: return
    nt=m.node_tree; b=pbsdf(m); N=nt.nodes.new; L=nt.links.new
    def feed(s,mk):
        n,i,o=mk(); 
        if s.is_linked: L(s.links[0].from_socket,n.inputs[i])
        else: n.inputs[i].default_value=s.default_value
        L(n.outputs[o],s); return n
    g=N('ShaderNodeNewGeometry'); sc_=N('ShaderNodeVectorMath'); sc_.operation='MULTIPLY'; sc_.inputs[1].default_value=(.42,.27,0); L(g.outputs['Position'],sc_.inputs[0]); z=N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1; z.inputs['Detail'].default_value=3.2; z.inputs['Roughness'].default_value=.42; L(sc_.outputs[0],z.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value,r.inputs[2].default_value=pud; L(z.outputs[0],r.inputs[0])
    sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); up=N('ShaderNodeMath'); up.operation='GREATER_THAN'; up.inputs[1].default_value=.9; L(sp.outputs[2],up.inputs[0]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; L(r.outputs[0],q.inputs[0]); L(up.outputs[0],q.inputs[1]); P=q.outputs[0]
    h=feed(b.inputs['Base Color'],lambda:(N('ShaderNodeHueSaturation'),'Color',0)); h.inputs['Saturation'].default_value=.92; v=N('ShaderNodeMapRange'); v.inputs[3].default_value=dark; v.inputs[4].default_value=dark*.62; L(P,v.inputs[0]); L(v.outputs[0],h.inputs['Value'])
    def mx(): n=N('ShaderNodeMix'); L(P,n.inputs[0]); n.inputs[3].default_value=.025; return n,2,0
    old=feed(b.inputs['Roughness'],mx); s=N('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=sheen
    if old.inputs[2].is_linked: L(old.inputs[2].links[0].from_socket,s.inputs[0]); L(s.outputs[0],old.inputs[2])
    else: old.inputs[2].default_value*=sheen
    for nm in[n for n in nt.nodes if n.type=='NORMAL_MAP']: e=N('ShaderNodeMapRange'); e.inputs[3].default_value=nm.inputs[0].default_value*.55; e.inputs[4].default_value=0; L(P,e.inputs[0]); L(e.outputs[0],nm.inputs[0])
def rain():
    R=random.Random(5); clear(); gone(lambda o:o.name in('CUPS','BAG','BAG_DETAIL'))
    S=Vector((.1,-.95,.3)); sunto((.05,.35,-.93),.6,(.80,.92,.86),70)
    for n,e,c in(('SKY_ZENITH',2.3,(.66,.84,.80)),('SKY_WEST',.9,(.70,.86,.80)),('SKY_EAST',.9,(.62,.80,.82))): l=bpy.data.objects[n].data; l.energy=e; l.color=c
    lampposts(LAMPS); benches(BENCHES); near=LAMPS[2:]+((-5.5,-33.0),); lampon(1.9,(1,.60,.28),0); windows(.8,.3,(1,.55,.21)); [point((x,y,3.72),260,(1,.64,.32),.16) for x,y in near]
    P=Pile('NOTICE'); w=plain('boardwood',(.11,.045,.018),.28); k=plain('cork',(.36,.21,.10),.9); p,q=(.48,.64),(.68,.51)
    notice(P,-2.75,-15.2,math.radians(38),w,k,[p,p,q]); notice(P,2.8,-20.9,math.radians(-38),w,k,[p,q,p]); notice(P,-2.8,-26.6,math.radians(38),w,k,[q,p]); notice(P,2.8,-30.6,math.radians(-38),w,k,[p,q,p]); notice(P,-2.8,-34.0,math.radians(30),w,k,[p,q]); P.make()
    for x,y,a,c,t in((-3.05,-22.9,.5,(.72,.03,.03),(.80,.62,.38)),(3.0,-24.9,2.5,(.93,.50,.02),None),(2.35,-22.5,3.9,(.02,.27,.29),None),(-4.2,-29.2,.9,(.16,.09,.42),None),(3.9,-28.6,3.4,(.72,.03,.03),None),(3.4,-17.0,1.9,(.93,.50,.02),(.80,.10,.05))): umbrella(x,y,a,c,1.1+R.uniform(-.06,.1),trim=t)
    for n,d,s in(('paver',.36,.26),('ring_cream',.36,.26),('ring_dark',.6,.28),('granite',.6,.4),('trim',.75,.6),('creamstone',.68,.5),('brick',.82,.75),('brick_light',.82,.75),('slat',.6,.4),('concrete',.7,.6)): wet(n,d,s)
    L=[cloth('petal'+str(i),c,.3,rough=.35) for i,c in enumerate(((.50,.03,.02),(.60,.10,.03),(.22,.20,.04)))]
    litter(R,[(-6,-1.3,-34,-15,150,-.61),(1.3,6,-34,-15,150,-.61)],L)
    lp=bpy.data.lightprobes.new('WET','PLANE'); o=link(bpy.data.objects.new('WET',lp)); o.location=(1,-24,-.612); o.scale=(18,34,1); lp.influence_distance=.6; lp.clip_start=.02   # a true mirror for the whole floor
    glow([Vector((x,y,3.86)) for x,y in LAMPS+((-5.5,-26.6),(-5.5,-33.0))],.9,(1,.52,.20),.2,4)
    tint_sky(.32,.55,(.78,.98,.92))
    mist((.20,.275,.26),(.34,.41,.37),S,.0165,.88,3,16,3,.5)
    coarse()
