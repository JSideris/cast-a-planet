# Cast A Planet 4K reel, studio pass

Source baseline: Gear3 Planet Engine commit 46790a4be779a18a43a2ffe2d23f0de060700208.
All eight segments come from native scene rendering, not the first MP4.
The 22-second 24 fps edit uses the same shot list and exact frame counts:
36 + 84 + 96 + 72 + 72 + 60 + 72 + 36. The split Ardea shot advances by
one frame across the loop wrap. Camera paths and durations are in
`render_studio.py`; the original edit is in `recipe.md`.

## Rebuild

From the engine root with the source bakes in place, EGL support and
FFmpeg:

```sh
PYTHONPATH=. build/descent-env/bin/python ../cast-a-planet/production/render_studio.py --proof
PYTHONPATH=. build/descent-env/bin/python ../cast-a-planet/production/render_studio.py
bash ../cast-a-planet/production/assemble_studio.sh
```

Work files and technical QC appear in `build/cast-studio/`. Each shot
has a sidecar with renderer and sample dimensions. Completed shots are
kept on restart; move them to a separate directory before deliberately
changing art direction, input bakes, shaders or settings. The resolver
averages four samples per output pixel in linear light (inverse output
transfer for display-referred shaders, true radiance for the lens).
Sampling resolution is 7680 × 4320 with native detail, then resolved to
3840 × 2160. The master retains 4:4:4 chroma; the smaller H.264 web version
uses standard 4:2:0.

Neris uses the current native terrain/cloud renderer and all available
terrain charts. The shot-local wave treatment (`ocean-studio.glsl`) broadens
the directional mix (28 components instead of one train per band) to
reduce repeated parallel ripples; darker landscape fill helps preserve
the sunset contrast. Existing project shaders are unchanged. There is
still a simplified water model and a baked terrain texture/detail limit.
Set `G3_STUDIO_ORIGINAL_WATER=1` for a matched control, and remove the file
names for the controlled clips before running again.

This is an SDR master at 4K with spatial anti-aliasing, not a claim of
studio delivery approval, HDR color management, film-grade reflectometry,
or a new physically refractive atmosphere. No lightning or eclipse is
represented. Further gains require better native source assets and models,
especially in shoreline/reflections and lunar surface detail.
