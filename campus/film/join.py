#!/usr/bin/env python3
"""Joins the six clips into the_other_end.mp4 and copies it into the site: python3 join.py"""
import os, shutil, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
X, HOLD = .35, .8
# start and length kept of each clip: 1 without the branch that fades in, 2 without a small jump, 6 without the change on the small screen
CUT = [(1.4, 3.6), (.25, 4.75), (0, 5), (0, 5), (0, 5), (.9, 6.1)]
f, L = [], []
for i, (s, n) in enumerate(CUT):
    first = i == 0
    f.append(f"[{i}:v]trim={s}:{s+n:.3f},setpts=PTS-STARTPTS,fps=24,format=yuv420p" + (f",tpad=start_mode=clone:start_duration={HOLD}" if first else "") + f",settb=AVTB[v{i}]")
    f.append(f"[{i}:a]atrim={s}:{s+n:.3f},asetpts=PTS-STARTPTS,aresample=48000" + (f",adelay={int(HOLD*1000)}:all=1" if first else "") + f"[a{i}]")
    L.append(n + (HOLD if first else 0))
t, v, a = 0, "v0", "a0"
for i in range(1, 6):
    t += L[i-1] - X
    f.append(f"[{v}][v{i}]xfade=transition=fade:duration={X}:offset={t:.3f}[x{i}]"); f.append(f"[{a}][a{i}]acrossfade=d={X}[y{i}]"); v, a = f"x{i}", f"y{i}"
T = t + L[5]
f.append(f"[{v}]fade=in:st=0:d=0.8,fade=out:st={T-1:.3f}:d=1[v]"); f.append(f"[{a}]loudnorm=I=-24:TP=-3,afade=in:d=0.8,afade=out:st={T-1.2:.3f}:d=1.2[a]")
cmd = ["ffmpeg", "-v", "error", "-y"]
for i in range(1, 7): cmd += ["-i", f"clips/scene-0{i}.mp4"]
subprocess.run(cmd + ["-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-g", "48", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "the_other_end.mp4"], check=True)
os.makedirs("../site/film", exist_ok=True); shutil.copy("the_other_end.mp4", "../site/film/film.mp4")
print(round(T, 2), "seconds,", os.path.getsize("the_other_end.mp4") // 1000, "KB")
