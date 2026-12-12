# Skull v13 shape study: a real cranium (bigger than the pocket behind the face), to scale. Ppomo, with help from Claude.
import sys, os; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator as P
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import make_hollow_mold as hm
# profile (body frame, face at y -54): half width A, top T, bottom Bt
Ys = [-51.6, -49.0, -46.0, -42.0, -36.0, -30.0, -25.0, -20.0, -15.0, -11.5, -9.5, -8.6]
A  = [20.4, 20.7, 23.5, 25.8, 26.6, 26.6, 25.6, 22.8, 18.0, 12.5, 8.0, 0.5]
T  = [29.2, 29.2, 30.6, 33.0, 35.0, 35.5, 35.0, 33.2, 30.6, 27.6, 25.2, 20.5]
Bt = [5.8, 5.8, 5.6, 5.4, 5.3, 5.3, 5.6, 6.8, 8.6, 10.6, 12.6, 16.0]
fa, ft, fb = P(Ys, A), P(Ys, T), P(Ys, Bt)
ys = np.linspace(Ys[0], Ys[-1], 140); E = 2.4
th = np.linspace(0, 2 * np.pi, 120, endpoint=False)
c, s = np.cos(th), np.sin(th)
sx = np.sign(c) * np.abs(c) ** (2 / E); sz = np.sign(s) * np.abs(s) ** (2 / E)
V = []
for y in ys:
    a, t, b = fa(y), ft(y), fb(y); zc, hb = (t + b) / 2, (t - b) / 2
    V.append(np.c_[a * sx, np.full_like(sx, y), zc + hb * sz])
V = np.array(V); n = len(th); F = []
for i in range(len(ys) - 1):
    for j in range(n):
        a0, a1, b0, b1 = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
        F += [[a0, b0, a1], [a1, b0, b1]]
verts = V.reshape(-1, 3); c0 = len(verts); c1 = c0 + 1
verts = np.vstack([verts, V[0].mean(0), V[-1].mean(0)])
F += [[c0, (j + 1) % n, j] for j in range(n)] + [[c1, (len(ys) - 1) * n + j, (len(ys) - 1) * n + (j + 1) % n] for j in range(n)]
skull = trimesh.Trimesh(verts, np.array(F), process=True)
skull.export('face-module-v13/_skull-v13-shape-body-frame.stl')
plate = trimesh.load('face-module-v5/_plate-v5.1-body-frame.stl')
v12 = [trimesh.load('face-module-v12/_skull-front-body-frame.stl'), trimesh.load('face-module-v12/_skull-back-body-frame.stl')]
m = hm.masks(); h = hm.h; lo = m['lo']; sil = m['body'] & ~m['space']
i0 = int(round(-lo[0] / h)); k0 = int(round((17.5 - lo[2]) / h))
# numbers
def pocket_side(y): j = int(round((y - lo[1]) / h)); xs = lo[0] + np.arange(sil.shape[0]) * h; return xs[m['space'][:, j, k0] & (xs > 0)].max()
def body_side(y): j = int(round((y - lo[1]) / h)); xs = lo[0] + np.arange(sil.shape[0]) * h; return xs[m['body'][:, j, k0] & (xs > 0)].max()
def pz(y, top): j = int(round((y - lo[1]) / h)); zs = lo[2] + np.arange(sil.shape[2]) * h; q = zs[m['space'][i0, j]]; return q.max() if top else q.min()
def bz(y, top): j = int(round((y - lo[1]) / h)); zs = lo[2] + np.arange(sil.shape[2]) * h; q = zs[m['body'][i0, j]]; return q.max() if top else q.min()
print("y    skull side / pocket / silicone left | skull top / pocket / silicone left")
for y in (-46, -42, -36, -30, -25, -20):
    print(f"{y:4d}  {fa(y):5.1f} / {pocket_side(y):5.1f} / {body_side(y)-fa(y):4.1f}   |  {ft(y):5.1f} / {pz(y,1):5.1f} / {bz(y,1)-ft(y):4.1f}")
print("hook behind the face opening (side, top):", round(float(fa(-36) - 20.8), 1), round(float(ft(-30) - 28.4), 1), "mm  (v12: ~2.3, ~2.0 but the pocket gave them no undercut)")
SIL = '#f6b8cc'
fig = plt.figure(figsize=(16, 10), dpi=150)
light = np.array([-0.35, -0.6, 0.7]); light /= np.linalg.norm(light)
def draw3d(ax, meshes, el, az, title):
    for t, col in meshes:
        sh = 0.4 + 0.6 * np.clip(t.face_normals @ light, 0, 1); fc = np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1)
        ax.add_collection3d(Poly3DCollection(t.triangles, facecolors=fc, edgecolors=fc, linewidths=.2))
    ax.set_xlim(-28, 28); ax.set_ylim(-60, -4); ax.set_zlim(-8, 48); ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.axis('off'); ax.set_title(title, fontsize=11)
