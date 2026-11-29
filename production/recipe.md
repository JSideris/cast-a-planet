# Cast A Planet background reel

22-second silent 1920 × 1080, 24 fps H.264 web loop. All imagery is rendered by Gear3 Planet Engine; this edit adds no simulation features, branding or labels to the footage. Sources can have smaller native dimensions and be resampled to 1080p. These are rendered scenes and analogues, not observational footage.

| Time (s) | Shot | Source path and interval |
| ---: | --- | --- |
| 0.00–1.50 | Ringed gas giant Ardea, orbital approach resumes at scroll/loop break | `build/giants/final-flight/flight.mp4`, 1.5–3.0 |
| 1.50–5.00 | Neris descends into the cloud deck | `build/neris-release/proof/sunset.mp4`, 17.5–21.0 |
| 5.00–9.00 | Neris coastal sunset, low-angle glare over water | same source, 35.0–39.0 |
| 9.00–12.00 | Moon analogue, dark volcanic mare, ejected ray contrast and impact layering | `build/cast-catalog/moon-pass.mp4`, 0.0–3.0 |
| 12.00–15.00 | Mars analogue, high northern view of the polar cap | `build/cast-catalog/mars-pass.mp4`, 0.0–3.0 |
| 15.00–17.50 | Banded giant, swept orbital view of a resolved vortex | `build/cast-reel/jupiter.mp4`, 0.0–2.5 |
| 17.50–20.50 | Disk-free isolated black hole, approaching its lensed capture shadow | `build/cast-reel/quiet-hole.mp4`, 0.0–3.0 |
| 20.50–22.00 | Beginning of the same Ardea approach | `build/giants/final-flight/flight.mp4`, 0.0–1.5 |

The cut back to Ardea is intentional; resetting the loop advances one frame at the split point of a single moving source. The two Neris shots are not continuous in camera time. The black hole offsets, exposure and approach are camera parameters of the renderer. No lightning is claimed; the gas-giant shot shows the vortex, with orbital camera motion and frozen world time. The Moon fly-by is orbital, not ground-level. Any stronger claims about cloud/resolution fidelity are separate from this visual sample.

From repo root, with the existing engine EGL environment and extracted film/preview source files:

```sh
PYTHONPATH=. LP_NUM_THREADS=4 build/descent-env/bin/python build/cast-reel/render-shots.py quiet-hole jupiter
# Moon/Mars: use the cast catalog's bundled render.py and render_orbits.py.
build/cast-reel/make-reel.sh
```

The assembly script normalizes to 24 fps and 1080p Lanczos scaling, encodes the shots using the same x264 settings, stream-copies concatenation and verifies full decoding. It extracts a JPG from the first reel frame for the matching poster. `source-sha256.txt` identifies all input clips; `verified-ffprobe.json` records the output.
