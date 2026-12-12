# Skull v13 image sheet. Ppomo, with help from Claude.
import sys, os; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import make_hollow_mold as hm
cup = trimesh.load('face-module-v13/_v13-cup-body-frame.stl'); lid = trimesh.load('face-module-v13/_v13-lid-tray-body-frame.stl')
plate = trimesh.load('face-module-v5/_plate-v5.1-body-frame.stl')
if len(plate.faces) > 30000: plate = plate.simplify_quadric_decimation(face_count=30000)
P = {'XIAO': ((-8.9, 8.9, -32.5, -11.5, 14.7, 15.9), '#3d6fd0'), 'USB-C': ((-4.47, 4.47, -12.6, -9.0, 15.9, 19.2), '#9a9a9a'),
     'battery': ((-15.5, 15.5, -38.75, -21.25, 19.5, 23.8), '#ffd24d'), 'BMP280': ((-12.8, 12.8, -46.0, -28.2, 9.5, 14.1), '#6cc57c')}
WIRES = [([(10.0, -28.0, 12.0), (12.5, -25.0, 13.5), (12.5, -20.0, 15.3), (9.6, -18.0, 15.3)], '#d62728'),
         ([(10.0, -20.2, 21.6), (11.0, -18.5, 18.5), (11.0, -16.5, 13.6), (6.0, -15.8, 13.6)], '#222')]
def tube(pts):
    return trimesh.util.concatenate([trimesh.creation.cylinder(radius=0.9, segment=[a, b], sections=10) for a, b in zip(pts[:-1], pts[1:])])
