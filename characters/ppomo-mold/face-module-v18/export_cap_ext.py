"""Deeper dome caps for skull v18 (the cup does not change). Written for Ppomo with help from Claude.
  python export_cap_ext.py 5 12 -> skull-v18-cap-ext5.stl, skull-v18-cap-ext12.stl (back face down, like skull-v18-cap.stl)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = r'''
import os, sys, numpy as np, trimesh
sys.path.insert(0, HERE)
import make_skull_v18 as s
cap = s.build()["cap"].to_mesh()
t = trimesh.Trimesh(np.array(cap.vert_properties)[:, :3], np.array(cap.tri_verts), process=False)
t.export(os.path.join(HERE, f"_skull-v18-cap-ext{EXT}-body-frame.stl"))
t.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [1, 0, 0]))
t.apply_translation(-t.bounds[0])
t.export(os.path.join(HERE, f"skull-v18-cap-ext{EXT}.stl"))
print(f"cap +{EXT} mm: print size {np.round(t.extents, 1)}, watertight {t.is_watertight}")
'''
for ext in sys.argv[1:] or ["5", "12"]:
    subprocess.run([sys.executable, "-c", f"HERE={HERE!r}; EXT={ext!r}\n" + CODE],
                   env=dict(os.environ, SKULL_CAP_EXT=ext), check=True)
