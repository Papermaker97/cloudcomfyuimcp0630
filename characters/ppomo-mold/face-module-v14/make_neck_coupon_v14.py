"""Neck-lock test ring for skull v14: groove + bulb + lead-in only (y -24..back), hollow.
Push it into the real body's neck from the face side, then pull it out. Written for Ppomo with help from Claude."""
import os, sys
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v14 as s  # noqa: E402

sl = s.profile()
outer = s.loft(sl, 0.0, -24.0, None)
inner = s.loft(sl, s.WALL, -24.0, None)
ring = outer - inner.translate([0, 0, 0])
# close the back so the push face is like the real lid (flat back, same chamfer); front stays open to hold it
ring = ring + (outer ^ s.bx(-60, 60, s.Y_BACK - 1.6, s.Y_BACK + 1, -20, 60))
mh = ring.to_mesh()
t = trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)
R = trimesh.transformations.rotation_matrix(np.radians(-90), [1, 0, 0])      # back face on the bed
t.apply_transform(R)
t.apply_translation(-t.bounds[0])
t.export(os.path.join(s.OUT, "neck-coupon-v14.stl"))
print("size", np.round(t.extents, 1), "g", round(ring.volume() * 1.24 / 1000, 1), "watertight", t.is_watertight)
