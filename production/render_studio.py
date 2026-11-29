"""Native high resolution Cast A Planet plate renders; invoke from engine root."""
import argparse
import importlib.util
import json
import os
import re
import tempfile
from pathlib import Path
import subprocess
import sys
import time

from PIL import Image
import moderngl
import numpy as np

from playback.inspector.core import Session
from playback.ocean.player import Player as Ocean
from playback.stars.edition import Scene
from tools.stars.promos import camera as star_camera

OUT = Path("build/cast-studio")
FPS = 24
FRAMES = dict(ardea_end=36, clouds=84, sunset=96, moon=72, mars=72, jupiter=60, hole=72, ardea_start=36)
VERTEX = """#version 330
void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(2.*p-1.,0,1); }
"""
FRAGMENT = """#version 330
uniform sampler2D shot;
uniform int sampleScale;
uniform float gammaIn;
uniform float exposure;
uniform bool tonemap;
uniform int outputHeight;
out uvec4 color;
void main(){
    ivec2 p=ivec2(int(gl_FragCoord.x),outputHeight-1-int(gl_FragCoord.y))*sampleScale;
    vec3 v=vec3(0.);
    for(int y=0;y<sampleScale;y++) for(int x=0;x<sampleScale;x++){
        vec3 sampleRGB=max(texelFetch(shot,p+ivec2(x,y),0).rgb,vec3(0.));
        v += pow(sampleRGB,vec3(gammaIn));
    }
    v/=float(sampleScale*sampleScale);
    if(tonemap) v=1.-exp(-exposure*v);
    color=uvec4(round(pow(clamp(v,0.,1.),vec3(1./2.2))*65535.),65535u);
}
"""

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class FrameReady(Exception):
    """Intercept only the player's CPU readback, after its native GPU draw."""

class Target:
    def __init__(self, framebuffer):
        self.framebuffer = framebuffer

    def use(self):
        self.framebuffer.use()

    def read(self, *args, **kwargs):
        raise FrameReady

    def release(self):
        self.framebuffer.release()

class Resolve:
    def __init__(self, player, attribute, dimensions, ssaa):
        self.ctx = ctx = player.ctx
        ctx.__enter__()
        self.size = dimensions
        self.sample = ctx.texture(tuple(n*ssaa for n in dimensions), 4, dtype="f2")
        old = getattr(player, attribute)
        old.release()
        self.native = Target(ctx.framebuffer(color_attachments=[self.sample]))
        setattr(player, attribute, self.native)
        self.result = ctx.texture(dimensions, 4, dtype="u2")
        self.output = ctx.framebuffer(color_attachments=[self.result])
        self.program = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        self.vao = ctx.vertex_array(self.program, [])
        self.program["sampleScale"] = ssaa
        self.program["shot"] = 21
        self.program["outputHeight"] = dimensions[1]

    def frame(self, draw, *, gamma=2.2, exposure=1., tonemap=False):
        self.ctx.__enter__()
        self.native.use()
        try:
            draw()
        except FrameReady:
            pass
        else:
            raise RuntimeError("Native draw did not reach the expected framebuffer readback")
        self.program["gammaIn"] = gamma
        self.program["exposure"] = exposure
        self.program["tonemap"] = tonemap
        self.sample.use(21)
        self.output.use()
        self.vao.render(vertices=3)
        w,h = self.size
        pixels = np.frombuffer(self.output.read(components=3,dtype="u2",alignment=1), "<u2")
        return pixels.reshape(h,w,3)

    def close(self):
        for target in (self.vao,self.program,self.output,self.result,self.sample):
            target.release()

