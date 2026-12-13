"""Export print STLs + preview for skull v18. Written for Ppomo with help from Claude."""
import os
import sys
import zipfile

import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v18 as s   # noqa: E402

P = s.build()
OUT = s.OUT


def raw(m):
    mh = m.to_mesh()
    return trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)


# print-oriented copies: cup stands on its face, cap stands on its flat back
files = []
for name, m, ang in (("skull-v18-cup", P["cup"], -90), ("skull-v18-cap", P["cap"], -90))   # cup: open edge down, face up (no supports); cap: back face down:
    t = raw(m)
    t.export(os.path.join(OUT, f"_{name}-body-frame.stl"))
    tp = t.copy()
    tp.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang), [1, 0, 0]))
    tp.apply_translation(-tp.bounds[0])
    tp.export(os.path.join(OUT, f"{name}.stl"))
    files.append(f"{name}.stl")
    print(name, "print size", np.round(tp.extents, 1), "watertight", t.is_watertight)
with zipfile.ZipFile(os.path.join(OUT, "skull-v18-stl.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(OUT, f), f)

# ---------------- preview
cup, cap = raw(P["cup"]), raw(P["cap"])
body = trimesh.load(s.mm.BODY_STL)
CB, CR, CS = "#1d4e89", "#d1495b", "#c9a3a3"
SP, LO, HH = s.k.MSK["space"], s.k.MSK["lo"], s.hm.h
AX = [LO[i] + HH * np.arange(SP.shape[i]) for i in range(3)]


def pocket(a, axis, val, ij):
    """outline of the cast pocket (silicone at rest) in the cut plane"""
    sl_ = np.take(SP, int(round((val - LO[axis]) / HH)), axis=axis).astype(float)
    rest = [i for i in range(3) if i != axis]                      # sl_[rest0, rest1]
    if rest == list(ij):
        a.contour(AX[rest[0]], AX[rest[1]], sl_.T, [0.5], colors="#e07a00", linewidths=1.0, linestyles="--")
    else:
        a.contour(AX[rest[1]], AX[rest[0]], sl_, [0.5], colors="#e07a00", linewidths=1.0, linestyles="--")

PARTS = ((s.XIAO, "#2a9d8f", "XIAO"), (s.BMP, "#e9c46a", "BMP280"), (s.BAT, "#8d6a9f", "battery"))
fig = plt.figure(figsize=(19, 12))


def sec(a, t, origin, normal, ij, color, lw=1.2):
    try:
        sc = t.section(plane_origin=origin, plane_normal=normal)
    except Exception:
        return
    if sc is None:
        return
    for e in sc.entities:
        v = sc.vertices[e.points]
        a.plot(v[:, ij[0]], v[:, ij[1]], color=color, lw=lw)


# 1) side cut x = 0
a = fig.add_subplot(2, 3, 1)
sec(a, body, [0, 0, 0], [1, 0, 0], (1, 2), CS, 0.8)
pocket(a, 0, 0.0, (1, 2))
sec(a, cup, [0, 0, 0], [1, 0, 0], (1, 2), CB, 1.6)
sec(a, cap, [0, 0, 0], [1, 0, 0], (1, 2), CR, 1.6)
for b, c, n in PARTS:
    a.add_patch(Rectangle((b[2], b[4]), b[3] - b[2], b[5] - b[4], fc=c, alpha=.55, ec="k", lw=.5))
    a.text((b[2] + b[3]) / 2, (b[4] + b[5]) / 2, n, ha="center", va="center", fontsize=8)
a.add_patch(Rectangle((s.Y_IN + 0.3 - s.SOCK_L, s.PCB_TOP), s.SOCK_L, s.SOCK_H, fc="#555", alpha=.6))
a.axvline(s.Y_S, color="k", ls=":", lw=.8)
a.text(s.Y_S, 38, "seam", ha="center", fontsize=8)
a.axvspan(-16, -12, color="#f4a261", alpha=.15)
a.text(-14, 3.0, "neck hole\n(not touched)", ha="center", fontsize=8)
a.set_title("side cut x=0 (face left, neck right)\nblue cup, red cap, pink = head outside, orange dashes = pocket at rest")
a.set_xlim(-60, 0); a.set_ylim(0, 40); a.set_aspect("equal"); a.set_xlabel("y mm"); a.set_ylabel("z mm")

# 2) top cut at the PCB
zc = (s.PCB_BOT + s.PCB_TOP) / 2
a = fig.add_subplot(2, 3, 2)
sec(a, body, [0, 0, zc], [0, 0, 1], (1, 0), CS, 0.8)
pocket(a, 2, zc, (1, 0))
sec(a, cup, [0, 0, zc], [0, 0, 1], (1, 0), CB, 1.6)
sec(a, cap, [0, 0, zc], [0, 0, 1], (1, 0), CR, 1.6)
b = s.XIAO
a.add_patch(Rectangle((b[2], b[0]), b[3] - b[2], b[1] - b[0], fc="#2a9d8f", alpha=.5, ec="k", lw=.5))
a.text((b[2] + b[3]) / 2, 0, "XIAO", ha="center", va="center", fontsize=8)
a.annotate("middle bulge only\n(y -40..-26)", (-33, 24.3), (-58, 33), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("XIAO slots + USB-C\nin the dome cap", (-12, -9.5), (-58, -33), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.axvline(s.Y_S, color="k", ls=":", lw=.8)
a.set_title(f"top cut z={zc:.1f} (XIAO level)")
a.set_xlim(-60, 0); a.set_ylim(-36, 36); a.set_aspect("equal"); a.set_xlabel("y mm"); a.set_ylabel("x mm")

# 3) cross cut through the bulge
a = fig.add_subplot(2, 3, 3)
yq = -33.0
sec(a, body, [0, yq, 0], [0, 1, 0], (0, 2), CS, 0.8)
pocket(a, 1, yq, (0, 2))
sec(a, cup, [0, yq, 0], [0, 1, 0], (0, 2), CB, 1.6)
sec(a, cap, [0, yq, 0], [0, 1, 0], (0, 2), CR, 1.2)
for b, c, n in PARTS:
    a.add_patch(Rectangle((b[0], b[4]), b[1] - b[0], b[5] - b[4], fc=c, alpha=.55, ec="k", lw=.5))
    a.text(0, (b[4] + b[5]) / 2, n, ha="center", va="center", fontsize=8)
a.set_title(f"cross cut y={yq:.0f} (the bulge; orange dashes = pocket at rest)\nbattery / BMP280 loose (one way they fit)")
a.set_xlim(-36, 36); a.set_ylim(0, 40); a.set_aspect("equal"); a.set_xlabel("x mm"); a.set_ylabel("z mm")

# 4) back view
a = fig.add_subplot(2, 3, 4)
sec(a, cap, [0, s.Y_S + 0.3, 0], [0, 1, 0], (0, 2), CR, 1.0)
sec(a, cap, [0, s.Y_BACK - 0.3, 0], [0, 1, 0], (0, 2), CR, 1.6)
a.add_patch(Rectangle((-s.SOCK_W / 2, s.PCB_TOP), s.SOCK_W, s.SOCK_H, fc="#555", alpha=.6))
a.text(0, s.SOCK_TOP + 2.6, "USB-C", ha="center", fontsize=8)
pocket(a, 1, -14.0, (0, 2))
a.text(0, 10.6, "orange dashes = neck hole (cut y -14)", ha="center", fontsize=8, color="#b0621f")
a.set_title("back view: USB-C opens straight out of the dome\n(+ plug-head recess, 2 vents)")
a.set_xlim(-30, 30); a.set_ylim(2, 38); a.set_aspect("equal"); a.set_xlabel("x mm"); a.set_ylabel("z mm")

# 5/6) shaded views
ls = np.array([0.3, -0.5, 0.8]); ls = ls / np.linalg.norm(ls)
for k_, (elev, azim, ttl, shift) in enumerate(((18, -60, "closed (face front-left)", 0.0), (22, 35, "open: dome cap pulled back (XIAO sits in it)", 12.0))):
    a = fig.add_subplot(2, 3, 5 + k_, projection="3d")
    for t, col, dy in ((cup, np.array([0.45, 0.62, 0.85]), 0.0), (cap, np.array([0.90, 0.50, 0.52]), shift)):
        tri = t.triangles + np.array([0, dy, 0])
        sh = 0.35 + 0.65 * np.clip(t.face_normals @ ls, 0, 1)
        a.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(col[None] * sh[:, None], 0, 1), edgecolors="none"))
    a.set_xlim(-30, 30); a.set_ylim(-55, 5); a.set_zlim(-10, 50)
    a.set_box_aspect((1, 1, 1)); a.view_init(elev=elev, azim=azim); a.set_axis_off(); a.set_title(ttl)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "skull-v18-check.png"), dpi=110)
print("saved")
