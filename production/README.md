# Internal production references

Keep this directory out of public hosting. The committed software baseline
for the first reel and catalog is Gear3 Planet Engine 46790a4be779a18a43a2ffe2d23f0de060700208.
The archived settings record the first cut; later engine/world changes can
replace individual clips without rewriting the page.

To repeat the current cut, restore the pinned engine checkout, baked releases,
and the local EGL/FFmpeg environment used to render them. From the engine root:

```sh
mkdir -p build/cast-catalog build/cast-reel build/cast-stellar
cp ../cast-a-planet/production/{render.py,render_orbits.py} build/cast-catalog/
cp ../cast-a-planet/production/{make-reel.sh,render-shots.py,source-sha256.txt} build/cast-reel/
cp ../cast-a-planet/production/stellar/{render.py,catalog-metadata.json} build/cast-stellar/
PYTHONPATH=. build/descent-env/bin/python build/cast-catalog/render.py
PYTHONPATH=. build/descent-env/bin/python build/cast-catalog/render_orbits.py
PYTHONPATH=. LP_NUM_THREADS=4 build/descent-env/bin/python build/cast-reel/render-shots.py quiet-hole jupiter
bash build/cast-reel/make-reel.sh
```

See `recipe.md` for cut points, `source-sha256.txt` for immutable source
identity, and `optics-followup.md` for fidelity gates that do not block a
preview. For the black hole and stellar catalog assets, see `stellar/`.
Exact bytes may depend on graphics driver and codec versions. Inspect night
sides, shadow roll-off, any overlaid labels, hard cuts, the wrap between last
and first frame, and mobile hero framing before swapping the output.