pl = plate.simplify_quadric_decimation(face_count=30000) if len(plate.faces) > 30000 else plate
draw3d(fig.add_subplot(2, 3, 1, projection='3d'), [(skull, '#efe9df'), (pl, '#f4c9a8')], 20, -55, 'v13 skull + face plate')
draw3d(fig.add_subplot(2, 3, 2, projection='3d'), [(skull, '#efe9df'), (pl, '#f4c9a8')], 5, 0, 'side: face, forehead, crown, back of head')
draw3d(fig.add_subplot(2, 3, 3, projection='3d'), [(skull, '#efe9df')], 25, 135, 'back: round, USB-C + holes go here')
def secplot(ax, k, plane):
    if plane == 'x':
        ax.contourf(lo[1] + np.arange(sil.shape[1]) * h, lo[2] + np.arange(sil.shape[2]) * h, sil[i0].T.astype(float), [.5, 1.5], colors=[SIL])
        o, nrm, ix = [0, 0, 0], [1, 0, 0], [1, 2]
    else:
        ax.contourf(lo[1] + np.arange(sil.shape[1]) * h, lo[0] + np.arange(sil.shape[0]) * h, sil[:, :, k0].astype(float), [.5, 1.5], colors=[SIL])
        o, nrm, ix = [0, 0, 17.5], [0, 0, 1], [1, 0]
    for t in v12:
        sct = t.section(plane_origin=o, plane_normal=nrm)
        for e in (sct.discrete if sct is not None else []): ax.plot(e[:, ix[0]], e[:, ix[1]], c='#777', ls='--', lw=1)
    sct = skull.section(plane_origin=o, plane_normal=nrm)
    for e in sct.discrete: ax.plot(e[:, ix[0]], e[:, ix[1]], c='k', lw=2)
    sct = plate.section(plane_origin=o, plane_normal=nrm)
    for e in (sct.discrete if sct is not None else []): ax.fill(e[:, ix[0]], e[:, ix[1]], c='#f4c9a8', ec='#a0522d', lw=.8)
    ax.set_xlim(-62, 0); ax.set_aspect('equal'); ax.grid(alpha=.2)
ax = fig.add_subplot(2, 3, 4); secplot(ax, 0, 'x'); ax.set_ylim(-4, 46); ax.set_title('side cut (black v13, dashed v12, pink = silicone)', fontsize=10)
ax.annotate('cranium is BIGGER than\nthe face: silicone wraps\nbehind it = the lock', (-36, 35), (-20, 3), fontsize=8, ha='center', arrowprops=dict(arrowstyle='-'))
ax = fig.add_subplot(2, 3, 5); secplot(ax, 0, 'z'); ax.set_ylim(-36, 36); ax.set_title('top cut', fontsize=10)
ax.annotate('face opening\n41.6 mm wide', (-52, 20.8), (-40, 8), fontsize=8, ha='center', arrowprops=dict(arrowstyle='-'))
ax.annotate('cranium\n53 mm wide', (-33, 26.6), (-25, -2), fontsize=8, ha='center', arrowprops=dict(arrowstyle='-'))
axt = fig.add_subplot(2, 3, 6); axt.axis('off')
axt.text(0, .95, "v12 vs v13\n\n"
 "v12: filled the pocket. The pocket barely widens\n"
 "behind the face (0.8 mm), so nothing hooks: it slid out.\n\n"
 "v13: a real cranium. Face end = the opening (seal).\n"
 "Behind it the skull swells to 53 x 30 mm,\n"
 "~3 mm per side BIGGER than the pocket. The silicone\n"
 "stretches over it and closes behind the forehead,\n"
 "like a hood on a head. Pressure would have to\n"
 "stretch the whole face open again to push it out.\n\n"
 "Trade-off: pulling it out to charge also needs\n"
 "that stretch (fingernail notch). Needs a real test.\n"
 "Silicone left outside it: sides ~6 mm, top ~3.5 mm.", fontsize=9.5, va='top', family='monospace')
plt.tight_layout(); plt.savefig('face-module-v13/skull-v13-shape.png', facecolor='white'); print('ok')
