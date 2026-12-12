# Skull v13 concept sheet: true-scale sections over the real cast pocket. Written for Ppomo with help from Claude.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import make_hollow_mold as hm
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = hm.masks(); h = hm.h; lo = m['lo']; sil = m['body'] & ~m['space']
i0 = int(round((0 - lo[0]) / h)); k0 = int(round((17.5 - lo[2]) / h))
F = trimesh.load('face-module-v12/_skull-front-body-frame.stl'); Bk = trimesh.load('face-module-v12/_skull-back-body-frame.stl')
PL = trimesh.load('face-module-v5/_plate-v5.1-body-frame.stl')
SIL = '#f6b8cc'; SK = '#3b3b3b'
def outline(t, o, n, ix):
    s = t.section(plane_origin=o, plane_normal=n); return [] if s is None else [e[:, ix] for e in s.discrete]
def env(curves, y, side):  # outer surface coordinate at y (max or min of 2nd coord)
    pts = np.vstack(curves); sel = np.abs(pts[:, 0] - y) < 0.6
    return pts[sel, 1].max() if side > 0 else pts[sel, 1].min()
def barb(ax, y, v, side, hgt=0.8, run=2.5, c='#d62728'):
    # ramp on the +y side (goes in easily), steep wall facing the face (-y): bites when pressure pushes it out
    ax.add_patch(Polygon([(y, v), (y, v + side * hgt), (y + run, v)], closed=True, fc=c, ec=c, lw=.8, zorder=6))
def box(ax, b, c, lab=None, **k):
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc=c, ec='k', lw=.6, zorder=5, **k))
    if lab: ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, lab, fontsize=6.5, ha='center', va='center', zorder=7)
def note(ax, xy, txt, xyt, c='k'):
    ax.annotate(txt, xy, xyt, fontsize=7.5, color=c, ha='center', va='center', zorder=9,
                arrowprops=dict(arrowstyle='-', color=c, lw=.7), bbox=dict(fc='white', ec='none', alpha=.85, pad=.6))

fig = plt.figure(figsize=(16, 11), dpi=150)
# ---- 1. 3D outside ----
ax3 = fig.add_subplot(2, 2, 1, projection='3d')
light = np.array([-0.3, -0.7, 0.65]); light /= np.linalg.norm(light)
for t, c in [(PL, '#f4c9a8'), (F, '#f1ede6'), (Bk, '#cfe2f0')]:
    t = t.simplify_quadric_decimation(face_count=40000) if len(t.faces) > 40000 else t
    sh = 0.35 + 0.65 * np.clip(t.face_normals @ light, 0, 1); fc = np.clip(np.array(matplotlib.colors.to_rgb(c))[None] * sh[:, None], 0, 1)
    ax3.add_collection3d(Poly3DCollection(t.triangles, facecolors=fc, edgecolors=fc, linewidths=.2))
ax3.set_xlim(-24, 24); ax3.set_ylim(-58, -10); ax3.set_zlim(-6, 42); ax3.set_box_aspect((1, 1, 1)); ax3.view_init(22, -62); ax3.axis('off')
ax3.set_title('1. Outside (v12 shape; red + blue parts still to add)\nface plate | cranium (deep cup) | round back (click lid)', fontsize=10)

# ---- 2. side section ----
ax = fig.add_subplot(2, 2, 2)
ext = [lo[1], lo[1] + sil.shape[1] * h, lo[2], lo[2] + sil.shape[2] * h]
ax.contourf(np.linspace(ext[0], ext[1], sil.shape[1]), np.linspace(ext[2], ext[3], sil.shape[2]), sil[i0].T.astype(float), [.5, 1.5], colors=[SIL])
cf = outline(F, [0, 0, 0], [1, 0, 0], [1, 2]); cb = outline(Bk, [0, 0, 0], [1, 0, 0], [1, 2])
for e in cf + cb: ax.plot(e[:, 0], e[:, 1], c=SK, lw=1.3, zorder=4)
for e in outline(PL, [0, 0, 0], [1, 0, 0], [1, 2]): ax.fill(e[:, 0], e[:, 1], c='#f4c9a8', ec='#a0522d', lw=.8, zorder=4)
box(ax, (-46, 9.5, -28.2, 14.1), '#9fd8a8', 'BMP280')
box(ax, (-32.5, 14.7, -11.5, 15.9), '#4a78c2')
ax.text(-22, 15.3, 'XIAO', fontsize=6, color='white', ha='center', va='center', zorder=8)
box(ax, (-38.75, 19.5, -21.25, 23.8), '#ffd86b', 'battery')
box(ax, (-12.2, 15.9, -9.0, 19.2), '#888')
# wires
t = np.linspace(0, 1, 30)
for dz in (0, .5, 1, 1.5):
    ax.plot(-28.2 + 9 * t, 11 + dz + 3.5 * t ** 2, c='#e23', lw=.7, zorder=6)
ax.plot(-21.25 + 6 * t, 21.6 - 6.9 * t ** .7, c='k', lw=.9, zorder=6); ax.plot(-21.25 + 6.5 * t, 21.0 - 6.3 * t ** .7, c='#e23', lw=.9, zorder=6)
# USB collar + end stop (new)
ax.add_patch(Rectangle((-15, 19.2), 5.6, 1.6, fc='none', ec='#1a6fd1', hatch='////', lw=1, zorder=7))
ax.add_patch(Rectangle((-34.3, 14.3), 1.8, 3.7, fc='none', ec='#1a6fd1', hatch='////', lw=1, zorder=7))
# barbs (new)
for y in (-46.5, -43, -39.5):
    barb(ax, y, env(cf, y + 1.2, 1), +1); barb(ax, y, env(cf, y + 1.2, -1), -1)