def setup(shot, size, scale):
    hi=tuple(n*scale for n in size)
    n=FRAMES[shot]
    if shot.startswith("ardea"):
        folder=Path("build/giants/ring-depth/film")
        giant=module("cast_ardea",folder/"flight.py")
        p=giant.Flight(folder,*hi)
        r=Resolve(p,"fbo",size,scale)
        def render(i):
            offset=36 if shot.endswith("end") else 0
            cam=giant.route(p.w,(i+offset)/24*30/359)
            return r.frame(lambda:p.draw(**cam))
        close=p.close
    elif shot in ("clouds","sunset"):
        from playback.ocean import player as ocean_player
        sys.modules["player"]=ocean_player
        from playback.ocean import flight
        folder=Path(os.environ.get("G3_STUDIO_OCEAN","build/neris-release/Neris-Film/ocean"))
        if os.environ.get("G3_STUDIO_ORIGINAL_WATER"):
            p=Ocean(folder,hi)
        else:
            shader=Path(__file__).with_name("ocean-studio.glsl").read_text().rstrip()
            original=ocean_player.HERE
            with tempfile.TemporaryDirectory(prefix="g3-studio-shader-") as staged:
                staged=Path(staged)
                for file in [*original.glob("*.glsl"),original/"terrain_bounds.py",
                             *(original.parent/key for key in ("ring.glsl","ring_field.py","optical_field.py","optical.glsl","optical_scene.glsl"))]:
                    if not (staged/file.name).exists():
                        (staged/file.name).symlink_to(file.resolve())
                source=(original/"surface.frag").read_text()
                source,count=re.subn(r"    for\(int i=0;i<7;i\+\+\)\{.*?\n    }(?=\n    vec3 n=normalize\(radial)",lambda _:shader,source,count=1,flags=re.S)
                if count!=1:
                    raise RuntimeError("Water shader interface changed")
                source=source.replace("vec3(.31,.38,.45)+beam","vec3(.19,.24,.32)+beam")
                (staged/"surface.frag").write_text(source)
                ocean_player.HERE=staged
                try:
                    p=Ocean(folder,hi)
                finally:
                    ocean_player.HERE=original
        r=Resolve(p,"fbo",size,scale)
        # The source edit used seconds on a 48s proof of the 72s route.
        def render(i):
            t=(17.5 if shot=="clouds" else 35.)*1.5+i*1.5/24
            eye,target,_=flight.pose(p,t)
            fov=54 if t<35 else 54+9*min(1.,(t-35)/18)
            return r.frame(lambda:p.frame(eye,target,fov=fov,sun=flight.SUN["sunset"],time=t,terrain_levels=5),
                           gamma=2.2)
        close=p.ctx.release
    elif shot=="hole":
        p=Scene(Path("build/stellar/release-02/film/quiet-hole"),*hi)
        r=Resolve(p.player,"frame",size,scale)
        def render(i):
            opts=star_camera("quiet-hole",.13+.78*i/(n-1),p)
            opts.update(exposure=2.4,offset=(-2.8,.6))
            return r.frame(lambda:p.frame(**opts),gamma=1.,exposure=2.4,tonemap=True)
        close=p.close
    else:
        s=Session(shot,hi)
        p=s.player
        if p.giant is None:
            # Reuse the exact reduced fill of the preview for the two rocky bodies.
            from playback.inspector import solar
            text=Path(solar.__file__).with_name("solar.frag").read_text()
            assert ".018+.982*lit" in text
            from playback.giants.player import VERTEX as GIANT_VERT
            p.program.release()
            p.vao.release()
            p.program=p.ctx.program(vertex_shader=GIANT_VERT,fragment_shader=text.replace(".018+.982*lit",".002+.998*lit"))
            p.vao=p.ctx.vertex_array(p.program,[])
            p.program["albedo"]=0
            p.program["terrain"]=1
        r=Resolve(p.giant or p,"frame" if p.giant else "fbo",size,scale)
        start,end={
            "mars":((-6,54,1.65,63),(16,62,1.52,63)),
            "moon":((-88,16,1.55,63),(-52,12,1.09,63)),
            "jupiter":((-37,-11,2.72,35),(-16,-7,2.40,35)),
        }[shot]
        def render(i):
            t=i/(71 if shot=="jupiter" else n-1)
            s.c.lon,s.c.lat,q,s.c.fov=[a+(b-a)*t for a,b in zip(start,end)]
            s.c.clearance=s.radius*q
            s.c.seconds=0.
            return r.frame(s.frame)
        close=s.close
    print(f"{shot}: {r.ctx.info['GL_RENDERER']}, native {hi[0]}x{hi[1]} to {size[0]}x{size[1]}",flush=True)
    return render, r, close

def picture(data):
    return Image.fromarray(np.right_shift(data,8).astype("u1"), "RGB")

def run(args):
    size=(args.width,args.width*9//16)
    OUT.mkdir(parents=True,exist_ok=True)
    for shot in args.shot or FRAMES:
        final=OUT/f"{shot}.mov"
        if not args.proof and final.exists():
            with (OUT/f"{shot}.json").open() as f: old=json.load(f)
            if old["width"]==size[0] and old["samples"]==args.samples:
                continue
            raise RuntimeError(f"{final} has different render settings")
        render,resolver,close=setup(shot,size,args.samples)
        start=time.monotonic()
        try:
            if args.proof:
                data=render(FRAMES[shot]//2)
                tag="-optical" if os.environ.get("G3_STUDIO_OCEAN") else ("-original" if os.environ.get("G3_STUDIO_ORIGINAL_WATER") else "")
                picture(data).save(OUT/f"{shot}-proof-{args.width}-{args.samples}{tag}.png")
            else:
                part=final.with_suffix(".tmp.mov")
                opts=["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y","-filter_threads","2",
                      "-f","rawvideo","-pix_fmt","rgb48le","-s",f"{size[0]}x{size[1]}","-r",str(FPS),"-i","-",
                      "-sws_flags","+accurate_rnd+full_chroma_int","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv444p10le",
                      "-c:v","prores_ks","-profile:v","4444","-vendor","apl0","-threads","5","-an",
                      "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",str(part)]
                with subprocess.Popen(opts,stdin=subprocess.PIPE) as enc:
                    try:
                        for i in range(FRAMES[shot]):
                            data=render(i)
                            if i==FRAMES[shot]//2: picture(data).save(OUT/f"{shot}-mid.jpg",quality=95)
                            enc.stdin.write(data.tobytes())
                            if i%12==0: print(f"{shot}: {i+1}/{FRAMES[shot]} frames, {time.monotonic()-start:.1f}s",flush=True)
                        enc.stdin.close()
                        if enc.wait(): raise RuntimeError("ProRes encode failed")
                    except BaseException:
                        enc.terminate()
                        raise
                meta=dict(width=size[0],height=size[1],samples=args.samples,frames=FRAMES[shot],
                          renderer=resolver.ctx.info["GL_RENDERER"],elapsed=time.monotonic()-start)
                (OUT/f"{shot}.json").write_text(json.dumps(meta,indent=2)+"\n")
                part.replace(final)
        finally:
            resolver.close()
            close()
        print(f"{shot}: completed in {time.monotonic()-start:.1f}s",flush=True)

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--width",type=int,choices=[1920,3840],default=3840)
    a.add_argument("--samples",type=int,choices=[1,2],default=2)
    a.add_argument("--shot",choices=FRAMES,action="append")
    a.add_argument("--proof",action="store_true")
    run(a.parse_args())
