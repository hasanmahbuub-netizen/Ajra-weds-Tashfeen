# season_evening.py: the last evening. Painted night, bulbs and long cloth in yellow and purple over the lane, prints on cords, clay lamps along the way.
def sheet(P,a,b,side,w,sag,m,R,folds=5,tie=.35):
    """A long cloth hung between two points, gathered where it is tied."""
    a,b,side=Vector(a),Vector(b),Vector(side).normalized(); n,k=36,30; V=[]; ph=R.uniform(0,6); wob=R.uniform(-.12,.12)
    for i in range(n+1):
        s=i/n; g=tie+(1-tie)*math.sin(math.pi*s)**.55; c=a.lerp(b,s)-UP*sag*4*s*(1-s)
        for j in range(k+1): t=j/k-.5; V.append(c+side*(t*w*g+wob*math.sin(s*5))+UP*(math.sin(t*2*math.pi*folds+ph+s*1.7)*.055*(1.5-g)-abs(t)**2*w*.38*g+math.sin(s*9+t*4+ph)*.03))
    P.add(V,[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(n) for j in range(k)],m,True); return V,n,k
def evening():
    R=random.Random(23); clear()
    for c in bpy.data.collections:
        if c.name.startswith('LIGHT_DUSK'): c.hide_viewport=False
    bpy.context.view_layer.update()
    yel=cloth('cloth_yellow',(.92,.47,.03),.5); pur=cloth('cloth_purple',(.27,.055,.50),.5); cre=cloth('cloth_cream',(.86,.70,.48),.5)
    for n,c in(('yellow',(.92,.47,.03)),('violet',(.27,.055,.50))): pbsdf(bpy.data.materials[n]).inputs['Base Color'].default_value=(*c,1)
    lampposts(LAMPS); benches(BENCHES); lampon(1.7,(1,.60,.27),70,LAMPS); windows(.95,.42,(1,.50,.17))
    for n in('BULBS','BULB_WIRES'): bpy.data.objects[n].hide_viewport=True; bpy.data.objects[n].name=n+'_GLASS'
    bpy.data.objects['DRAPES'].visible_shadow=False
    z=bpy.data.objects['SKY_ZENITH.001'].data; z.energy=.46; z.color=(.33,.27,.80)
    for q in((-14,-11,4.2),(-14,-19,4.2),(-14,-27,4.2),(17,-9,3.2),(17,-16,3.2)): point(q,170,(1,.60,.28),.5,shadow=False)      # warm light under the arches
    met=plain('postwood',(.13,.07,.035),.6); wire=plain('cordblack',(.02,.018,.015),.7); jute=plain('jute',(.45,.32,.17),.9); peg=plain('peg',(.55,.36,.17),.8)
    blb=plain('bulb_s',(1,.62,.26),.3,16); spk=plain('spark',(1,.74,.42),.3,11); X=3.95; Z=3.95; ROW=[-10.8-3.7*k for k in range(6)]
    F=Pile('EVENING_POSTS'); B=Pile('EVENING_BULBS'); W=Pile('EVENING_WIRES'); C=Pile('EVENING_CLOTH'); G=Pile('MARIGOLD'); H=[]; mg=[plain('marigold'+str(i),c,.85) for i,c in enumerate(((.90,.26,.01),(.95,.48,.02)))]
    for y in ROW:
        for s in(-1,1):
            F.tube([(s*X,y,FLOOR),(s*X,y,Z+.12)],.045,met,10); F.tube([(s*X,y,FLOOR),(s*X,y,FLOOR+.10)],.17,met,14)
            for q in range(3):                                   # marigold strings on the posts
                a=2*math.pi*q/3+R.uniform(0,1); L_=R.uniform(.9,1.7)
                for i in range(int(L_/.062)): t=i*.062; G.ball((s*X+math.cos(a)*(.07+.05*math.sin(t*2)),y+math.sin(a)*(.07+.05*math.sin(t*2)),Z-.05-t),.037,mg[(i//4)%2],7,5)
    def string(a,b,sag,step=.46):
        a,b=Vector(a),Vector(b); f=lambda s:a.lerp(b,s)-UP*sag*4*s*(1-s); W.tube([f(i/24) for i in range(25)],.006,wire,5); n=int((b-a).length/step)
        for i in range(1,n): p=f(i/n); W.tube([p,p-UP*.05],.012,wire,5); q=p-UP*.095; B.ball(q,.04,blb,10,7); H.append(q)
    for k,y in enumerate(ROW):
        string((-X,y,Z),(X,y,Z),.55)
        if k<5:
            y2=ROW[k+1]; string((-X,y,Z),(X,y2,Z),.7); string((X,y,Z),(-X,y2,Z),.7); [string((s*X,y,Z),(s*X,y2,Z),.35) for s in(-1,1)]
    sp=[]
    def lit(v,n,k,m):
        for j in(1,k-1):
            for i in range(1,n,1): p=v[i*(k+1)+j]; sp.append(p-UP*.02)
    for k in range(5):
        y,y2=ROW[k],ROW[k+1]
        for i,x in enumerate((-2.45,0,2.45)):
            if i!=1 or k%2==0: lit(*sheet(C,(x,y,Z+.05),(x,y2,Z+.05),(1,0,0),1.25,.52,(yel,pur)[(i+k)%2],R),0)
    for x,m in((-1.6,pur),(1.6,yel)): lit(*sheet(C,(x*1.5,-9.3,4.9),(x*1.5,ROW[0],Z+.05),(1,0,0),1.2,.2,m,R),0)
    for p in sp: B.ball(p,.012,spk,6,4)
    # prints on cords, a little to each side of the way, turned to whoever comes from the steps
    p_,q_=(.42,.56),(.60,.45); E_=[]
    for x,y,a,S_ in((-2.75,-6.3,40,(p_,q_,p_)),(2.75,-9.2,-40,(q_,p_)),(-2.7,-12.6,40,(p_,p_,q_)),(2.7,-15.9,-40,(p_,q_)),(-2.7,-19.3,40,(q_,p_)),(2.7,-22.8,-40,(p_,p_))):
        n=yaw(math.radians(a)); r=UP.cross(n); w=sum(s[0] for s in S_)+.13*(len(S_)+1); c=Vector((x,y,0)); top=FLOOR+1.95
        for s in(-1,1): e=c+r*s*(w/2+.05); F.tube([(e.x,e.y,FLOOR),(e.x,e.y,top+.32)],.024,peg,9); F.tube([(e.x,e.y,FLOOR),(e.x,e.y,FLOOR+.07)],.13,peg,12)
        f=lambda t:c+r*t+UP*(top-.05*(1-(2*t/w)**2)); W.tube([f(-w/2-.05+i*(w+.1)/14) for i in range(15)],.005,jute,6)
        g=lambda t:c+r*t+UP*(top+.29-.10*(1-(2*t/w)**2)); W.tube([g(-w/2-.05+i*(w+.1)/14) for i in range(15)],.004,wire,5)
        for i in range(1,9): v=g(-w/2+i*w/9)-UP*.03; B.ball(v,.018,blb,8,6); E_.append(v)
        t=-w/2+.13
        for i,(pw,ph) in enumerate(S_):
            m=f(t+pw/2); photo(m-UP*(ph/2-.015)+n*.012,n,pw,ph,R.uniform(-.02,.02))
            for d in(-1,1): F.slab(f(t+pw/2+d*pw*.36)+n*.018-UP*.012,r,UP,n,.016,.075,.022,peg)
            t+=pw+.13
        point(tuple(c+n*.75+UP*(FLOOR+2.35)),13,(1,.74,.46),.12,res=.03)
    # clay lamps along both sides of the way
    clay=plain('clay',(.36,.12,.045),.8); fl=plain('bulb_flame',(1,.50,.13),.4,26); D=Pile('CLAY_LAMPS'); Q=[]
    for i in range(24):
        for s in(-1,1):
            x,y=s*(1.62+R.uniform(-.05,.05)),-4.9-i*.95+R.uniform(-.1,.1); D.tube([(x,y,FLOOR+.03),(x,y,FLOOR+.045),(x,y,FLOOR+.072)],.05,clay,12); D.ball((x+.03*s,y,FLOOR+.098),.013,fl,6,5); D.ball((x+.03*s,y,FLOOR+.118),.008,fl,6,5); Q.append(Vector((x,y,FLOOR+.105)))
            if i%4==1: point((x,y,FLOOR+.22),1.1,(1,.52,.2),.04,shadow=False)
    for u in(F,W,G,D): u.make(nodepth=u is W)
    B.make(nodepth=True,shadow=False); C.make(shadow=False)
    for k,y in enumerate(ROW[:5]): point((0,y-1.85,1.9),36,(1,.60,.24),.3); [point((s*3.1,y,2.5),24,(1,.60,.26),.2,res=.08) for s in(-1,1)]
    glow(H,.2,(1,.45,.12),.16,6); glow(E_,.1,(1,.48,.14),.16,6); glow(Q,.12,(1,.36,.07),.25,6); glow([Vector((x,y,3.86)) for x,y in LAMPS],.85,(1,.52,.20),.16,4)
    tint_sky(1.05,.72,(1.10,.86,1.12),.545)
    mist((.050,.042,.125),(.11,.065,.12),(0,-1,.05),.012,.8,8,16,4,.22)
    coarse()
    for i,l in enumerate(o for o in bpy.data.objects if o.name.startswith('BULB_L')): l.data.use_shadow=i%4==0
