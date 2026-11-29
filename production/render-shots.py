"""Brief rendered camera paths from native Gear3 renderers. No photo plates."""
from pathlib import Path
import subprocess
import sys
from PIL import Image
from playback.inspector.core import Session
from tools.stars.promos import Scene, camera

out=Path("build/cast-reel")
W,H,FPS=1600,900,24
def encode(label,frames,f):
    path=out/(label+".mp4")
    options=["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
             "-r",str(FPS),"-i","-","-an","-c:v","libx264","-threads","3","-preset","veryfast",
             "-crf","17","-pix_fmt","yuv420p",str(path)]
    with subprocess.Popen(options,stdin=subprocess.PIPE) as ps:
        for i in range(frames):
            im=f(i/max(1,frames-1))
            if isinstance(im,bytes): im=Image.frombytes("RGB",(W,H),im)
            if i==frames//2: im.save(out/(label+".jpg"),quality=95)
            ps.stdin.write(im.tobytes())
        ps.stdin.close()
        if ps.wait(): raise RuntimeError(f"failed to encode {label}")

def sphere(key,frames,start,end):
    s=Session(key,(W,H))
    try:
        def render(t):
            s.c.lon,s.c.lat,q,s.c.fov=[a+(b-a)*t for a,b in zip(start,end)]
            s.c.clearance=s.radius*q
            s.c.seconds=0.
            return s.frame()
        encode(key,frames,render)
    finally: s.close()

jobs=set(sys.argv[1:] or ("moon","mars","quiet-hole","jupiter"))
if "moon" in jobs: sphere("moon",84,(22.,13.,2.65,42.),(48.,29.,1.06,48.))
if "mars" in jobs: sphere("mars",66,(-39.,-52.,3.05,35.),(-27.,-48.,2.75,35.))
if "quiet-hole" in jobs:
    s=Scene(Path("build/stellar/release-02/film/quiet-hole"),W,H)
    try:
        def render(t):
            opts=camera("quiet-hole",.13+.78*t,s)
            opts["exposure"]=2.4
            opts["offset"]=(-2.8,.6)
            return s.frame(**opts)
        encode("quiet-hole",72,render)
    finally: s.close()
if "jupiter" in jobs: sphere("jupiter",72,(-37.,-11.,2.72,35.),(-16.,-7.,2.40,35.))
