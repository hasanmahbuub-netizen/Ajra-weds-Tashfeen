# join2.py OUT : OUT_s = sky only (904-940) dissolves into the bridge, then OUT_x dissolves the shots; result in OUT_j
import sys,os,glob,subprocess,shutil
O=sys.argv[1]; J=O+'_j'; shutil.rmtree(J,ignore_errors=True); os.makedirs(J)
RUN=[(613,620),(738,750),(931,940),(1069,1080)]
def mix(a,b,w,o): subprocess.check_call(['ffmpeg','-v','error','-y','-i',a,'-i',b,'-filter_complex',f'[0][1]blend=all_expr=A*{1-w:.4f}+B*{w:.4f}','-q:v','1',o])
for p in sorted(glob.glob(O+'/*.jpg')):
    f=int(os.path.basename(p)[:4]); k=f'{f:04d}.jpg'; src=p; y=f'{O}_s/{k}'
    if 904<=f<=940 and os.path.exists(y):
        w=min(1,(f-903)/17); w=w*w*(3-2*w)
        if w<1: mix(p,y,w,'/tmp/js.jpg'); src='/tmp/js.jpg'
        else: src=y
    x=f'{O}_x/{k}'; r=next((r for r in RUN if r[0]<=f<=r[1]),None)
    if r and os.path.exists(x): w=(f-r[0]+1)/(r[1]-r[0]+2); mix(src,x,w*w*(3-2*w),f'{J}/{k}')
    elif src==p: os.link(p,f'{J}/{k}')
    else: shutil.copy(src,f'{J}/{k}')
print(len(os.listdir(J)))