boxm = lambda b: trimesh.creation.box(bounds=[[b[0], b[2], b[4]], [b[1], b[3], b[5]]])
light = np.array([-0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
def add(ax, t, col, dy=0, clip_x=None, alpha=1):
    t = t.copy(); t.apply_translation([0, dy, 0])
    if clip_x is not None: t = t.slice_plane([clip_x, 0, 0], [1, 0, 0], cap=True)
    sh = 0.42 + 0.58 * np.clip(t.face_normals @ light, 0, 1); fc = np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1)
    fc = np.c_[fc, np.full(len(fc), alpha)]
    ax.add_collection3d(Poly3DCollection(t.triangles, facecolors=fc, edgecolors=fc, linewidths=.15))
def frame(ax, el, az, title, lim):
    ax.set_xlim(-lim, lim); ax.set_ylim(-31 - lim, -31 + lim); ax.set_zlim(18 - lim, 18 + lim); ax.set_box_aspect((1, 1, 1))
    ax.view_init(el, az); ax.axis('off'); ax.set_title(title, fontsize=11)
fig = plt.figure(figsize=(18, 12), dpi=140)
ax = fig.add_subplot(2, 3, 1, projection='3d')
add(ax, plate, '#f4c9a8'); add(ax, cup, '#efe9df'); add(ax, lid, '#bcd6ea')
frame(ax, 18, -50, '1. assembled: face plate | cranium cup | round back lid', 30)
ax = fig.add_subplot(2, 3, 2, projection='3d'); ax.computed_zorder = False
add(ax, lid, '#bcd6ea', 22); add(ax, cup, '#efe9df', 0, clip_x=0)
for n, (b, c) in P.items(): add(ax, boxm(b), c, 22 if n in ('XIAO', 'USB-C', 'battery') else 0)
for pts, c in WIRES: add(ax, tube(pts), c, 22)
add(ax, plate, '#f4c9a8', -14)
frame(ax, 22, -150, '2. exploded (cup cut in half)\nface | cup + BMP280 cradle | lid = drawer: tray holds XIAO + battery', 44)
ax = fig.add_subplot(2, 3, 3, projection='3d'); ax.computed_zorder = False
add(ax, plate, '#f4c9a8', 0, clip_x=0); add(ax, cup, '#efe9df', 0, clip_x=0); add(ax, lid, '#bcd6ea', 0, clip_x=0)
for n, (b, c) in P.items(): add(ax, boxm(b), c, 0, clip_x=0)
for pts, c in WIRES: add(ax, tube(pts), c)
frame(ax, 12, 205, '3. cut in half: parts + wires (red I2C, black battery)', 30)
# side section with silicone
m = hm.masks(); h = hm.h; lo = m['lo']; sil = m['body'] & ~m['space']; i0 = int(round(-lo[0] / h)); k0 = int(round((17.5 - lo[2]) / h))
def sect(ax, o, nrm, ix, ylim, title, zoom=None):
    if nrm == [1, 0, 0]: ax.contourf(lo[1] + np.arange(sil.shape[1]) * h, lo[2] + np.arange(sil.shape[2]) * h, sil[i0].T.astype(float), [.5, 1.5], colors=['#f6b8cc'])
    else: ax.contourf(lo[1] + np.arange(sil.shape[1]) * h, lo[0] + np.arange(sil.shape[0]) * h, sil[:, :, k0].astype(float), [.5, 1.5], colors=['#f6b8cc'])
    for t, fc, ec in ((plate, '#f4c9a8', '#a0522d'), (cup, '#e3dccf', '#333'), (lid, '#bcd6ea', '#2a5c87')):
        s = t.section(plane_origin=o, plane_normal=nrm)
        if s is None: continue
        for poly in s.to_2D(to_2D=np.eye(4))[0].polygons_full if False else []: pass
        for e in s.discrete: ax.fill(e[:, ix[0]], e[:, ix[1]], fc=fc, ec=ec, lw=.9, zorder=4)
    if nrm == [1, 0, 0]:
        for pts, c in WIRES: q = np.array(pts); ax.plot(q[:, 1], q[:, 2], c=c, lw=2, ls=':', zorder=6)
        for n, (b, c) in P.items(): ax.add_patch(Rectangle((b[2], b[4]), b[3] - b[2], b[5] - b[4], fc=c, ec='k', lw=.5, zorder=5))
    else:
        for n, (b, c) in P.items(): ax.add_patch(Rectangle((b[2], b[0]), b[3] - b[2], b[1] - b[0], fc=c, ec='k', lw=.5, zorder=3, alpha=.45))
    ax.set_aspect('equal'); ax.set_xlim(*(zoom[0] if zoom else (-62, 0))); ax.set_ylim(*(zoom[1] if zoom else ylim)); ax.grid(alpha=.2); ax.set_title(title, fontsize=10)
ax = fig.add_subplot(2, 3, 4); sect(ax, [0, 0, 0], [1, 0, 0], [1, 2], (-3, 44), '4. side cut to scale (pink = silicone at rest)')
kw = dict(fontsize=7.5, ha='center', arrowprops=dict(arrowstyle='-', lw=.6), bbox=dict(fc='w', ec='none', alpha=.85, pad=.5), zorder=9)
ax.annotate('GROOVE: silicone face lip\nsits here (4.0 mm, lip 4.5)', (-49.6, 29.1), (-48, 40), **kw)
ax.annotate('inner jaw (forehead)\n+4.5 side / +2.2 top', (-46.5, 30.9), (-30, 41), **kw)
ax.annotate('face plate = outer jaw', (-54, 8), (-50, 0.5), **kw)
ax.annotate('drawer lid: USB-C\nwindow + tray', (-10, 17.5), (-7, 30), **kw)
ax.annotate('wires (dotted: beside the cut)', (-17, 14), (-26, 3), **kw)
ax.annotate('front wall stops the board\nwhen USB is pushed in', (-33.5, 17), (-40, 27.5), **kw)
ax = fig.add_subplot(2, 3, 5); sect(ax, [0, 0, 17.5], [0, 0, 1], [1, 0], (-34, 34), '5. top cut to scale')
ax = fig.add_subplot(2, 3, 6); sect(ax, [0, 0, 0], [1, 0, 0], [1, 2], None, '6. close-up: the grommet lock (top edge)', zoom=((-60, -38), (22, 38)))
ax.annotate('outer jaw\n(face plate rim)', (-53.2, 29.8), (-57, 35.5), **kw)
ax.annotate('groove', (-49.6, 29.0), (-50, 24.5), **kw)
ax.annotate('inner jaw: pressure must\nstretch the lip over this', (-46.8, 31.0), (-43, 36.5), **kw)
plt.tight_layout(); plt.savefig('face-module-v13/skull-v13.png', facecolor='white'); print('ok')
