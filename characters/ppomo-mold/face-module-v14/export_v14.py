"""Export print STLs + preview for skull v14. Written for Ppomo with help from Claude."""
import os
import sys
import zipfile

import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v14 as s   # noqa: E402

P = s.build()
OUT = s.OUT
BMP, BAT = np.load(os.path.join(OUT, "_parts.npy"))      # written by check_v14.py


def raw(m):
    mh = m.to_mesh()
    return trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)


# body-frame copies (for checking in a viewer) and print-oriented copies (y -> up)
R = trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0])
files = []
for name, m in (("skull-v14-cup", P["cup"]), ("skull-v14-lid", P["lid"])):
    t = raw(m)
    t.export(os.path.join(OUT, f"_{name}-body-frame.stl"))
    tp = t.copy()
    tp.apply_transform(R)
    tp.apply_translation([-tp.bounds[0][0], -tp.bounds[0][1], -tp.bounds[0][2]])
    tp.export(os.path.join(OUT, f"{name}.stl"))
    files.append(f"{name}.stl")
    print(name, "print size", np.round(tp.extents, 1), "watertight(raw)", t.is_watertight)
with zipfile.ZipFile(os.path.join(OUT, "skull-v14-stl.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(OUT, f), f)

# ---------------- preview
cup, lid = raw(P["cup"]), raw(P["lid"])
body = trimesh.load(s.mm.BODY_STL)
fig, ax = plt.subplots(1, 3, figsize=(18, 6.4))


def draw_sec(a, t, origin, normal, ij, color, lw=1.2, fill=None):
    try:
        sec = t.section(plane_origin=origin, plane_normal=normal)
    except Exception:
        return
    if sec is None:
        return
    for e in sec.entities:
        v = sec.vertices[e.points]
        a.plot(v[:, ij[0]], v[:, ij[1]], color=color, lw=lw)


# 1) side cut x = 0 (y horizontal, z up) with the cast pocket
a = ax[0]
draw_sec(a, body, [0, 0, 0], [1, 0, 0], (1, 2), "#c9a3a3", 0.8)
draw_sec(a, cup, [0, 0, 0], [1, 0, 0], (1, 2), "#1d4e89", 1.6)
draw_sec(a, lid, [0, 0, 0], [1, 0, 0], (1, 2), "#d1495b", 1.6)
for b, c, n in ((s.XIAO, "#2a9d8f", "XIAO"), (BMP, "#e9c46a", "BMP280"), (BAT, "#8d6a9f", "battery")):
    a.add_patch(Rectangle((b[2], b[4]), b[3] - b[2], b[5] - b[4], fc=c, alpha=.55, ec="k", lw=.5))
    a.text((b[2] + b[3]) / 2, (b[4] + b[5]) / 2, n, ha="center", va="center", fontsize=8)
a.add_patch(Rectangle((s.Y_SEAT + 0.3 - 7.35, s.PCB_TOP), 7.35, s.SOCK_H, fc="#555", alpha=.6))
a.axvspan(-16, -12, color="#f4a261", alpha=.15)
a.text(-14, 3.0, "neck hole\n(-16..-12)", ha="center", fontsize=8)
a.set_title("side cut x=0 (face left, torso right)\nblue cup, red lid, pink = silicone body")
a.set_xlim(-60, 4); a.set_ylim(0, 40); a.set_aspect("equal"); a.set_xlabel("y mm"); a.set_ylabel("z mm")

# 2) top cut z = 18.75 (y horizontal, x up)
a = ax[1]
draw_sec(a, body, [0, 0, 18.75], [0, 0, 1], (1, 0), "#c9a3a3", 0.8)
draw_sec(a, cup, [0, 0, 18.75], [0, 0, 1], (1, 0), "#1d4e89", 1.6)
draw_sec(a, lid, [0, 0, 18.75], [0, 0, 1], (1, 0), "#d1495b", 1.6)
a.add_patch(Rectangle((BMP[2], BMP[0]), BMP[3] - BMP[2], BMP[1] - BMP[0], fc="#e9c46a", alpha=.5, ec="k", lw=.5))
a.axvspan(-16, -12, color="#f4a261", alpha=.15)
a.annotate("groove: neck sits here\n(same section, no push)", (-17, 13.8), (-40, 30), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("bulb: holds it\n(45 deg ramp)", (-10.5, 16.0), (-8, 30), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.set_title("top cut z=18.75 (BMP280 layer)")
a.set_xlim(-60, 4); a.set_ylim(-36, 36); a.set_aspect("equal"); a.set_xlabel("y mm"); a.set_ylabel("x mm")

# 3) back view (lid, USB, rails)
a = ax[2]
yb = s.Y_BACK - 0.05
draw_sec(a, cup, [0, s.Y_SEAT + 1.3, 0], [0, 1, 0], (0, 2), "#1d4e89", 1.6)
draw_sec(a, lid, [0, s.Y_SEAT + 1.3, 0], [0, 1, 0], (0, 2), "#d1495b", 1.6)
draw_sec(a, lid, [0, s.Y_SEAT + 0.5, 0], [0, 1, 0], (0, 2), "#d1495b", 0.6)
a.add_patch(Rectangle((-s.SOCK_W / 2, s.PCB_TOP), s.SOCK_W, s.SOCK_H, fc="#555", alpha=.6))
a.text(0, s.PCB_TOP + s.SOCK_H + 0.6, "USB-C", ha="center", fontsize=8)
a.annotate("lid slides in from +x", (12, 23), (4, 33), fontsize=8, arrowprops=dict(arrowstyle="<-"))
a.set_title("back view (cut 1.3 mm into the lid)\nneck hole at rest: 15.2 x 16")
a.add_patch(Rectangle((-7.6, 12.4), 15.2, 16, fill=False, ls="--", ec="#f4a261"))
a.set_xlim(-20, 20); a.set_ylim(4, 34); a.set_aspect("equal"); a.set_xlabel("x mm")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "skull-v14-check.png"), dpi=130)
print("saved")
