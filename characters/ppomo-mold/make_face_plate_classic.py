"""
Ppomo face plate v4.1 "classic": the ORIGINAL Ppomo face (small dot eyes, little nose, "w" mouth: the same sizes and
places as the version 1/2 face), as a separate plate for the version 4 module.

Same plate as v4 (3.4 mm, follows the body's front surface, glued on the closed front of face-shell-v4, printed
STANDING so the layer lines run straight across). The features are built as smooth solids (not voxels), so they
print rounder than in version 2. No pull grip on the face: pull the face out with your fingers on the silicone edge.

  python make_face_plate_classic.py  ->  face-module-v4/face-plate-v4.1-classic.stl
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import Manifold

import make_face_candidates as fc
import make_face_module_v4 as m4
import make_mold_v1 as v1
from make_hollow_mold import BUMP, mm, sk


def classic_features():
    eyes = Manifold()
    for s in (-1, 1):                                                       # dot eyes
        eyes += fc.ellipsoid(fc.on_surface(s * sk.EYE_X, sk.EYE_Z), (sk.EYE_RX, BUMP, sk.EYE_RZ))
    nose = fc.ellipsoid(fc.on_surface(0.0, sk.NOSE_Z), (1.7, BUMP, 1.25))
    mouth = Manifold()
    for s in (-1, 1):                                                       # the "w" mouth: two lower half circles
        pts = [fc.on_surface(s * sk.MOUTH_ARC + sk.MOUTH_ARC * np.cos(a), sk.MOUTH_TOP + sk.MOUTH_ARC * np.sin(a))
               for a in np.linspace(np.pi, 2 * np.pi, 24)]
        mouth += fc.tube(pts, 0.7, 0.7 * 1.3)
    return eyes, nose, mouth


if __name__ == "__main__":
    body = fc.BODY
    eyes, nose, mouth = classic_features()
    outline = m4.loft(0.0, -75.0, m4.Y_BACK)
    plate = (outline ^ (body - body.translate([0, m4.PLATE_T, 0]))) + ((eyes + nose + mouth) ^ m4.loft(-0.3, -75.0, m4.Y_BACK))
    zb = plate.bounding_box()[2] + 0.6
    plate = plate - v1.box(-40, 40, -90, 0, -10, zb)                        # flat bottom edge to stand on
    print("one piece:", len(plate.decompose()) == 1)
    t = v1.save_clean(mm.to_trimesh(plate), os.path.join(m4.OUT, "face-plate-v4.1-classic.stl"))
    print(f"face-plate-v4.1-classic.stl: watertight {t.is_watertight}, {np.round(t.extents, 1)} mm, ~{t.volume / 1000 * 1.24:.0f} g")
    mm.to_trimesh(plate).export(os.path.join(m4.OUT, "_plate-classic-body-frame.stl"))
    mm.to_trimesh(eyes + nose + mouth).export(os.path.join(m4.OUT, "_classic-features.stl"))
