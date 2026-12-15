# Ppomo sign: one puffy 3D-printable letter per file, traced from the logo image.
# Written with help from Claude.
import numpy as np, os, json, sys
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
import trimesh, fast_simplification

W_TOTAL = float(os.environ.get('SIGN_LETTERS_MM', '450'))   # width of the 5 letters together (mm)
BASE = 3.0      # flat edge height (mm)
DOME = 7.0      # extra height at the thickest part (total 10 mm)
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

xs = np.nonzero(mask)[1]
s = W_TOTAL / (xs.max() - xs.min() + 1)              # mm per pixel
x0all, y0all = xs.min(), np.nonzero(mask)[0].min()
info = {'mm_per_px': s, 'letters': {}}
os.makedirs('out', exist_ok=True)
scene = []
for i, name in enumerate(NAMES, 1):
    m = own == i
    m = morphology.opening(m, morphology.disk(20))   # no thin slivers / spikes where letters meet
    m = measure.label(m); m = m == (np.argmax(np.bincount(m.ravel())[1:]) + 1)   # biggest piece only
    ys, xs_ = np.nonzero(m)
    pad = 6
    r0, r1, c0, c1 = ys.min() - pad, ys.max() + pad + 1, xs_.min() - pad, xs_.max() + pad + 1
    mm = m[r0:r1, c0:c1]
    sd = ndi.gaussian_filter(sdf(mm), 1.0) * s                         # mm, + inside
    d = np.clip(sd / R, 0, 1)
    h = BASE + DOME * np.sqrt(1 - (1 - d) ** 2)
    dz = 0.25
    zs = np.arange(-2 * dz, BASE + DOME + 3 * dz, dz)
    F = np.minimum(np.minimum(sd[..., None], h[..., None] - zs[None, None, :]), zs[None, None, :])
    verts, faces, _, _ = measure.marching_cubes(F, 0.0, spacing=(s, s, dz))
    # (row, col, z) -> (x, y, z): x = col, y = -row, so the dome side reads PPOMO from the front
    v = np.c_[verts[:, 1], -verts[:, 0], verts[:, 2] + zs[0]]
    faces = faces[:, ::-1]   # keep outward normals after the axis swap
    v2, f2 = fast_simplification.simplify(v.astype(np.float32), faces.astype(np.int32), target_reduction=0.75)
    mesh = trimesh.Trimesh(v2, f2, process=True)
    trimesh.repair.fix_normals(mesh)
    off = mesh.bounds[0].copy(); off[2] = 0
    pos = [(c0 - x0all) * s + off[0], -(r0 - y0all) * s + off[1]]   # where this letter sits in the sign
    mesh.apply_translation(-off)
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
    mesh.export(f'out/ppomo-letter-{name}.stl')
    ext = mesh.extents
    info['letters'][name] = {'size_mm': [round(e, 1) for e in ext], 'volume_cm3': round(mesh.volume / 1000, 1),
                             'watertight': bool(mesh.is_watertight), 'triangles': len(mesh.faces), 'pos_mm': [round(p, 1) for p in pos]}
    sm = mesh.copy(); sm.apply_translation([pos[0], pos[1], 0]); scene.append(sm)
    print(name, info['letters'][name])
trimesh.util.concatenate(scene).export('out/ppomo-sign-letters-assembled.stl')
json.dump(info, open('out/info.json', 'w'), indent=1)
