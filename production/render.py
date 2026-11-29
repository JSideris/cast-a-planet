"""Reproduce catalog images with checked-in native solar renderer.
Run from repository root: PYTHONPATH=. build/descent-env/bin/python build/cast-catalog/render.py
"""
import json, shutil, zipfile
from pathlib import Path
from PIL import Image
from playback.inspector.core import Camera
from playback.inspector.solar import Solar, archive_for

out = Path("build/cast-catalog")
params = {
    "earth": (-14, 20, "day"), "mars": (-8, 49, "day"),
    "moon": (-94, 18, "day"), "mercury": (-73, 16, "day"),
    "jupiter": (-65, 14, "day"), "neptune": (16, -13, "day"),
}
for key,(lon,lat,light) in params.items():
    with zipfile.ZipFile(archive_for(key)) as z:
        for name in z.namelist():
            if name.startswith(key+"/"):
                z.extract(name, out)
    folder=out/key
    sc=json.loads((folder/"scene.json").read_text())
    camera = Camera(lon=lon,lat=lat,clearance=1.10*sc["radiusM"],fov=63,mode="orbit",light=light)
    obj=Solar(folder,(1536,864))
    try:
        obj.frame(camera).save(out/(key+".jpg"), quality=93,subsampling=0,optimize=True)
    finally:
        obj.close()
sources={
    "neris.jpg":"build/production-audit-b214d12/ring-orbit.png",
    "film-giant.jpg":"build/ardea-orbit.jpg",
    "neris-surface.jpg":"build/pristine-reference-baseline/neris-3840.png",
    "neris-sunset.jpg":"build/neris-release/Neris-Film/examples/inlet-sunset.png",
    "ardea-storm.jpg":"build/giants/limb-dusk/volume.png",
    "moon-terrain.jpg":"build/moon-outbox/far.jpg",
}
for name,source in sources.items():
    with Image.open(source) as im:
        im=im.convert("RGB")
        im.thumbnail((1600,900),Image.Resampling.LANCZOS)
        im.save(out/name, quality=91,subsampling=0,optimize=True)
(out/"provenance.json").write_text(json.dumps({"solar_camera_lon_lat_light":params,"other_engine_source":sources},indent=2)+"\n")
for p in out.glob("*.jpg"):
    shutil.copyfile(p,Path("../cast-a-planet/public/media")/p.name)
