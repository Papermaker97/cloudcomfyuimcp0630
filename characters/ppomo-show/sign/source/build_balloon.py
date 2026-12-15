# Ppomo sign v3: balloon letters built from clean round tubes (not traced), flat back, one STL per letter.
# Each stroke is a round tube along a centre line; strokes melt together with a smooth union; the
# height is squashed so the letter is thin; everything under z = 0 is cut off (flat back for the bed).
# Written with help from Claude.
import numpy as np, os, json
from scipy.spatial import cKDTree
from skimage import measure
import trimesh, fast_simplification

SIGN_W = float(os.environ.get('SIGN_LETTERS_MM', '450'))   # the 5 letters side by side, mm
THICK = float(os.environ.get('LETTER_THICK_MM', '10'))     # height of the thickest part, mm
VOX = 0.35                                                 # grid step, mm
K = 7.0                                                    # how softly strokes melt together, mm

def line(a, b, n=None):
    a, b = np.array(a, float), np.array(b, float)
    n = n or max(2, int(np.linalg.norm(b - a) / 0.4))
    return a + (b - a) * np.linspace(0, 1, n)[:, None]
def ellipse(c, rx, ry, a0=0, a1=2 * np.pi):
    t = np.linspace(a0, a1, int(max(rx, ry) * abs(a1 - a0) / 0.4))
    return np.c_[c[0] + rx * np.cos(t), c[1] + ry * np.sin(t)]
def stroke(pts, r):            # r: number or array per point
    return (np.asarray(pts, float), np.broadcast_to(np.asarray(r, float), (len(pts),)).copy())
def taper(n, r0, r1):
    return np.linspace(r0, r1, n)

# letter designs, mm, y up, roughly 130 tall. Fat round strokes, small counters, bulb feet (like the logo).
def letter_P():
    stem = line((-22, -46), (-22, 30)); bowl = ellipse((6, 26), 27, 29)
    return [stroke(stem, taper(len(stem), 23, 19)), stroke(bowl, 19.5), stroke([(-22, -48)], 24)]
def letter_O():
    return [stroke(ellipse((0, 0), 33, 39), 20.5)]
def letter_M():
    l = line((-40, -46), (-34, 34)); r = line((40, -46), (34, 34))
    v1 = line((-34, 34), (0, -16)); v2 = line((0, -16), (34, 34))
    return [stroke(l, taper(len(l), 20, 18)), stroke(r, taper(len(r), 20, 18)),
            stroke(v1, taper(len(v1), 18, 15)), stroke(v2, taper(len(v2), 15, 18)), stroke([(-34, 37)], 21), stroke([(34, 37)], 21),
            stroke([(-40, -49)], 22), stroke([(40, -49)], 22)]
LETTERS = [('1_P', letter_P, -6), ('2_P', letter_P, -4), ('3_O', letter_O, 3), ('4_M', letter_M, -2), ('5_O', letter_O, 5)]

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def build(strokes, rot_deg):
    th = np.radians(rot_deg); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    strokes = [(p @ R.T, r) for p, r in strokes]
    allp = np.vstack([p for p, _ in strokes]); rmax = max(r.max() for _, r in strokes)
    lo = allp.min(0) - rmax - 3; hi = allp.max(0) + rmax + 3
    zs_scale = THICK / rmax                                       # squash: the fattest tube is THICK high
    xs = np.arange(lo[0], hi[0], VOX); ys = np.arange(lo[1], hi[1], VOX); zs = np.arange(-2.5 * VOX, THICK + 6 * VOX, VOX)   # z = 0 falls between samples (a clean flat back)
    X, Y = np.meshgrid(xs, ys, indexing='ij'); P2 = np.c_[X.ravel(), Y.ravel()]
    F = None
    for p, r in strokes:
        d2, idx = cKDTree(p).query(P2)
        # distance to a tube of radius r at the nearest centre point, in 3D: sqrt(d2^2 + (z/scale)^2) - r
        d2 = d2.reshape(X.shape)[..., None]; rr = r[idx].reshape(X.shape)[..., None]
        Z = zs[None, None, :] / zs_scale
        f = np.sqrt(d2 ** 2 + Z ** 2) - rr
        F = f if F is None else smin(F, f, K)
    F = np.maximum(F, -zs[None, None, :])                        # flat back at z = 0
    v, faces, _, _ = measure.marching_cubes(F, 0.0, spacing=(VOX, VOX, VOX))
    v = v + np.array([lo[0], lo[1], zs[0]])
    m = trimesh.Trimesh(v, faces, process=False)   # merging near vertices here breaks the surface
    if m.volume < 0: m.invert()
    trimesh.smoothing.filter_taubin(m, iterations=10)
    v2, f2 = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=0.6)
    m = trimesh.Trimesh(v2, f2, process=False)
    if m.volume < 0: m.invert()
    return m

meshes = [(n, build(fn(), rot)) for n, fn, rot in LETTERS]
# lay them out left to right, touching with a 2 mm gap, then scale the whole row to SIGN_W
GAP = 2.0
x = 0; placed = []
for n, m in meshes:
    m.apply_translation([x - m.bounds[0][0], 0, -m.bounds[0][2]]); placed.append((n, m)); x = m.bounds[1][0] + GAP
scale = SIGN_W / (x - GAP)
info = {'scale': scale, 'letters': {}}
scene = []
for n, m in placed:
    m.apply_scale([scale, scale, 1.0])   # keep the thickness
    scene.append(m.copy())
    pos = m.bounds[0].copy()
    loc = m.copy(); loc.apply_translation([-pos[0], -pos[1], 0])
    loc.export(f'out3/ppomo-letter-{n}.stl')
    ang = trimesh.triangles.angles(loc.triangles).min(1)
    info['letters'][n] = {'size_mm': [round(float(e), 1) for e in loc.extents], 'volume_cm3': round(loc.volume / 1000, 1),
        'watertight': bool(loc.is_watertight), 'winding_ok': bool(loc.is_winding_consistent), 'triangles': len(loc.faces),
        'slivers_lt5deg_pct': round(float((ang < np.radians(5)).mean() * 100), 2), 'pos_mm': [round(float(p), 1) for p in pos[:2]]}
    print(n, info['letters'][n])
trimesh.util.concatenate(scene).export('out3/ppomo-sign-letters-assembled.stl')
json.dump(info, open('out3/info.json', 'w'), indent=1)
