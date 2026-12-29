# season_morning.py: the first day. A low winter sun down the lane, thin mist, a few leaves, a bicycle.
def morning():
    R=random.Random(11); clear(); gone(lambda o:o.name=='CUPS')
    S=Vector((.13,-.93,.36))                      # towards the sun: down the lane, above the far building
    for o in bpy.data.objects:                    # the bridge and the far building would keep the lane in shade until noon
        if o.name.startswith(('Bridge_','Admin_','Portico_')): o.visible_shadow=False
    sunto(-S,10.5,(1,.70,.40),1.4)
    for n,e,c in(('SKY_ZENITH',2.0,(.64,.66,1)),('SKY_WEST',.9,(1,.80,.60)),('SKY_EAST',.8,(.62,.74,1))): l=bpy.data.objects[n].data; l.energy=e; l.color=c
    lampposts(LAMPS); benches(BENCHES)
    P=Pile('NOTICE'); w=plain('boardwood',(.20,.095,.04),.6); k=plain('cork',(.47,.29,.15),.95); p,q=(.48,.64),(.68,.51)
    notice(P,-2.75,-6.9,math.radians(38),w,k,[p,q,p]); notice(P,2.8,-10.9,math.radians(-38),w,k,[q,p,p,q]); notice(P,-2.75,-15.2,math.radians(38),w,k,[p,p,q]); P.make()
    bicycle(3.75,-8.35,math.radians(118))
    L=[cloth('leaf'+str(i),c,.35) for i,c in enumerate(((.55,.30,.04),(.42,.16,.03),(.62,.42,.08),(.24,.10,.03),(.30,.28,.05)))]
    litter(R,[(-11,-3,-8,-5,200,-.61),(-6,6,-9,-5,150,-.61),(1.3,9,-16,-5,170,-.61),(-7,-1.3,-20,-8,150,-.61),(-4,-1.3,-17,-5,60,-.61),(1.3,4,-20,-5,60,-.61)],L)
    tint_sky(1.12,1.0)
    mist((.36,.49,.76),(1.12,.76,.43),S,.0165,.84,3,11,8,.5,1.0)
    dapple(((-2.6,-5.4,15),(2.6,-13.2,16)),S)
    coarse()
