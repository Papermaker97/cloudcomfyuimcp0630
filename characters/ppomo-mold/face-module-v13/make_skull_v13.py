"""
Ppomo skull v13 (concept geometry for the image): grommet-style lock + drawer tray.
  face plate v5.1 (outer flange) | GROOVE (holds the silicone face lip) | inner jaw (forehead bulge) | cranium | round back
  back lid + tray in one part: USB-C window and the XIAO slot on the same part.
Written for the Ppomo project with help from Claude.
"""
import sys, os; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
import numpy as np, trimesh
from scipy.interpolate import PchipInterpolator as P
from manifold3d import Manifold, Mesh
LIP = float(os.environ.get('LIP', 4.5))          # silicone face lip thickness (front to back): MEASURE
Y0 = -51.6                                       # back of the face plate (skull front wall)
YG = Y0 + LIP - 0.5                              # groove end: 0.5 mm narrower than the lip (squeeze = seal)
WALL, SPLIT = 1.6, -21.0
# opening (from the cast core): half width 20.8, top 28.6, bottom 6.2. groove floor = opening + 0.3 (seal)
Ys = [Y0 - 7.0, Y0, YG - 0.2, YG + 0.9, YG + 3.5, -38.0, -32.0, -26.0, -20.0, -15.0, -11.5, -9.5, -8.6]
A  = [21.1, 21.1, 21.1, 25.3, 26.0, 26.6, 26.6, 25.8, 22.8, 18.0, 12.5, 8.0, 0.5]   # side jaw +4.5
T  = [28.9, 28.9, 28.9, 30.8, 31.8, 33.4, 34.4, 34.6, 33.2, 30.6, 27.6, 25.2, 20.5]
B  = [5.9, 5.9, 5.9, 5.2, 5.1, 5.0, 5.0, 5.4, 6.8, 8.6, 10.6, 12.6, 16.0]
fa, ft, fb = P(Ys, A), P(Ys, T), P(Ys, B)
E_ = 2.4
def loft(off=0.0, y0=Ys[0], y1=Ys[-1], n=150, m=120):
    ys = np.linspace(y0, y1, n); th = np.linspace(0, 2 * np.pi, m, endpoint=False)
    c, s = np.cos(th), np.sin(th); sx = np.sign(c) * np.abs(c) ** (2 / E_); sz = np.sign(s) * np.abs(s) ** (2 / E_)
    V = []
    for y in ys:
        a = max(fa(y) - off, 0.3); t, b = ft(y) - off, fb(y) + off
        if t - b < 0.6: zc = (t + b) / 2; t, b = zc + .3, zc - .3
        V.append(np.c_[a * sx, np.full(m, y), (t + b) / 2 + (t - b) / 2 * sz])
    V = np.array(V); F = []
    for i in range(n - 1):
        for j in range(m):
            a0, a1, b0, b1 = i * m + j, i * m + (j + 1) % m, (i + 1) * m + j, (i + 1) * m + (j + 1) % m
            F += [[a0, b0, a1], [a1, b0, b1]]
    v = np.vstack([V.reshape(-1, 3), V[0].mean(0), V[-1].mean(0)]); c0, c1 = len(v) - 2, len(v) - 1
    F += [[c0, (j + 1) % m, j] for j in range(m)] + [[c1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m] for j in range(m)]
    t = trimesh.Trimesh(v, np.array(F), process=True); t.fix_normals()
    return Manifold(Mesh(vert_properties=t.vertices.astype(np.float32), tri_verts=t.faces.astype(np.uint32)))
