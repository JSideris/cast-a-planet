"""Small visual-QC sheet and measured loop continuity for a decoded studio pass."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

media=Path(sys.argv[1])
out=media.parent
w,h,frames=480,270,528
p=subprocess.run(["ffmpeg","-nostdin","-threads","4","-v","error","-i",str(media),
                  "-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","rgb24","-"],
                 capture_output=True,check=True)
raw=np.frombuffer(p.stdout,np.uint8)
assert raw.size == w*h*3*frames
rgb=raw.reshape(frames,h,w,3)
assert (rgb.max(axis=(1,2,3))>65).all(), "unexpected blank/near blank frame"
positions=[18,78,168,252,324,390,456,510]
sheet=Image.new("RGB",(3*w,3*(h+24)),"#101116"); d=ImageDraw.Draw(sheet)
for k,i in enumerate(positions):
    x,y=k%3*w,k//3*(h+24)
    sheet.paste(Image.fromarray(rgb[i]),(x,y))
    d.text((x+10,y+h+4),f"Frame {i+1} · {i/24:.2f} s",fill="white")
sheet.save(out/(media.stem+"-decoded-review.jpg"),quality=91)
def diff(a,b):
    return float(np.mean(np.abs(a.astype("i2")-b)))
seam=diff(rgb[-1],rgb[0])
neighbors=[diff(rgb[i],rgb[i+1]) for i in [0,1,2,524,525,526]]
assert seam < max(neighbors)*1.5, "loop seam exceeds neighboring motion"
q={"meanAbsRGBDifferenceAtLoop8Bit":seam,"nearbyMeanAbsRGBDifferences":neighbors,
   "allFramesDecoded":int(frames)}
(out/(media.stem+"-visual-qc.json")).write_text(json.dumps(q,indent=2)+"\n")
print(media.name,q)
