"""
Bottom LID for the printed version 2 mold (mold-v2-left/right.stl, v2.1): the next cast without the bridge post
and without the open bottom.

Why
  * The first cast was poured into the whole open bottom, so its outline showed on the belly. With this lid the
    bottom is formed by the mold, and the only mark left is one round pour spot in the middle of the belly.
  * No bridge and no post: the body has no 10 mm hole, so it is airtight by itself. The core is held by its
    handle at the face (it can shift about 2 mm at most). Fill the core's old post socket with clay or tape first.

What it is
  * A 4 mm plate over the mold's bottom face. Two pins drop into the holes the bridge used (+-40.4 mm, y = 14).
  * A thin raised patch fills the old open area up to the body's real surface, so the belly comes out smooth.
  * A 16 mm pour hole in the middle of the belly (put your funnel on it).
  * Four 2.4 mm air vents over the four feet. The feet are the highest points while you pour (the mold is upside
    down), so air would stay there. Their tips reach the mold's bottom face, so the vents open straight into them.
  * python make_mold_lid.py  ->  mold-v2-hollow/mold-lid.stl  (print outside down, pins up; PLA, no supports)

Use: mold upside down, lid on top, tape it down. Pour through a funnel into the hole until silicone
shows in all four vents.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1
from make_hollow_mold import mm

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mold-v2-hollow")
T = 4.0                                     # plate thickness
SPRUE_R = 8.0
VENT_R = 1.2
PIN_X, PIN_Y, PIN_R, PIN_H = 40.4, 14.0, 2.0, 4.0
FEET = [(26.0, -38.1), (-26.0, -38.1), (27.0, 42.9), (-27.0, 42.9)]   # the feet's lowest points (from the body)

if __name__ == "__main__":
    bt = trimesh.load(mm.BODY_STL)
    body = mm.to_manifold(bt)
    (bx0, by0, _), (bx1, by1, _) = bt.bounds
    X0, X1, YF, YB = bx0 - 6.0, bx1 + 6.0, -73.0, by1 + 4.5 + 11.0       # the v2.1 mold's bottom face

    plate = v1.box(X0, X1, YF, YB, -T, 0.0)
    # the old open area (the body's outline at z = 0.4, as the mold was cut) filled up to the body's surface
    patch = Manifold.extrude(body.slice(0.4), 0.45).translate([0, 0, 0.0]) - body
    lid = plate + patch
    for sx in (-1, 1):
        lid += Manifold.cylinder(PIN_H + T, PIN_R, PIN_R, 32).translate([sx * PIN_X, PIN_Y, -T])
    # pour hole (use your own funnel on it) and vents over the feet. The outside stays flat, so the lid prints
    # outside-down with the pins up, no supports.
    lid -= Manifold.cylinder(T + 2.0, SPRUE_R, SPRUE_R, 64).translate([0, 0, -T - 1.0])
    for fx, fy in FEET:
        lid -= Manifold.cylinder(T + 2.0, VENT_R, VENT_R, 24).translate([fx, fy, -T - 1.0])

    # checks
    print("lid one piece:", len(lid.decompose()) == 1)
    print(f"patch over the old opening: {patch.volume():.0f} mm3 (thin, fills up to the body surface)")
    print(f"pour hole {2 * SPRUE_R:.0f} mm at the belly centre; feet vents {2 * VENT_R:.1f} mm")
    print(f"lid vs body (must not cut into Ppomo): {(lid ^ body).volume():.2f} mm3")

    # print orientation: the outside (z = -T) on the bed, pins and patch up
    t = mm.to_trimesh(lid)
    t.apply_translation(-t.bounds[0])
    t = v1.save_clean(t, os.path.join(OUT, "mold-lid.stl"))
    print(f"mold-lid.stl: watertight {t.is_watertight}, {np.round(t.extents, 1)} mm, {t.volume / 1000:.1f} cm3 "
          f"(~{t.volume / 1000 * 1.24:.0f} g solid)")
    mm.to_trimesh(lid).export(os.path.join(OUT, "_lid-body-frame.stl"))
