"""
Ppomo face module LOCK RING: stops the v5 module from creeping out of the face when Ppomo is squeezed.

Why it creeps: squeezing raises the air pressure inside the body, and that pressure pushes on the back of
the module (about 41 x 23 mm, ~880 mm2): ~3.5 N at 40 hPa, up to ~9 N on a hard squeeze. Only friction holds it.

The fix: a thin ring glued around the shell just behind the silicone lip of the face opening.
  * The opening in the silicone is narrow at the face (about 40 x 22 mm, the lip) and wider behind it
    (the cast has an undercut pocket, about 42.4 x 24 mm, from ~6 mm behind the face).
  * The ring sits in that wider pocket. Its FRONT face is steep (60 deg): the air pressure pushes the ring
    against the back of the lip and it stays put. Its BACK face is a long gentle ramp: going in back first,
    the lip stretches over it and clicks behind it.
  * Pulling the face plate out by hand (much more than 9 N) stretches the lip over the ring again.
The ring's inside matches the shell's taper, so slid on from the back it stops by itself at the right place
(y = -47.5, 6.5 mm behind the face). Glue it there with gel super glue.

  python make_face_lock_ring.py -> face-module-v6/lock-ring-0.9.stl (softer), lock-ring-1.2.stl (stronger)
Print: as exported (the thin back edge on the bed), PETG or PLA, 0.12-0.16 mm layers, no supports.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1
import make_face_module_v5 as m5
import make_hollow_mold as hm
from make_hollow_mold import mm, sk, prism_y, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v6")
Z = sk.WIN_Z
Y0 = -47.5                         # front edge of the ring (body frame); the face is at y = -54
L = 3.0                            # length along y
O0 = m5.offset(Y0)                 # the shell is WIN + O0 here
IN_A, IN_B = sk.WIN_A + O0, sk.WIN_B + O0
BASE_F, BASE_B = 0.2, 0.8          # ring thickness at its front edge and at its back edge


def profile(c):
    """ring thickness r(y) for a crest of c mm: steep front (60 deg), flat 0.6 mm, long ramp down to the back."""
    y1 = Y0 + (c - BASE_F) * np.tan(np.radians(30))
    y2 = y1 + 0.6
    return lambda y: np.interp(y, [Y0, y1, y2, Y0 + L], [BASE_F, c, c, BASE_B])


def ring(c, step=0.05):
    r = profile(c)
    n = int(round(L / step))
    cs = CrossSection([superellipse(1.0, 1.0, sk.WIN_E, 192).tolist()])
    m = Manifold.extrude(cs, L, n - 1).rotate([-90, 0, 0]).mirror([0, 0, 1]).translate([0, Y0, Z])

    def warp(v):
        v = np.array(v, dtype=np.float64)
        t = r(v[:, 1])
        v[:, 0] *= IN_A + t
        v[:, 2] = Z + (v[:, 2] - Z) * (IN_B + t)
        return v

    return m.warp_batch(warp) - prism_y(IN_A, IN_B, Y0 - 1, Y0 + L + 1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    shell = mm.to_manifold(trimesh.load(os.path.join(HERE, "face-module-v5", "_shell-body-frame.stl")))
    plate = mm.to_manifold(trimesh.load(os.path.join(HERE, "face-module-v5", "_plate-v5.1-body-frame.stl")))
    msk = hm.masks()
    sp, lo, h = msk["space"], msk["lo"], hm.h
    k = int(round((Z - hm.lo[2] if hasattr(hm, "lo") else (Z - lo[2])) / h))
    i0 = int(round((0 - lo[0]) / h))

    def pocket(y):
        j = int(round((y - lo[1]) / h))
        xs = msk["X"][:, j, 0][sp[:, j, k]]
        zs = msk["Z"][0, j, :][sp[i0, j, :]]
        return float(xs.max()), float(zs.min() - Z), float(zs.max() - Z)

    lip = min(pocket(y)[0] for y in np.arange(-53.6, -50.0, 0.4))
    print(f"shell here {IN_A:.2f} x {IN_B:.2f} (half sizes); silicone: lip (narrowest, y -53.6..-50.4) half width "
          f"{lip:.1f}, pocket at the ring {pocket(Y0 + 1.0)}")
    for c in (0.9, 1.2):
        rg = ring(c)
        ov = (rg ^ shell).volume()
        ovp = (rg ^ plate).volume()
        print(f"ring {c}: one piece {len(rg.decompose()) == 1}, overlap with the shell {ov:.2f} mm3, with the face plate "
              f"{ovp:.2f} mm3, crest half width {IN_A + c:.2f} (over the lip by {IN_A + c - lip:.2f}, "
              f"into the pocket by {IN_A + c - pocket(Y0 + 1.0)[0]:.2f})")
        t = mm.to_trimesh(rg)
        mm.to_trimesh(rg).export(os.path.join(OUT, f"_lock-ring-{c}-body-frame.stl"))
        # print with the back edge (y = Y0 + L) on the bed: y -> -z
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        t = v1.save_clean(t, os.path.join(OUT, f"lock-ring-{c}.stl"))
        print(f"  lock-ring-{c}.stl: watertight {t.is_watertight}, {np.round(t.extents, 1)} mm, ~{t.volume / 1000 * 1.24:.2f} g")
