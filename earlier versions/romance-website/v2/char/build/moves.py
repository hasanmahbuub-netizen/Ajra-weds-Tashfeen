from anim import *
S=lambda t,k=1,p=0:math.sin(2*math.pi*(k*t+p))
def blinkf(i,times): return max([0]+[max(0,1-abs(i-c)/(2.2)) for c in times])
def wide(b,base): return base+(1-base)*b
def bump(t,a,b,c,d): return ease(a,b,t)*(1-ease(c,d,t))
STRIDE=1.12;NW=28
def mk(R):
    aj=R.B.spec['g']=='female';Z=lambda b:R.H[b][2];legx=.070 if aj else .085;ankz=R.H['foot.L'][2];ankdy=R.H['foot.L'][1];shw=abs(R.H['upperarm.L'][0])
    ball=R.H['toe.L'];hipz=R.H['thigh.L'][2];sc=R.B.spec['H']/1.7
    def footik(P,d,y,x,pitch,lift=0,yaw=0,z=0):
        """pitch + = toe up (roll on the heel), - = heel up (roll on the ball). y = forward position of the ankle when flat"""
        sx=1 if d=='L' else -1;Y=Rz(yaw*sx);a=A3([0,0,ankz]);bl=A3([0,ball[1]-ankdy,.018]);he=A3([0,.035,0])
        if pitch>=0: r=Rx(-pitch);pt=he+r@(a-he);toe=np.eye(3)
        else: r=Rx(-pitch);pt=bl+r@(a-bl);toe=Rx(pitch*.75)
        pt=Y@pt+A3([x*sx,y,z+lift]);P.leg_=None;return pt,Y@r,toe
    def walk(t,i,carry=False,look=0.,smile=.5,bl=()):
        P=Pose(R);bob=-.016*math.cos(4*math.pi*(t-.06));sway=.018*S(t,1,0);drop=.030*sc
        P.hipoff=A3([sway,.0,bob-drop])
        yaw=7*S(t,1,.25);roll=(3.8 if aj else 2.6)*S(t,1,.02)
        # t=0: left heel strike
        P.eyes=(look*.35,0);tw=A3([0,0,0])
        P.torso(Rz(-yaw)@Ry(roll)@Rx(2.5),Rz(yaw*.6)@Ry(-roll*.6),Rz(yaw*.6)@Ry(-roll*.4),Rz(yaw*.7)@Rx(-1)@Ry(-roll*.25),Rz(-yaw*.35+look*.35)@Rx(1.0),Rz(-yaw*.4+look*.65)@Rx(-1.5+1.2*math.cos(4*math.pi*t))@Ry(-look*.08+1.2*S(t)))
        for d,ph in(('L',t),('R',(t+.5)%1)):
            st=.60;sx=1 if d=='L' else -1;front=-STRIDE*st/2
            if ph<st: y=front+STRIDE*ph;q=ph/st;pitch=20*(1-ease(0,.17,q))-34*ease(.62,1,q);lift=0
            else:
                q=(ph-st)/(1-st);e=q-math.sin(2*math.pi*q)/(2*math.pi)*.55;y=front+STRIDE*st*(1-e);pitch=-34*(1-ease(0,.45,q))+20*ease(.5,1,q);lift=.055*math.sin(math.pi*min(1,q*1.05))**1.2 if q<.95 else 0
            pt,f,toe=footik(P,d,y-.0,legx*.75,pitch,lift,yaw=5 if not aj else 3);P.leg(d,pt,[.10*sx,-1,.1],f,toe)
            if carry: continue
            sw=-math.cos(2*math.pi*(ph-.0))*(20 if not aj else 17);c=P.d['chest'];ab=.17 if aj else .15
            u=Rx(0)@A3([sx*ab,0,-1]);ud=Rx(sw)@N(u);fl=14+max(0,sw)*.75+4;fo=Rx(sw+fl)@N(A3([sx*ab*.4,0,-1]))
            P.armfk(d,ud,fo,[sx*.35,1,-.1],N(fo+A3([0,-.05,-.1])),[-sx,.25,.05],curl=[20,26,30,34],thumb=8)
        if carry: hug(P,t)
        P.face=dict(tuck=1. if aj and carry else 0,smile=smile,browup=.12,blink=blinkf(i,bl));return P
    def hug(P,t):
        ch=P.p['chest'];D=P.d['chest'];k=sc
        for d,sx in(('L',1),('R',-1)):
            tg=ch+D@A3([sx*(.055 if d=='L' else .075),-.235*k-(0.02 if not aj else 0),(-.035 if d=='L' else .060)*k]);P.arm(d,tg,[sx*.9,.45,-.6],D@A3([-sx*.93,-.18,.22]),D@A3([-sx*.12,1,.05]),curl=[24,26,28,30],thumb=5)
    def meet(t,i):
        """on the bridge: face to face, each holds a doll at the chest (as in carry) and holds it out to the other"""
        P=Pose(R);b=S(t,1.5)*.6;e=ease(19,41,i) if aj else ease(22,45,i);g=ease(38,54,i);nod=bump(i,14,24,30,42);P.hipoff=A3([0,-.012*e,-.012]);l=3.0*e
        up=(-9.5-1.5*e) if aj else (9+1.5*e)
        P.torso(Rx(1.0+l*.3),Rx(.8+l*.35+.3*b),Rx(.4+l*.35),Rx(-1.0-.5*b),Rx(up*.4+3*nod*(1 if aj else .5)),Rx(up*.6-l*.5+5*nod*(1 if aj else .5))@Ry((3.5 if aj else -2.5)*g)@Rz(.6*S(t,1)))
        P.hairb=30 if aj else 0
        P.eyes=(0,(-2 if aj else 2)*(1-nod)+7*nod)
        for d,sx in(('L',1),('R',-1)):
            pt,f,toe=footik(P,d,-.012*sx,legx*.95,0,yaw=7);P.leg(d,pt,[.14*sx,-1,0],f,toe)
        ch=P.p['chest'];D=Rx(1.5);fw=.15*e
        for d,sx in(('L',1),('R',-1)):
            tg=ch*A3([1,0,0])+A3([0,R.H['chest'][1],R.H['chest'][2]-.012])+D@A3([sx*(.055 if d=='L' else .075),-.235*sc-(0.02 if not aj else 0),(-.035 if d=='L' else .060)*sc])+A3([0,-fw,(.055 if aj else -.070)*e]);P.arm(d,tg,[sx*.9,.45,-.6],D@A3([-sx*.93,-.18,.22]),D@A3([-sx*.12,1,.05]),curl=[24,26,28,30],thumb=5)
        P.face=dict(tuck=1. if aj else 0,smile=.5+.35*ease(20,42,i)+(.30 if aj else .34)*g,grin=0,browup=.12+.38*bump(i,22,36,50,70),blink=wide(blinkf(i,[9,64] if aj else [15,67]),-.05*g if aj else -.06*g));return P
    def breathe(t): return S(t,2)*.7
    def stand(t,i,**k):
        P=Pose(R);w=S(t,1)*.5+.5;sh=.020;P.hipoff=A3([sh*(1 if aj else -1),0,-.012]);b=breathe(t);r=2.6 if aj else -1.8
        P.torso(Ry(r)@Rz(3),Ry(-r*.6)@Rx(.3*b),Ry(-r*.5),Rx(-1-.5*b),Rx(2)@Rz(2*S(t)),Rx(-2+.6*S(t,2,.2))@Rz(3*S(t,1,.1))@Ry(-1.5))
        for d,sx in(('L',1),('R',-1)):
            pt,f,toe=footik(P,d,-.02*sx,legx*1.05,0,yaw=9);P.leg(d,pt,[.18*sx,-1,0],f,toe)
            ud=A3([sx*.15,.02,-1]);fo=A3([sx*.03,-.20,-1]);P.armfk(d,ud,fo,[sx*.4,1,0],N(fo+A3([0,-.05,-.1])),[-sx,.3,0],curl=[20,26,30,34],sh=Ry(-.4*b*sx))
        P.face=dict(smile=.55,browup=.1+.1*max(0,S(t)),blink=blinkf(i,[14,61]));return P
    def seat(P,seatz,lean,b,back=0,yaw=0,roll=0,neck=(0,0,0),head=(0,0,0),drop=None):
        P.hipoff=A3([0,back,seatz+(.092 if aj else .098)-hipz]);
        P.torso(Rx(-6+lean*.35)@Rz(yaw*.2),Rx(lean*.25+3)@Rz(yaw*.2),Rx(lean*.25+2+.25*b)@Rz(yaw*.3),Rx(lean*.15-.6*b)@Rz(yaw*.3)@Ry(roll),Rx(neck[0])@Rz(neck[1])@Ry(neck[2]),Rx(head[0])@Rz(head[1])@Ry(head[2]))
    def legsit(P,fy,fx,zf=0,yaw=8,kx=.12):
        for d,sx in(('L',1),('R',-1)):
            f_=fy if not isinstance(fy,dict) else fy[d];pt,f,toe=footik(P,d,f_,fx,0,yaw=yaw,z=zf);P.leg(d,pt,[kx*sx,-1,1.2],f,toe)
    def kneept(P,d,fr=.72,up=.0):
        a=P.p['thigh.'+d];k=P.p['shin.'+d];return a+(k-a)*fr+A3([0,0,up])
    def steps(t,i,look=(0,0,0),w=0.,sm=.6,lean=14,eyes=(0,0),hd=(0,0,0),gl=False):
        """seat 0.32, feet on the ground in front; Ajra on viewer's left, Tashfeen on viewer's right"""
        tow=1 if aj else -1
        if gl:  # now and then they turn to each other and lean in
            g=bump(t,.14,.22,.40,.50)+.8*bump(t,.70,.77,.86,.95) if aj else bump(t,.24,.31,.46,.56)+.5*bump(t,.74,.80,.86,.93)
            look=(look[0]+3*g,look[1]+tow*25*g,look[2]+tow*5*g);eyes=(eyes[0]+tow*9*g,eyes[1]);sm=sm+.45*g
        P=Pose(R);b=breathe(t*(2 if gl else 1));P.eyes=eyes;l=lean+(4 if not aj else 0)
        seat(P,.32,l,b,yaw=0,roll=0,neck=(-l*.45+look[0]*.4,look[1]*.4,look[2]*.4+tow*1),head=(-l*.35+look[0]*.6+hd[0]+.5*S(t,2,.2),look[1]*.6+hd[1]+1.2*S(t),look[2]*.6+hd[2]+tow*2.5))
        if aj: legsit(P,{'L':-.44*sc,'R':-.40*sc},.075,yaw=5,kx=.06)
        else: legsit(P,{'L':-.50*sc,'R':-.42*sc},.145,yaw=12,kx=.25)
        for d,sx in(('L',1),('R',-1)):
            if d=='R' and aj and w>=1 or (d=='L' and not aj and w>=1): continue
            if aj: # hands folded over the knees
                kl=kneept(P,'L',.80);kr=kneept(P,'R',.80);k=(kl*.6+kr*.4) if d=='R' else kl*.75+kr*.25;tg=k+(A3([.085,.050,.112]) if d=='L' else A3([-.050,.030,.140]));P.arm(d,tg,[sx*.9,.35,-.5],[-sx*.86,-.50,.02],[-.10*sx,-.10,-1],curl=[12,14,17,20],thumb=4)
            else:  # forearms resting on the thighs, hands loosely together
                k=kneept(P,d,.90);tg=A3([sx*.060,k[1]-.075,k[2]+.055]);P.arm(d,tg,[sx*1,.35,-.45],[-sx*.45,-.85,-.35],[-sx*.72,.15,-.62],curl=[28,34,38,40],thumb=14)
        P.face=dict(smile=sm,browup=.12+(.2*g if gl else 0),blink=blinkf(i,[20,70] if not gl else ([24,71,128,183] if aj else [40,98,137,171])));return P
    def lerpP(A,B,w):
        """blend two poses by rotations (B over A)"""
        if w<=0:return A
        if w>=1:return B
        P=Pose(R);P.face={k:A.face.get(k,0)*(1-w)+B.face.get(k,0)*w for k in FACE};P.p['hips']=A.p['hips']*(1-w)+B.p['hips']*w
        for Q in(A,B): Q.basis()
        qa={};
        for b in R.names:
            if b.startswith('hair'): continue
            p=PAR[b];pa=A.d[p] if p else np.eye(3);pb=B.d[p] if p else np.eye(3);a=Matrix((pa.T@A.d[b]).tolist()).to_quaternion();c=Matrix((pb.T@B.d[b]).tolist()).to_quaternion();r=A3(a.slerp(c,w).to_matrix());P.d[b]=(P.d[p] if p else np.eye(3))@r
            if p:P.p[b]=P.fkpos(b,p)
        return P
    def wavearm(P,t,d,up=1.,nw=3):
        sx=1 if d=='L' else -1;s0=P.p['chest']+P.d['chest']@(R.H['upperarm.'+d]-R.H['chest']);sw=math.sin(2*math.pi*t*nw)
        ud=A3([sx*.62,-.42,-.42]);fo=A3([sx*(.18+.20*sw),-.30,1]);fd=N(fo+A3([sx*.16*sw,0,.2]));P.armfk(d,ud,fo,[sx*.8,.4,-.7],fd,[-sx*.12,-1,.1],curl=[7,8,9,11],thumb=-4,sh=Ry(-7*sx))
    def wave(t,i,base):
        w=bump(t,.05,.24,.76,.96);d='R' if aj else 'L';A=base(t,i)
        if base is steps: A=steps(t,i,look=(-3*w,0,0),sm=.6)
        import copy;B=copy.deepcopy({'d':A.d,'p':A.p});Q=Pose(R);Q.d,Q.p=B['d'],B['p'];Q.d={k:v for k,v in Q.d.items() if not(k.endswith('.'+d) and k[0] in 'fh' and not k.startswith('foot'))};wavearm(Q,(t-.2)/.6 if True else 0,d);Q.face=dict(A.face)
        Q.face.update(grin=.75*1,smile=.15,browup=.45);P=lerpP(A,Q,w);P.face['blink']=blinkf(i,[10,80]);return P
    def write(t,i,up=0.):
        """seat 0.45, writing arm 0.70 on the right, notebook in front of the chest"""
        P=Pose(R);b=breathe(t);l=17-9*up;P.eyes=(-3*(1-up)+2.0*S(t,3)*(1-up),(20)*(1-up));P.hairb=16 if aj else 0;tb=.70
        seat(P,.45,l,b,yaw=-4,roll=1.5*(1-up),neck=(5*(1-up)-3*up,0,0),head=((4 if aj else 6)*(1-up)-5*up+.5*S(t,2),-4*(1-up)+2*S(t,1)*(1-up)+4*up,(4 if aj else -3)*(1-up)+3*up))
        legsit(P,{'L':-.36*sc,'R':-.45*sc} if aj else {'L':-.52*sc,'R':-.38*sc},.09 if aj else .12,yaw=8,kx=.12)
        # pen hand: small strokes travelling along a line, returning to start the next
        u=(t*3)%1;line=(ease(0,.84,u) if u<.84 else 1-ease(.84,1,u));lift=.006*bump(u,.82,.88,.95,1.);x=-.105+.085*line-.0;st=1-up
        px=x+.0035*math.sin(t*2*math.pi*18)*st*(u<.84);py=-.315*(1 if aj else 1.07)+.004*math.sin(t*2*math.pi*18+1.3)*st*(u<.84)
        P.arm('R',[px-.055,py+.085,tb+.064+lift],[-.95,.25,-.45],[.50,-.80,-.33],[.62,.12,-.72],curl=[44,50,56,60],thumb=26)
        P.arm('L',[.150,py+.070,tb+.034],[.95,.3,-.45],[-.72,-.68,-.06],[-.04,-.02,-1],curl=[10,12,14,16],thumb=2)
        P.face=dict(smile=.28+.4*up,look_down=.62*(1-up),browup=.12+.35*up,blink=blinkf(i,[31,77]));return P
    def writeup(t,i):
        w=bump(t,.18,.36,.80,.97);P=write(t,i,up=w);P.face['blink']=blinkf(i,[17,60]);return P
    def lookup(t,i):
        w=1-bump(t,.10,.34,2,3);tow=1 if aj else -1
        P=steps(t,i,look=((10 if aj else 14)*w,tow*24*w,0),eyes=(tow*8*w,3*w),sm=.35+.45*(1-w));P.face['blink']=blinkf(i,[13,66]);P.face['look_down']=.25*w;P.face['browup']=.1+.35*bump(t,.15,.3,.5,.8);P.face['grin']=0;return P
    def laugh(t,i):
        w=bump(t,.04,.18,.72,.97);sh=math.sin(t*2*math.pi*7)*w;tow=1 if aj else -1
        P=steps(t,i,look=((-9 if aj else -7)*w+2.2*sh,tow*13*w,tow*6*w),lean=14-7*w+1.6*sh,sm=.6*(1-w)+.1);P.face.update(grin=.95*w,open=.30*w*(.7+.3*sh),browup=.4*w,look_down=0,blink=(-.07 if aj else -.16)*w);return P
    def lean(t,i):
        """the evening photograph: Ajra (viewer's left) tilts the head to Tashfeen's shoulder; place Tashfeen at x=+0.36, y=+0.05 from Ajra"""
        P=Pose(R);b=breathe(t)
        if aj:
            P.hipoff=A3([.030,0,-.012]);P.torso(Ry(3)@Rz(8),Ry(2)@Rx(.3*b),Ry(3),Ry(2)@Rx(-1-.5*b),Ry(5)@Rz(-5),Ry(11+.5*S(t))@Rz(-6)@Rx(1.5))
            for d,sx in(('L',1),('R',-1)): pt,f,toe=footik(P,d,-.03*sx,legx,0,yaw=8);P.leg(d,pt,[.15*sx,-1,0],f,toe)
            P.arm('R',[-.150,-.215,.800],[-1,.6,-.2],[.42,-.12,-.90],[.25,.95,-.05],curl=[12,15,18,22],thumb=4);P.armfk('L',[.10,.16,-1],[.22,.05,-1],[.3,1,0],[.1,-.05,-1],[-.9,.3,0],curl=[18,22,26,30])
            P.face=dict(smile=.62,browup=.05,blink=blinkf(i,[22,74]))
        else:
            P.hipoff=A3([-.015,0,-.012]);P.torso(Ry(-1.5)@Rz(-5),Ry(-1)@Rx(.3*b),Ry(-1),Rx(-1-.5*b),Ry(-2)@Rx(2),Ry(-4+.4*S(t))@Rx(3)@Rz(2))
            for d,sx in(('L',1),('R',-1)): pt,f,toe=footik(P,d,.02*sx,legx*1.05,0,yaw=10);P.leg(d,pt,[.15*sx,-1,0],f,toe)
            P.armfk('L',[.17,.03,-1],[.02,-.16,-1],[.5,1,0],[-.02,-.12,-1],[-.55,.8,0],curl=[24,28,32,34]);P.arm('R',[-.590,.045,1.13],[-.3,1,-.6],[.10,-.93,-.35],[1,.15,-.1],curl=[16,18,20,24],thumb=2)
            P.face=dict(grin=.72,smile=.1,browup=.1,blink=blinkf(i,[30,80]))
        return P
    R.laugh=laugh;n='AJRA_' if aj else 'TASHFEEN_';tow=1 if aj else -1
    import functools as ft
    R.lerpP=lerpP;R.stand=stand;R.walk=walk;R.steps=steps;R.write=write
    return {n+'walk':(ft.partial(walk),NW,True),n+'walk_together':(lambda t,i:walk((t*4)%1 if t<1 else 0,i,look=tow*26*bump(t,.10,.24,.62,.80),smile=.5+.4*bump(t,.2,.3,.6,.8),bl=(17,66)),NW*4,True),n+'carry':(lambda t,i:walk(t,i,carry=True,smile=.6),NW,True),
      n+'idle_stand':(stand,96,True),n+'sit_steps':(lambda t,i:steps(t,i,gl=True),192,True),n+'sit_chair_write':(write,96,True),n+'sit_chair_look_up':(writeup,96,True),n+'wave':(lambda t,i:wave(t,i,stand),96,True),n+'sit_wave':(lambda t,i:wave(t,i,steps),96,True),
      n+'look_up_smile':(lookup,72,False),n+'laugh':(laugh,72,True),n+'lean_together':(lean,96,True),n+'meet':(meet,71,False)}
