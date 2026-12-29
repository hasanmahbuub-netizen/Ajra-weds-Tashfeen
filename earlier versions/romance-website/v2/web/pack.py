# pack.py <frames dir> <out dir> <step> <crf> <w>x<h>
import base64,sys,os,subprocess,json,re,glob,shutil
src,out,step,crf,wh=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5]; w,h=map(int,wh.split('x')); G=12; SEG=120
os.makedirs(out,exist_ok=True); [os.remove(f) for f in glob.glob(out+'/*')]
F=sorted(glob.glob(src+'/*.jpg')); lst='/tmp/pack.txt'; open(lst,'w').write(''.join(f"file '{os.path.abspath(f)}'\nduration 0.0416667\n" for f in F))
raw='/tmp/pack.h264'
subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-fps_mode','passthrough','-vf',f'scale={w}:{h}:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','slow','-tune','film','-crf',crf,'-profile:v','high','-level','4.0','-bf','0','-g',str(G),'-keyint_min',str(G),'-sc_threshold','0','-refs','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-x264-params','aud=1:repeat-headers=1','-f','h264',raw])
b=open(raw,'rb').read(); at=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x09',b)]+[len(b)]
U=[b[at[i]:at[i+1]] for i in range(len(at)-1)]; assert len(U)==len(F),(len(U),len(F))
sps=b.index(b'\x00\x00\x00\x01\x67')+5 if b'\x00\x00\x00\x01\x67' in b else b.index(b'\x00\x00\x01\x67')+4; codec='avc1.'+b[sps:sps+3].hex()
seg=[]
for k in range(0,len(U),SEG): open(f'{out}/{k//SEG}.bin','wb').write(b''.join(U[k:k+SEG])); seg.append([len(u) for u in U[k:k+SEG]])
ss=12; tmp='/tmp/pack_st'; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp); st=[]
for i,f in enumerate(F[::max(1,ss//step)]): subprocess.check_call(['ffmpeg','-v','error','-y','-i',f,'-vf',f'scale={w*3//5//2*2}:-2:flags=lanczos','-q:v','6',f'{tmp}/{i:04d}.jpg'])
with open(out+'/stills.bin','wb') as o:
    for f in sorted(os.listdir(tmp)): d=open(f'{tmp}/{f}','rb').read(); o.write(d); st.append(len(d))
json.dump(dict(w=w,h=h,n=len(F),step=step,G=G,codec=codec,seg=seg,still=st,stillStep=max(1,ss//step)*step),open(out+'/film.json','w'))
print(codec,len(F),'film MB',round(len(b)/1e6,1),'stills MB',round(sum(st)/1e6,1))

# visitors on a public link are only served known types, so the film travels as base64 text
for f in glob.glob(out+'/*.bin'):
    json.dump(base64.b64encode(open(f,'rb').read()).decode(),open(f[:-3]+'json','w')); os.remove(f)
