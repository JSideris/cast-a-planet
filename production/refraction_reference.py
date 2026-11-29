"""Offline azimuth-symmetric bent-ray reference. Not wired into the on-screen renderer.

An outward ray obeys b=n(r)r sin(zenith). For a monotonic n*r, integrate the
angle swept by that ray to top of atmosphere and continue straight to space.
Use r=r0+u^2 so a tangent ray has a finite integrand at the origin.
This intentionally excludes inversions, aerosols, terrain, stellar disk
occultation and anything depending on wavelength or atmospheric composition.
"""
import json
import math
from pathlib import Path
import numpy as np

def true_elevation_deg(apparent_deg, altitude_m, *, radius_m=6371000.,
                       surface_refractivity=2.77e-4, scale_height_m=8150.,
                       top_m=160000., samples=16384):
    if not 0 <= apparent_deg <= 90 or not 0 <= altitude_m < top_m:
        raise ValueError("reference supports outward rays under the atmosphere boundary")
    if radius_m <= 0 or scale_height_m <= 0 or surface_refractivity < 0 or samples < 16:
        raise ValueError("invalid atmosphere parameters")
    r0 = radius_m + altitude_m
    refr = surface_refractivity * math.exp(-altitude_m / scale_height_m)
    nr0 = r0 * (1. + refr)
    if 1 + refr * (1 - r0 / scale_height_m) <= 0:
        raise ValueError("profile could trap rays: outside this reference")
    zen = math.radians(90. - apparent_deg)
    b = nr0 * math.sin(zen)
    umax = math.sqrt(top_m - altitude_m)
    u = (np.arange(samples,dtype=float) + .5) * (umax / samples)
    z = u ** 2
    r = r0 + z
    delta_nr = z + refr * (r0 * np.expm1(-z / scale_height_m) + z * np.exp(-z / scale_height_m))
    # Stable at exact apparent horizon (nr-b starts at 0).
    radicand = (nr0 - b + delta_nr) * (nr0 + b + delta_nr)
    sweep = np.sum((2. * u * b) / (r * np.sqrt(radicand))) * (umax / samples)
    outgoing = math.asin(b / (radius_m + top_m))
    return 90. - math.degrees(sweep + outgoing)

if __name__ == "__main__":
    angles = (0., .27, 1., 5., 15., 45., 90.)
    table = []
    for alt in (0., 10000.):
        for angle in angles:
            vac = true_elevation_deg(angle,alt,surface_refractivity=0)
            tr = true_elevation_deg(angle,alt)
            coarse = true_elevation_deg(angle,alt,samples=4096)
            assert abs(vac-angle) < 1e-5
            assert abs(coarse-tr) < 1e-5
            assert angle-tr >= -1e-5
            table.append({"height_m":alt, "apparent_deg":angle,"true_deg":tr,
                          "bend_deg":angle-tr})
    assert .45 < table[0]["bend_deg"] < .7
    assert table[0]["bend_deg"] > table[len(angles)]["bend_deg"]
    output = Path(__file__).with_name("refraction-reference.json")
    output.write_text(json.dumps(table,indent=2)+"\n")
    print(f"horizon bend: {table[0]['bend_deg']:.4f} degrees at sea level, {table[len(angles)]['bend_deg']:.4f} degrees at 10 km")
