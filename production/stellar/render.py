import hashlib
import json
from pathlib import Path
import sys

from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from playback.stars.edition import Scene
from tools.stars.promos import camera, grade

OUT=Path(__file__).parent
SRC=ROOT/'build/stellar/release-02/film'
SHOTS=[
    ("star","giant","giant",.36,1600,900),
    ("black-hole","quiet-hole","quiet-hole",.78,1920,1080),
    ("star-protostar","embedded","embedded",.30,1600,900),
    ("star-active","euv","active-g",.60,1600,900),
    ("black-hole-accreting","massive-hole","massive-hole",.48,1600,900),
]

for output,shot,bundle,phase,w,h in SHOTS:
    scene=Scene(SRC/bundle,w,h)
    try:
        cam=camera(shot,phase,scene)
        if shot=='giant':
            cam['field_m']=scene.state['radiusM']*4.0
            cam['offset']=(0.,0.)
        elif shot=='quiet-hole':
            cam['field_m']=scene.state['gravitationalRadiusM']*35.5
            cam['exposure']=2.25
            cam['offset']=(-.45,.35)
        elif shot=='embedded':
            cam['offset']=(.0,.0)
        elif shot=='euv':
            cam['field_m']=scene.state['radiusM']*4.45
            cam['offset']=(.0,.0)
        elif shot=='massive-hole':
            cam['field_m']=scene.state['gravitationalRadiusM']*69
            cam['offset']=(-.3,.0)
        im=grade(scene.frame(**cam),w,h,shot!='quiet-hole')
        native=OUT/f'{output}-native.png'
        if shot=='quiet-hole':
            im.save(native,compress_level=2)
            im=im.resize((1600,900),Image.Resampling.LANCZOS)
        jpg=OUT/f'{output}.jpg'
        im.save(jpg,quality=90,subsampling=0,optimize=True)
        cfg=ROOT/'worlds/stars'/f'{bundle}.json'
        baked=SRC/bundle/'scene.json'
        row=dict(output=jpg.name, source=str(baked.relative_to(ROOT)), sourceSHA256=hashlib.sha256(baked.read_bytes()).hexdigest(), authoredSettings=str(cfg.relative_to(ROOT)), renderer='playback.stars.edition.Scene', nativePixels=[w,h], downloadPixels=list(im.size), displayBloom=shot!='quiet-hole', camera=cam)
        (OUT/f'{output}.json').write_text(json.dumps(row,indent=2)+'\n')
        print(output,jpg.stat().st_size,flush=True)
    finally:scene.close()
