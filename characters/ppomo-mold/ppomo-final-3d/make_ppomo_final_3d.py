"""
Ppomo FINAL look in 3D (for three.js): the cast silicone body with the v5.1 face plate (classic face) in place.

Same geometry as make_face_module_v5.py (CHEEKS=False: 2.0 mm rim, fingernail notch), but split by colour so a
web page can colour and animate the parts:
  body      the silicone body with its face opening          (pink)
  faceplate the printed face plate without the face features  (cream)
  features  eyes, nose and the "w" mouth                      (dark)
Units: mm. Body frame: x = left/right, y = front/back (the face looks toward -y), z = up (bottom at z = 0).
The GLB is converted to three.js style: metres, y up, face looking toward +z.

  python make_ppomo_final_3d.py  ->  ppomo-final-3d/ppomo-final.glb (full), ppomo-final-light.glb (for the web),
                                     ppomo-final-*.stl (mm, body frame)
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh

import make_face_module_v5 as m5
from make_hollow_mold import mm, sk, prism_y
from manifold3d import Manifold

OUT = os.path.join(m5.HERE, "ppomo-final-3d")
COLORS = {"body": (247, 181, 198, 255), "faceplate": (255, 246, 236, 255), "features": (60, 58, 70, 255)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    import make_face_candidates as fc
    from make_face_plate_classic import classic_features
    body = m5.mm.to_manifold(trimesh.load(mm.BODY_STL))

    # the face plate, exactly as make_face_module_v5.py builds it, but without the features
    core = m5.loft(0.0, -75.0, m5.Y_BACK) ^ (body.translate([0, -0.1, 0]) - body.translate([0, m5.PLATE_T, 0]))
    rim = Manifold()
    for k in range(9):
        d0, d1 = m5.RIM_T * k / 9, m5.RIM_T * (k + 1) / 9
        dm = (d0 + d1) / 2 - (m5.RIM_T - m5.RIM_R)
        inset = 0.0 if dm <= 0 else m5.RIM_R - np.sqrt(max(m5.RIM_R ** 2 - dm ** 2, 0.0))
        a, b = sk.WIN_A + m5.FRONT_SEAL + m5.RIM - inset, sk.WIN_B + m5.FRONT_SEAL + m5.RIM - inset
        rim += prism_y(a, b, -90.0, -20.0) ^ (body.translate([0, -d1, 0]) - body.translate([0, -d0 + 0.05, 0]))
    plate = core + rim
    z_open = m5.Z - (sk.WIN_B + m5.FRONT_SEAL)
    z_rim_bot = z_open - m5.RIM
    notch = m5.box((-m5.NAIL_W / 2, m5.NAIL_W / 2, -90.0, -20.0, z_rim_bot - 1.0, min(z_rim_bot + 0.6 + m5.NAIL_H, z_open - 0.1))) ^ \
        (body.translate([0, -m5.NAIL_D, 0]) - body.translate([0, 1.0, 0]))
    plate = plate - notch
    plate = plate - m5.box((-40, 40, -90, 0, -10, plate.bounding_box()[2] + 0.6))   # the printed flat bottom edge
    eyes, nose, mouth = classic_features()
    features = (eyes + nose + mouth).translate([0, -m5.RIM_T, 0]) - plate        # only the raised part shows

    # the silicone body: the v6 body with the face opening (the plate's plug fills it)
    silicone = trimesh.load(os.path.join(m5.HERE, "ppomo-body-face-opening.stl"))

    parts = {"body": silicone, "faceplate": mm.to_trimesh(plate), "features": mm.to_trimesh(features)}
    LIGHT = {"body": 30000, "faceplate": 12000, "features": 5000}               # triangles in the light version
    full, light = trimesh.Scene(), trimesh.Scene()
    for name, t in parts.items():
        t.export(os.path.join(OUT, f"ppomo-final-{name}.stl"))
        for scene, mesh in ((full, t), (light, t.simplify_quadric_decimation(face_count=min(LIGHT[name], len(t.faces))))):
            g = mesh.copy()
            g.apply_scale(0.001)                                                 # mm -> m
            g.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))   # z up -> y up, face -> +z
            mat = trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=COLORS[name],
                                                      roughnessFactor=0.55 if name == "body" else 0.45, metallicFactor=0.0)
            g.visual = trimesh.visual.TextureVisuals(material=mat)
            scene.add_geometry(g, node_name=name, geom_name=name)
        print(f"{name}: {len(t.faces)} triangles, {np.round(t.extents, 1)} mm, watertight {t.is_watertight}")
    full.export(os.path.join(OUT, "ppomo-final.glb"))
    light.export(os.path.join(OUT, "ppomo-final-light.glb"))
    print("ppomo-final.glb (full) and ppomo-final-light.glb (~47k triangles) written")
