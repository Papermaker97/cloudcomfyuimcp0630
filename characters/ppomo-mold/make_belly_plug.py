"""
Ppomo belly plug: closes the 10 mm hole the bridge post left in the belly (first cast).

The hole goes straight through the silicone floor (about 9 mm thick, from the model) into the torso pocket.
  * SHAFT 10.6 mm: 0.3 mm bigger than the hole all round, so the silicone hugs it and seals (like the face plug).
    9.5 mm long, a little longer than the floor, so the barb always gets through.
  * BARB inside: pointed nose to push through, then a 13.6 mm shoulder that catches the inside of the floor.
  * FLANGE outside: 16 mm, 1 mm thin, so Ppomo still sits flat.
Squeezing pushes it out with well under 1 N (the hole is small), so the barb is plenty.

  python make_belly_plug.py  ->  belly-plug/belly-plug.stl
Print flange down, nose up. PLA or PETG, 0.2 mm, no supports, 100% infill (it is tiny).
Push in nose first; a drop of soapy water helps it slide, wipe it off after.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "belly-plug")
HOLE_R = 5.0                    # the bridge post's radius
SEAL = 0.3
FLANGE_R, FLANGE_T = 8.0, 1.0
SHAFT_L = 9.5
BARB_R, BARB_UP, NOSE_R, NOSE_L = 6.8, 1.8, 2.5, 3.0

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    r = HOLE_R + SEAL
    z1 = FLANGE_T + SHAFT_L
    # profile (radius, height), revolved round the z axis
    prof = [(0, 0), (FLANGE_R - 0.4, 0), (FLANGE_R, 0.4), (FLANGE_R, FLANGE_T), (r, FLANGE_T),
            (r, z1), (BARB_R, z1 + BARB_UP), (NOSE_R, z1 + BARB_UP + NOSE_L), (0, z1 + BARB_UP + NOSE_L)]
    plug = Manifold.revolve(CrossSection([prof]), 96)
    t = v1.save_clean(v1.to_trimesh(plug), os.path.join(OUT, "belly-plug.stl"))
    print(f"shaft {2 * r:.1f} mm (hole {2 * HOLE_R:.0f}), {SHAFT_L} mm long; barb {2 * BARB_R:.1f} mm; flange {2 * FLANGE_R:.0f} x {FLANGE_T} mm")
    print(f"overhang under the barb: {np.degrees(np.arctan((BARB_R - r) / BARB_UP)):.0f} deg from vertical (printable below 45)")
    print(f"belly-plug.stl: watertight {t.is_watertight}, {np.round(t.extents, 1)} mm, {t.volume / 1000:.2f} cm3")
