"""Private Cast A Planet offline orbital pass recipe. Run from the engine root."""
import importlib.util, subprocess, json
from pathlib import Path
from playback.inspector.core import Camera
out=Path("build/cast-catalog")
renderer=Path("playback/inspector/solar.py")
(out/"solar.py").write_text(renderer.read_text())
shader=renderer.with_suffix(".frag").read_text()
# Reduce the artistic fill in these two remote, directionally lit orbital shots.
assert ".018+.982*lit" in shader
(out/"solar.frag").write_text(shader.replace(".018+.982*lit",".002+.998*lit"))
spec=importlib.util.spec_from_file_location("cast_solar",out/"solar.py")
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
for key,first,last in [
    ("mars",(-6,54,1.65),(16,62,1.52)),
    ("moon",(-88,16,1.55),(-52,12,1.09)),
]:
    folder=out/key
    scene=json.loads((folder/"scene.json").read_text())
    solar=mod.Solar(folder,(1920,1080))
    dest=out/(key+"-pass.mp4")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","24","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-threads","3","-pix_fmt","yuv420p","-movflags","+faststart",str(dest.with_suffix(".tmp.mp4"))]
    try:
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
            for i in range(72):
                t=i/71
                lon, lat, clearance = [a+(b-a)*t for a,b in zip(first,last)]
                cam=Camera(lon=lon,lat=lat,clearance=clearance*scene["radiusM"],fov=63,mode="orbit")
                p.stdin.write(solar.frame(cam).tobytes())
            p.stdin.close()
            if p.wait(): raise SystemExit(f"encode failed: {key}")
        dest.with_suffix(".tmp.mp4").replace(dest)
    finally:
        solar.close()
