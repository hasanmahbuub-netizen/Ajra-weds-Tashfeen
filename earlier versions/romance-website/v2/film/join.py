# join.py OUT : dissolve the overlap frames in OUT_x into OUT, result in OUT_j (hard links for the rest)
import sys,os,glob,subprocess,shutil
O=sys.argv[1]; J=O+'_j'; shutil.rmtree(J,ignore_errors=True); os.makedirs(J)
RUN=[(613,620),(738,750),(931,940),(1069,1080)]
for p in sorted(glob.glob(O+'/*.jpg')):
    f=int(os.path.basename(p)[:4]); x=f'{O}_x/{f:04d}.jpg'; r=next((r for r in RUN if r[0]<=f<=r[1]),None)
    if r and os.path.exists(x):
        w=(f-r[0]+1)/(r[1]-r[0]+2); w=w*w*(3-2*w)
        subprocess.check_call(['ffmpeg','-v','error','-y','-i',p,'-i',x,'-filter_complex',f'[0][1]blend=all_expr=A*{1-w:.4f}+B*{w:.4f}','-q:v','1',f'{J}/{f:04d}.jpg'])
    else: os.link(p,f'{J}/{f:04d}.jpg')
print(len(os.listdir(J)))