def bx(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
# the front follows the v5.1 face plate's curved back (glue fit), front wall 2.4 behind it
_pl = trimesh.load(os.path.join(HERE, 'face-module-v5', '_plate-v5.1-body-frame.stl'))
PLM = Manifold(Mesh(vert_properties=_pl.vertices.astype(np.float32), tri_verts=_pl.faces.astype(np.uint32)))
def sweep_fwd(m, back=0.0):
    r = Manifold()
    for k in range(6): r += m.translate([0, back - 2.0 * k, 0])
    return r + bx(-40, 40, -80, -56.5 + back, -10, 50)
outer = loft() - sweep_fwd(PLM)
inner = loft(WALL, Ys[0], -9.5 - WALL) - sweep_fwd(PLM, 2.4)
shell = outer - inner
cup = shell ^ bx(-40, 40, -60, SPLIT, -10, 50)
# BMP280 cradle on the cup floor: 2 side walls + 2 pads (the board sits on them; wires go out the back)
bmp_cr = (bx(-14.6, -13.0, -46.5, -30.0, 0, 12.0) + bx(13.0, 14.6, -46.5, -30.0, 0, 12.0) +
          bx(-11.0, -7.0, -44.0, -32.0, 0, 9.5) + bx(7.0, 11.0, -44.0, -32.0, 0, 9.5))
cup = cup + (bmp_cr ^ outer)
lid = shell ^ bx(-40, 40, SPLIT, 0, -10, 50)
# joint: the lid's skirt slides 4 mm into the cup; two snap tabs (left/right) click into windows in the cup wall
SK0 = SPLIT - 4.0
skirt = (loft(WALL + 0.15, SK0 - 1, SPLIT + 1) - loft(WALL + 1.55, SK0 - 2, SPLIT + 2)) ^ bx(-40, 40, SK0, SPLIT + 0.5, -10, 50)
ZJ = float((ft(SPLIT - 2) + fb(SPLIT - 2)) / 2)                               # mid height of the side wall
for sx in (-1, 1):
    skirt -= bx(-40, 40, SK0 - 1, SPLIT - 1.0, ZJ + 3.0, ZJ + 3.8) ^ bx(*sorted((sx * 12, sx * 40)), -60, 0, -10, 50)   # slit above
    skirt -= bx(-40, 40, SK0 - 1, SPLIT - 1.0, ZJ - 3.8, ZJ - 3.0) ^ bx(*sorted((sx * 12, sx * 40)), -60, 0, -10, 50)   # slit below
lid = lid + skirt + ((loft(WALL - 0.3, SPLIT - 1, SPLIT + 2) - loft(WALL + 1.55, SPLIT - 2, SPLIT + 3)) ^ bx(-40, 40, SPLIT, SPLIT + 0.8, -10, 50))
xin = lambda y: float(fa(y)) - WALL - 0.15                                    # skirt outside, at the side
for sx in (-1, 1):
    # hook: ramp on the leading (face) side, steep catch on the back side; sits inside the cup window
    xo = xin(SK0 + 1.0)
    base = bx(*sorted((sx * (xo - 0.6), sx * (xo + 0.01))), SK0 + 0.3, SK0 + 1.7, ZJ - 2.6, ZJ + 2.6)
    tip = bx(*sorted((sx * (xo - 0.6), sx * (xo + 0.7))), SK0 + 1.4, SK0 + 1.7, ZJ - 2.6, ZJ + 2.6)
    lid = lid + Manifold.hull(base + tip)
cup_windows = Manifold()
for sx in (-1, 1):
    cup_windows += bx(*sorted((sx * 15, sx * 35)), SK0 + 0.1, SK0 + 2.0, ZJ - 3.0, ZJ + 3.0)
# parts (body frame, from the v5/v10 layout)
XIAO = (-8.9, 8.9, -32.5, -11.5, 14.7, 15.9); SOCK = (-4.47, 4.47, -12.6, -9.0, 15.9, 19.2)
BATT = (-15.5, 15.5, -38.75, -21.25, 19.5, 23.8); BMP = (-12.8, 12.8, -46.0, -28.2, 9.5, 14.1)
# tray (hangs from the lid; touches the XIAO only at its short ends: long edges = solder pins stay free)
#   spine above the board -> front wall (stops the board going forward when the plug goes in) + lip over its top
#   battery rides on the spine, held by a ring; a cross bar above the USB socket ties the spine to the lid
tray = bx(-3.0, 3.0, -24.0, -12.4, 17.4, 19.35)                             # spine above the board (top parts end ~17.1)
# front stop = a flexible finger: lift it with a nail, slide the XIAO straight back until its socket sits in the
# window, let go: the hook drops in front of the board's front edge. Pushing the plug in loads the finger along its length.
tray += bx(-3.0, 3.0, -33.6, -23.5, 17.4, 18.4)                              # finger, 1 mm thick, 10 mm long
tray += bx(-3.0, 3.0, -33.6, -32.6, 15.2, 17.5)                              # hook (0.7 mm below the board top)
tray += bx(-17.2, 17.2, -30.0, -26.0, 17.4, 25.2) - bx(*BATT)                # battery ring (its back end stays free for the leads)
tray += bx(-22.0, 22.0, -13.6, -11.0, 19.3, 21.0)                           # cross bar into the lid wall
tray = tray ^ outer
win = bx(-4.6, 4.6, -12.8, -8.0, 15.75, 19.35)   # socket 8.94 x 3.26: ~0.13 mm all round
lid = (lid + tray) - win
cup = cup - cup_windows
# outside: a pocket around the USB window so the cable plug's overmold seats fully (socket face at y -9.0)
lid -= bx(-6.9, 6.9, -9.0, -4.0, 17.55 - 3.9, 17.55 + 3.9)
for x in (-7.5, 7.5): lid -= bx(x - 0.9, x + 0.9, -12, -8, 22.0, 23.8)      # breathing holes
def tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))
out = os.path.join(HERE, 'face-module-v13')
for n, m in (('cup', cup), ('lid-tray', lid)): tm(m).export(os.path.join(out, f'_v13-{n}-body-frame.stl'))
parts = {'XIAO': XIAO, 'USB-C': SOCK, 'battery': BATT, 'BMP280': BMP}
# checks
inside = inner
for n, b in parts.items():
    p = bx(*b); print(f"{n:8s} outside the inside {(p - inside).volume():6.2f} mm3 | hits cup {(p ^ cup).volume():5.2f} | hits lid/tray {(p ^ lid).volume():5.2f}")