ax.axvline(-21, ymin=.1, ymax=.9, c='#777', ls='--', lw=.8)
note(ax, (-21, 31), 'click seam\n(open for repair)', (-21, 40))
note(ax, (-43, 31.6), 'NEW: 3 barbs\n(slide in, bite out)', (-42, 44), '#d62728')
note(ax, (-12.5, 20.5), 'NEW: USB collar', (-6, 31), '#1a6fd1')
note(ax, (-33.5, 17.5), 'NEW: end stop\n(clears BMP280 by 0.2)', (-40, 27.3), '#1a6fd1')
note(ax, (-9.2, 17.5), 'USB-C at the\nback surface', (2, 12))
note(ax, (-56.3, 5.5), 'fingernail notch\n(pull out to charge)', (-58, -4))
note(ax, (-52, 29), 'face plate rim\ncovers the lip', (-60, 36))
note(ax, (-28, 37), 'silicone body (flesh)', (-30, 50), '#b03060')
ax.set_xlim(-66, 8); ax.set_ylim(-8, 54); ax.set_aspect('equal'); ax.set_xlabel('mm (face at -54)'); ax.grid(alpha=.2)
ax.set_title('2. Side cut, to scale (cast pocket from the core design)', fontsize=10)

# ---- 3. top section ----
ax = fig.add_subplot(2, 2, 4)
ax.contourf(np.linspace(ext[0], ext[1], sil.shape[1]), np.linspace(lo[0], lo[0] + sil.shape[0] * h, sil.shape[0]), sil[:, :, k0].astype(float), [.5, 1.5], colors=[SIL])
cf = outline(F, [0, 0, 17.5], [0, 0, 1], [1, 0]); cb = outline(Bk, [0, 0, 17.5], [0, 0, 1], [1, 0])
for e in cf + cb: ax.plot(e[:, 0], e[:, 1], c=SK, lw=1.3, zorder=4)
for e in outline(PL, [0, 0, 17.5], [0, 0, 1], [1, 0]): ax.fill(e[:, 0], e[:, 1], c='#f4c9a8', ec='#a0522d', lw=.8, zorder=4)
box(ax, (-32.5, -8.9, -11.5, 8.9), '#4a78c2', None, alpha=.35)
box(ax, (-38.75, -15.5, -21.25, 15.5), '#ffd86b', None, alpha=.35); ax.text(-30, 12, 'battery (above)', fontsize=6.5, ha='center', zorder=8)
box(ax, (-46, -12.8, -28.2, 12.8), '#9fd8a8', None, alpha=.35); ax.text(-40, -11, 'BMP280 (below)', fontsize=6.5, ha='center', zorder=8)
ax.text(-22, 0, 'XIAO', fontsize=7, ha='center', zorder=8)
for y in (-46.5, -43, -39.5):
    barb(ax, y, env(cf, y + 1.2, 1), +1); barb(ax, y, env(cf, y + 1.2, -1), -1)
for x in (-6.5, 6.5): ax.plot([-10.2, -8.6], [x, x], c='w', lw=2.5, zorder=8)
note(ax, (-9.4, 6.5), 'breathing holes', (2, 16))
note(ax, (-23, 9.5), 'wires run here\n(both sides)', (-24, 30))
ax.add_patch(FancyArrowPatch((-58, -27), (-46, -27), arrowstyle='<-', mutation_scale=10, color='#d62728'))
ax.text(-52, -30.5, 'air pressure ~9 N\npushes it out', fontsize=7, ha='center', color='#d62728')
ax.set_xlim(-66, 8); ax.set_ylim(-38, 38); ax.set_aspect('equal'); ax.set_xlabel('mm'); ax.grid(alpha=.2)
ax.set_title('3. Top cut, to scale', fontsize=10)

# ---- text ----
axt = fig.add_subplot(2, 2, 3); axt.axis('off')
axt.text(0, 1, "SKULL = Ppomo's cranium\n"
 "One hard round shell inside the silicone flesh. Face over crown to a round back.\n\n"
 "Face plate = cork: rim covers the silicone edge, fingernail notch to pull it out.\n"
 "Seals the body. Locks against ~9 N of air pressure.\n"
 "Deep front cup + click lid at the back (open for repair).\n"
 "Holds BMP280, XIAO, battery AND wires with room.\n"
 "USB-C at the back surface. Breathing holes at the back.\n\n"
 "WHY v10 CAME OUT (measured on the cast pocket):\n"
 "  behind the face lip the pocket widens only ~0.8 mm (sides) / ~1.2 mm (top),\n"
 "  so a skull that just fills the pocket has nothing to hook on.\n"
 "FIX (red): 3 sawtooth barbs, 0.8 mm, like a hose barb: ramp in, steep wall out.\n"
 "WHY USB pushed the board: nothing held the board's ends.\n"
 "FIX (blue): collar around the socket (back) + end stop at the board's\n"
 "  front edge. Board underside (pads, wires) still touches nothing.\n\n"
 "Not tested yet: barb grip vs pulling by hand (needs a print test).",
 fontsize=9.5, va='top', family='monospace')
plt.tight_layout(); plt.savefig('face-module-v13/skull-v13-concept.png', facecolor='white')
print('ok')
