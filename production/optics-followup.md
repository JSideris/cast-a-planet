# Atmosphere and eclipse pass (internal)

The first public-facing preview shows native Neris cloud and sunset footage, not
a wavelength-dependent refraction effect. A glowing halo is not proof of
refraction. The current solar analogue fragment shader adds limb color only on
surface hits. Do not use it to claim an atmosphere seen beyond the horizon.

1. Add a participating atmosphere outside the solid limb. Use per-body density,
   composition and scale heights, not an arbitrary colored outline. Integrate
   Rayleigh and aerosol extinction/scattering and respect the solid body’s
   shadow. Verify a clearly visible sunlit limb in orbit, a dark nightside,
   and agreement between orbit, flight, ground and sunset. Vacuum should
   reproduce the unmodified view. Use fixed exposure and no broad ambient lift.
2. Add curved rays using radial refractivity for the low-angle solar disk and
   limb; apply transmittance along the curved trajectories. Keep the reference
   and the production approximation separate. Reproduce the sea-level and
   10 km results with the reference alongside a no-refraction control, then
   test a physically different world without copying the Earth constants.
3. Baily’s beads are light through lunar terrain valleys around the occulting
   limb, not an atmospheric effect. Use a finite star disk, resolved lunar
   silhouette and actual relative angular motion; reproduce the appearance
   before/after totality, with smooth-limb control (no beads). Don’t add a lens
   flare or pasted starbursts and call it simulated.
4. Jupiter’s current preview is a vortex flyby. For a storm flash insert a
   validated in-cloud source with depth-dependent opacity; establish an
   otherwise identical no-flash control, hold exposure, and avoid white
   full-screen flashes. Confirm the flash remains distinguishable in the web
   encode, and under reduced motion only play on user request.

References: [Bruneton’s atmospheric scattering implementation](https://ebruneton.github.io/precomputed_atmospheric_scattering/index.html);
[NOAA solar calculator glossary](https://gml.noaa.gov/grad/solcalc/glossary.html);
[NASA on Baily’s beads](https://science.nasa.gov/solar-system/skywatching/eclipses/solar-eclipses/2024-solar-eclipse/total-solar-eclipse-2024-the-moons-moment-in-the-sun/).

The included offline refraction reference uses 550 nm illustrative dry Earth
refractivity (n−1 = 2.77e−4) with an exponential scale height of 8.15 km.
It passes the vacuum and sampling controls and gives horizon deflection of
0.6142 degrees at sea level and 0.1676 degrees at 10 km. These are model
outputs, not measurements or a full heterogeneous atmosphere solution.