sweep = lambda b: bx(b[0], b[1], b[2], 0, b[4], b[5])
trayenv = bx(-17.2, 17.2, -40.0, -21.0, 14.25, 25.2)
print("drawer (tray + XIAO + battery) slides in from the back: hits cup", round((trayenv ^ cup).volume(), 2))
# wires: 1.8 mm bundles as chains of small boxes; must miss cup, lid/tray and the parts they do not end on
def wire(pts, d=1.8):
    w = Manifold()
    for p0, p1 in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 12):
            c = np.array(p0) * (1 - t) + np.array(p1) * t; w += bx(c[0]-d/2, c[0]+d/2, c[1]-d/2, c[1]+d/2, c[2]-d/2, c[2]+d/2)
    return w
WIRES = {
 'BMP280 -> XIAO pins (I2C, 4 wires)': [(10.0, -28.0, 12.0), (12.5, -25.0, 13.5), (12.5, -20.0, 15.3), (9.6, -18.0, 15.3)],
 'battery -> XIAO BAT pads': [(10.0, -20.2, 21.6), (11.0, -18.5, 18.5), (11.0, -16.5, 13.6), (6.0, -15.8, 13.6)],
}
for n, pts in WIRES.items():
    w = wire(pts); hits = {k: round((w ^ bx(*b)).volume(), 2) for k, b in parts.items()}
    print(f"wire {n}: hits cup {(w ^ cup).volume():.2f} lid/tray {(w ^ lid).volume():.2f} outside {(w - inside).volume():.2f} parts {hits}")
print(f"groove y {Y0:.1f}..{YG:.1f} ({YG-Y0:.1f} mm for a {LIP} mm lip); inner jaw +{fa(YG+0.9)-20.8:.1f} side, +{ft(YG+0.9)-28.6:.1f} top")
# XIAO install path: straight back from 3 mm forward, with the finger lifted
FINGER = bx(-3.0, 3.0, -33.7, -23.5, 15.1, 18.5)
xiao_all = bx(*XIAO) + bx(*SOCK) + bx(-7, 7, -30, -13, 15.9, 17.1)
path = [round((xiao_all.translate([0, -d, 0]) ^ (lid - FINGER)).volume(), 2) for d in np.arange(0, 3.01, 0.25)]
print("XIAO slides straight in (finger lifted), hits per step:", max(path), "| finger down, final pose hits:", round((xiao_all ^ lid).volume(), 2))
print("lid skirt vs cup (want 0):", round((lid ^ cup).volume(), 2))
print("pieces: cup", len(cup.decompose()), "lid+tray", [round(q.volume()) for q in lid.decompose()])
print("cup", round(cup.volume()/1000, 2), "cm3 plastic; lid+tray", round(lid.volume()/1000, 2), "cm3; free inside", round(inner.volume()/1000, 1), "cm3")

# ---- face plate vs cup, silicone left outside the skull, print files ----
import make_hollow_mold as hm
pl = trimesh.load(os.path.join(HERE, 'face-module-v5', '_plate-v5.1-body-frame.stl'))
plm = Manifold(Mesh(vert_properties=pl.vertices.astype(np.float32), tri_verts=pl.faces.astype(np.uint32)))
print("face plate vs cup overlap:", round((plm ^ cup).volume(), 2), "mm3")
print("  after:", round((plm ^ cup).volume(), 2), "mm3; cup pieces", len(cup.decompose()))
for y in (-51.4, -51.0, -50.5, -50.0):
    sl = cup.slice(y) if False else None
tm(cup).export(os.path.join(out, '_v13-cup-body-frame.stl'))
# thinnest cup front wall left after the fit: sample along the axis
mn = min(((cup ^ bx(x - .2, x + .2, -60, -40, z - .2, z + .2)).volume() / 0.16) for x in np.arange(-18, 18.1, 3) for z in np.arange(8, 27.1, 3))
print(f"  thinnest front wall after the fit (sampled): {mn:.2f} mm")
mk = hm.masks(); hh = hm.h; lo = mk['lo']
k0 = int(round((17.5 - lo[2]) / hh)); i0 = int(round(-lo[0] / hh)); xs = lo[0] + np.arange(mk['body'].shape[0]) * hh; zs = lo[2] + np.arange(mk['body'].shape[2]) * hh
for y in (-47, -44, -40, -34, -28):
    j = int(round((y - lo[1]) / hh))
    print(f"  y {y}: silicone left at side {xs[mk['body'][:, j, k0] & (xs > 0)].max() - fa(y):.1f} mm, top {zs[mk['body'][i0, j]].max() - ft(y):.1f} mm")
R = trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])            # y -> z
c = tm(cup); c.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])); c.apply_translation([0, 0, -c.bounds[0][2]])
c.export(os.path.join(out, 'skull-v13-cup.stl'))                             # open back edge down (flat), face up
l = tm(lid); l = trimesh.Trimesh(l.vertices, l.faces, process=True, validate=True); l.apply_transform(R); l.apply_translation([0, 0, -l.bounds[0][2]])
l.export(os.path.join(out, 'skull-v13-lid-tray.stl'))                        # tray end down
print("print: cup", c.extents.round(1), c.is_watertight, "| lid", l.extents.round(1), l.is_watertight)
