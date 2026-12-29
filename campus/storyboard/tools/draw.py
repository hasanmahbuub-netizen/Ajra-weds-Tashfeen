# draws the way of the camera and of the two on the plans      python3 tools/draw.py <folder with plan_*.jpg/json and way_*.json>
import json,sys,math;from PIL import Image,ImageDraw,ImageEnhance
S=sys.argv[1];P=dict(classroom='classroom',canteen='canteen',hall='audi',gallery='plaza_morning',expo='expo',falgun='plaza_falgun',boishakh='plaza_boishakh',lights='plaza_evening',campus='campus')
INK=(28,60,92);AJ=(46,92,168);TA=(176,62,40)
for w,p in P.items():
    im=Image.open(f'{S}/plan_{p}.jpg').convert('RGB');W=json.load(open(f'{S}/way_{w}.json'))
    if w in('campus','expo'): f=lambda q:(q[0]*im.width,q[1]*im.height)
    else:
        J=json.load(open(f'{S}/plan_{p}.json'));lo,hi=J['lo'],J['hi'];sx=im.width/(hi[0]-lo[0]);sy=im.height/(hi[1]-lo[1]);f=lambda q:((q[0]-lo[0])*sx,(hi[1]-q[1])*sy)
    cam=[(t,f(c),f(l)) for t,c,l in W['cam']];pair=[[f(q) for q in r] for r in W['pair']]
    X=[c[1][0] for c in cam]+[q[0] for r in pair for q in r];Y=[c[1][1] for c in cam]+[q[1] for r in pair for q in r]
    if w=='campus': box=[min(X)-120,60,1230,max(Y)+60]
    elif w in('gallery','falgun','boishakh','lights'): m=5.5*sx;box=[min(X)-m,min(Y)-3*sx,max(X)+m,max(Y)+5*sx]
    else: box=[0,0,im.width,im.height]
    box=[max(0,box[0]),max(0,box[1]),min(im.width,box[2]),min(im.height,box[3])];box=[int(b) for b in box];im=im.crop(box);k=1500/max(im.size)
    im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS);im=Image.blend(ImageEnhance.Color(im).enhance(.6),Image.new('RGB',im.size,(247,244,238)),.38)
    g=lambda q:((q[0]-box[0])*k,(q[1]-box[1])*k);C=[(t,g(c),g(l)) for t,c,l in cam];R=[[g(q) for q in r] for r in pair];A=4
    big=Image.new('RGBA',(im.width*2,im.height*2),(0,0,0,0));d=ImageDraw.Draw(big);z=lambda q:(q[0]*2,q[1]*2)
    def cone(i,a):
        t,c,l=C[i];an=math.atan2(l[1]-c[1],l[0]-c[0]);L=130
        d.polygon([z(c)]+[z((c[0]+L*math.cos(an+o),c[1]+L*math.sin(an+o))) for o in [x*.45/6 for x in range(-6,7)]],fill=INK+(a,))
    n=len(C)-1;mid=min(range(n+1),key=lambda i:abs(C[i][0]-dict(campus=5.6,classroom=5.3,canteen=5,hall=4,expo=4.5,gallery=4,falgun=4.6,boishakh=4,lights=4.8)[w]))
    for i,a in((0,46),(mid,60),(n,86)): cone(i,a)
    d.line([z(c[1]) for c in C],fill=(255,255,255,235),width=26,joint='curve');d.line([z(c[1]) for c in C],fill=INK+(255,),width=13,joint='curve')
    for r,col in zip(R,(AJ,TA)):
        if len(r)>1: d.line([z(q) for q in r],fill=col+(150,),width=8,joint='curve')
        if r: x,y=z(r[-1]);d.ellipse([x-24,y-24,x+24,y+24],fill=col+(255,),outline=(255,255,255,255),width=6)
    from PIL import ImageFont;F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf',46)
    for i,s in((0,'1'),(mid,'2'),(n,'3')):
        x,y=z(C[i][1]);d.ellipse([x-36,y-36,x+36,y+36],fill=(255,255,255,255),outline=INK+(255,),width=8);d.text((x,y),s,font=F,fill=INK+(255,),anchor='mm')
    im.paste(big.resize(im.size,Image.LANCZOS),(0,0),big.resize(im.size,Image.LANCZOS));im.save(f'plans/{w}.jpg',quality=88);print(w,im.size)
