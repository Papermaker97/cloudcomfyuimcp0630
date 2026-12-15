# Ppomo sign: one puffy 3D-printable letter per file, traced from the logo image.
# Written with help from Claude.
# Written with help from Claude.
import numpy as np, os, json, sys
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
import trimesh, manifold3d as mf

W_TOTAL = float(os.environ.get('SIGN_LETTERS_MM', '450'))   # width of the 5 letters together (mm)
BASE = 2.0      # flat edge height (mm)
DOME = 8.0      # extra height along the middle of each stroke (total 10 mm)
R = 20.0        # how far in from the edge the dome reaches full height (mm): rounder = bigger
NAMES = ['1_P_pink', '2_P_purple', '3_O_blue', '4_M_pink', '5_O_mint']

labels = np.load('labels.npy')
mask = labels > 0
# the two P counters are shaded in the render (not white), so they are drawn in by hand from the image
yy, xx = np.mgrid[:mask.shape[0], :mask.shape[1]]
for cx, cy, rx, ry in [(410, 967, 25, 38), (672, 970, 26, 35)]:
    mask &= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 > 1
# smooth the whole outline: drop nubs from clouds / stars, keep the shape
def sdf(m):
    return ndi.distance_transform_edt(m) - ndi.distance_transform_edt(~m)
mask = morphology.opening(mask, morphology.disk(38))
mask = morphology.closing(mask, morphology.disk(14))
mask = ndi.gaussian_filter(sdf(mask), 10) > 0
# give each pixel of the smoothed outline to a letter, with smooth seams between letters
soft = []
near = ndi.distance_transform_edt(labels == 0, return_indices=True)[1]
lab_full = labels[near[0], near[1]]                  # nearest letter everywhere
for i in range(1, 6):
    soft.append(ndi.gaussian_filter((lab_full == i).astype(float), 6))
own = np.argmax(np.stack(soft), 0) + 1
own[~mask] = 0


# --- v2 mesh: smooth outline polygon -> extrude -> refine -> lift every vertex to the dome height ---
DOME_R = 18.0   # the dome reaches about full height this far in from the edge (mm)
# which letters sit in front at each meeting line (from the logo): the back letter goes on under the front one,
# so at that line it stays tall (cut straight), and only the front letter rounds down there.
FRONT_OF = {1: [2], 3: [2], 4: [3, 5]}
xs = np.nonzero(mask)[1]
s = W_TOTAL / (xs.max() - xs.min() + 1)
x0all, y0all = xs.min(), np.nonzero(mask)[0].min()
pieces = {}
def biggest(m):
    l = measure.label(m); return l == (np.argmax(np.bincount(l.ravel())[1:]) + 1)
# each letter smoothed on its own; then a back letter is cut along the smooth outline of the letter in front of it
# (plus 0.25 mm clearance), so the cut side is one clean curve that the front letter's edge fits against.
smooth = {i: ndi.gaussian_filter(sdf(morphology.opening(own == i, morphology.disk(20))), 12) > 0 for i in range(1, 6)}
for i in range(1, 6): smooth[i] &= mask | (ndi.gaussian_filter(sdf(mask), 2) > -2)
gap = max(1, round(0.25 / s))
for i in [2, 5, 3, 1, 4]:            # fronts first
    m = smooth[i].copy()
    for j in FRONT_OF.get(i, []):
        m &= ~morphology.dilation(pieces[j], morphology.disk(gap))
    m = morphology.opening(m, morphology.disk(10))
    pieces[i] = biggest(m)
info = {'mm_per_px': s, 'letters': {}}
os.makedirs('out2', exist_ok=True)
scene = []
for i, name in enumerate(NAMES, 1):
    m = pieces[i]
    ys, xs_ = np.nonzero(m)
    pad = 12
    r0, r1, c0, c1 = ys.min() - pad, ys.max() + pad + 1, xs_.min() - pad, xs_.max() + pad + 1
    mm = m[r0:r1, c0:c1]
    sd = ndi.gaussian_filter(sdf(mm), 1.5) * s                         # outline, mm, + inside
    reach = mm.copy()
    for j in FRONT_OF.get(i, []):
        reach |= pieces[j][r0:r1, c0:c1]
    # distance for the dome: to the real outside edge (and own holes), not to a line where a front letter covers it
    d = ndi.distance_transform_edt(reach & ~(ndi.binary_fill_holes(mm) & ~mm)) * s
    # puffy like a balloon: every stroke is highest along its middle line. local half-width of the stroke =
    # the biggest edge distance nearby; height follows a circle across the stroke.
    half = ndi.maximum_filter(d, size=int(2 * 22 / s) | 1)
    half = ndi.gaussian_filter(half, 6.0 / s)
    t = np.clip(ndi.gaussian_filter(d, 1.2 / s) / np.maximum(half, 1e-3), 0, 1)
    h = BASE + DOME * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    h = ndi.gaussian_filter(h, 1.5 / s)
    # outline polygons (sub-pixel), in mm, y up
    cs_polys = []
    for c in measure.find_contours(sd, 0.0):
        p = np.c_[c[:, 1] * s, -c[:, 0] * s]
        if len(p) > 8: cs_polys.append(p[::2])
    cs = mf.CrossSection(cs_polys, mf.FillRule.EvenOdd).simplify(0.03)
    body3 = mf.Manifold.extrude(cs, 1.0).refine_to_length(0.7)
    hy, hx = h.shape
    def lift(v):
        v = np.array(v, dtype=float)
        col = np.clip(v[:, 0] / s, 0, hx - 1.001); row = np.clip(-v[:, 1] / s, 0, hy - 1.001)
        c0_, r0_ = np.floor(col).astype(int), np.floor(row).astype(int); fc, fr = col - c0_, row - r0_
        hv = (h[r0_, c0_] * (1 - fc) * (1 - fr) + h[r0_, c0_ + 1] * fc * (1 - fr)
              + h[r0_ + 1, c0_] * (1 - fc) * fr + h[r0_ + 1, c0_ + 1] * fc * fr)
        v[:, 2] = v[:, 2] * hv
        return v
    body3 = body3.warp_batch(lift)
    me = body3.to_mesh()
    mesh = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)
    off = mesh.bounds[0].copy(); off[2] = 0
    pos = [(c0 - x0all) * s + off[0], -(r0 - y0all) * s + off[1]]
    mesh.apply_translation(-off)
    mesh.export(f'out2/ppomo-letter-{name}.stl')
    e = mesh.edges_unique_length; ang = trimesh.triangles.angles(mesh.triangles).min(1)
    info['letters'][name] = {'size_mm': [round(float(x), 1) for x in mesh.extents], 'volume_cm3': round(mesh.volume / 1000, 1),
        'watertight': bool(mesh.is_watertight), 'winding_ok': bool(mesh.is_winding_consistent), 'triangles': len(mesh.faces),
        'edge_mm_min_max': [round(float(e.min()), 3), round(float(e.max()), 2)], 'slivers_lt5deg_pct': round(float((ang < np.radians(5)).mean() * 100), 2),
        'pos_mm': [round(float(p), 1) for p in pos]}
    sm = mesh.copy(); sm.apply_translation([pos[0], pos[1], 0]); scene.append(sm)
    print(name, info['letters'][name])
trimesh.util.concatenate(scene).export('out2/ppomo-sign-letters-assembled.stl')
json.dump(info, open('out2/info.json', 'w'), indent=1)
