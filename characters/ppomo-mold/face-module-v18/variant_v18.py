"""Bulge variants of the v18 cup (the cap does not change). Written for Ppomo with help from Claude.
  python variant_v18.py  -> skull-v18-cup-bulge-slight.stl, skull-v18-cup-bulge-small.stl + numbers
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = r'''
import os, sys, numpy as np, trimesh
from scipy import ndimage
sys.path.insert(0, HERE)
import make_skull_v18 as s
P = s.build()
k, M, H = s.k, s.k.MSK, s.hm.h
def raw(m):
    mh = m.to_mesh(); return trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)
cup = raw(P["cup"]); t2 = cup.copy(); t2.merge_vertices()
din = ndimage.distance_transform_edt(~M["space"]) * H
to = raw(P["outer"]); cen = to.triangles_center
dc = ndimage.map_coordinates(din, [(cen[:, i] - M["lo"][i]) / H for i in range(3)], order=1)
fy = -(to.face_normals[:, 1]) * to.area_faces * np.clip(dc - 0.3, 0, None); sel = cen[:, 1] > -38
sh = (cen[:, 1] > -39) & (cen[:, 1] < -33)
W, T = 2 * s.P["A"], s.P["top"] - s.P["bot"]
per = lambda a, b: np.pi * (3 * (a + b) - np.sqrt((3 * a + b) * (a + 3 * b)))
inside = (s.loft(s.inset(P["sl"], s.WALL, None, s.Y_IN)) - P["cap"] - P["cup"]) ^ s.bx(-60, 60, -49.0, 0, -20, 60)
plate = s.to_mf(trimesh.load(os.path.join(s.ROOT, "face-module-v5", "_plate-v5.1-body-frame.stl")))
print(f"{NAME}: bulge {W:.1f} x {T:.1f} (top {s.P['top']:.1f}, bottom {s.P['bot']:.1f}), tunnel stretch to let go {per(W/2, T/2)/111-1:.0%}, "
      f"press in front half {np.mean(np.clip(dc[sh], 0, None)):.2f} mm, hold {fy[sel & (fy > 0)].sum():.0f}, "
      f"room {inside.volume()/1000:.1f} cm3, plate overlap {(plate ^ P['cup']).volume():.3f}, cup vs cap {(P['cup'] ^ P['cap']).volume():.3f}, "
      f"watertight {cup.is_watertight}/{t2.is_watertight}, pieces {len(P['cup'].decompose())}")
tp = cup.copy()
tp.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [1, 0, 0]))
tp.apply_translation(-tp.bounds[0])
tp.export(os.path.join(HERE, f"skull-v18-cup-bulge-{NAME}.stl"))
'''
for name, b in (("printed", "1.6,1.6,1.6"), ("slight", "1.1,1.1,1.6"), ("small", "0.6,0.6,1.6")):
    env = dict(os.environ, SKULL_BULGE=b)
    subprocess.run([sys.executable, "-c", f"HERE={HERE!r}; NAME={name!r}\n" + CODE], env=env, check=True)
