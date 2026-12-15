# Ppomo sign v6: v5 balloon letters hollowed like a mask: open back, even wall (WALL_MM), print with tree supports.
# Written with help from Claude.
import numpy as np, os, json
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
from skimage.color import rgb2hsv
import trimesh, manifold3d as mf

SIGN_W = float(os.environ.get('SIGN_LETTERS_MM', '450'))   # the 5 letters together, mm
WALL = float(os.environ.get("WALL_MM", "2.0"))
BASE = 1.0; CAP = float(os.environ.get("PUFF_MM", "20"))   # balloon: round cross-section, rise = local half-width, capped (mm)
UP = 6
NAMES = ['1_P_pink', '2_P_purple', '3_O_blue', '4_M_pink', '5_O_mint']
FRONT_OF = {1: [2], 3: [2], 4: [3], 5: [4]}                # who covers whom in the logo (the back one goes under)

im = Image.open('src/logo2.png').convert('RGBA'); W, H = im.size
a = np.asarray(im.resize((W * UP, H * UP), Image.BICUBIC)).astype(float) / 255
rgb, al = a[..., :3], a[..., 3]; sat = rgb2hsv(rgb)[..., 1]
dark = morphology.closing((rgb.max(-1) < 0.42) & (al > 0.5), morphology.disk(2))
free = ~dark & (al > 0.5)
lab = measure.label(free, connectivity=1)
regs = sorted([r for r in measure.regionprops(lab, intensity_image=sat) if r.area > 150000 * UP * UP / 36 and r.intensity_mean > 0.2],
              key=lambda r: r.centroid[1])
assert len(regs) == 5, len(regs)
OUTLINE = 2.25 * UP          # half the outline width (px): pieces reach the middle of the drawn line
def edt(m): return ndi.distance_transform_edt(m)
letters = np.zeros(lab.shape, int)
for i, r in enumerate(regs, 1):
    own = lab == r.label
    filled = ndi.binary_fill_holes(own | (dark & (edt(~own) <= OUTLINE * 2.2)))
    counters = filled & free & ~own                                  # white areas closed in by the letter: P / O holes
    m = (filled & ~counters & (edt(~own) <= OUTLINE)) | own          # the letter + half its outline
    m &= ~(edt(~counters) <= OUTLINE) if counters.any() else True    # hole edge = middle of the inner line
    letters[m & (letters == 0)] = i
# clouds drawn over the bottom of the first P and the last O leave bites: there (only there) the letter goes on
# under the cloud, filled in with a round brush. Boxes in logo pixels (640 x 259 image).
BITES = {1: (40, 168, 112, 225), 5: (505, 160, 600, 225)}
from skimage.morphology import convex_hull_image
def boxmask(bx0, by0, bx1, by1):
    m = np.zeros(letters.shape, bool); m[by0 * UP:by1 * UP, bx0 * UP:bx1 * UP] = True; return m
for i, bx in BITES.items():
    box = boxmask(*bx)
    m = letters == i
    letters[convex_hull_image(m & box) & box & (letters == 0)] = i       # fill the bites up to the outer edge
    m = letters == i
    rounded = ndi.gaussian_filter(edt(m) - edt(~m), 7 * UP) > 0           # then round that part of the outline
    near = edt(~box) <= 8 * UP
    m2 = (m & ~near) | (rounded & near & ((letters == 0) | m))
    l = measure.label(m2); m2 = l == (np.argmax(np.bincount(l.ravel())[1:]) + 1)   # no loose slivers
    letters[(letters == i) & ~m2] = 0
    letters[m2 & (letters == 0)] = i
np.save('letters4.npy', letters)
pal = np.array([[255,255,255],[255,60,140],[160,110,240],[60,150,240],[240,120,210],[90,220,200]], np.uint8)
Image.fromarray(pal[letters]).resize((W * 2, H * 2)).save('letters4.png')

xs = np.nonzero(letters)[1]; s = SIGN_W / (xs.max() - xs.min() + 1)    # mm per (upsampled) px
x0all, y0all = xs.min(), np.nonzero(letters)[0].min()
def sdf(m): return edt(m) - edt(~m)
pieces = {i: letters == i for i in range(1, 6)}
os.makedirs('out6', exist_ok=True)
info = {'mm_per_px': s, 'letters': {}}; scene = []
for i, name in enumerate(NAMES, 1):
    m = pieces[i]; ys, xs_ = np.nonzero(m); pad = 40
    r0, r1, c0, c1 = ys.min() - pad, ys.max() + pad + 1, xs_.min() - pad, xs_.max() + pad + 1
    mm = m[r0:r1, c0:c1]
    sd = ndi.gaussian_filter(sdf(mm), 2.0) * s
    reach = mm.copy()
    for j in FRONT_OF.get(i, []): reach |= pieces[j][r0:r1, c0:c1]
    holes = ndi.binary_fill_holes(mm) & ~mm
    d = edt(reach & ~holes) * s
    half = ndi.gaussian_filter(ndi.maximum_filter(d, size=int(2 * 22 / s) | 1), 6.0 / s)
    t = np.clip(ndi.gaussian_filter(d, 1.2 / s) / np.maximum(half, 1e-3), 0, 1)
    dd = np.minimum(ndi.gaussian_filter(d, 1.2 / s), half); print(name, "half-width mm p50/p95", np.percentile(half[mm], [50, 95]).round(1))
    rise = ndi.gaussian_filter(np.minimum(half, CAP), 4.0 / s); tt = dd / np.maximum(half, 1e-3)
    h = ndi.gaussian_filter(BASE + rise * np.sqrt(np.clip(1 - (1 - tt) ** 2, 0, 1)), 1.0 / s)
    polys = [np.c_[c[:, 1] * s, -c[:, 0] * s][::3] for c in measure.find_contours(sd, 0.0) if len(c) > 30]
    cs = mf.CrossSection(polys, mf.FillRule.EvenOdd).simplify(0.03)
    body = mf.Manifold.extrude(cs, 1.0).refine_to_length(0.7)
    hy, hx = h.shape
    def lift(v):
        v = np.array(v, dtype=float)
        col = np.clip(v[:, 0] / s, 0, hx - 1.001); row = np.clip(-v[:, 1] / s, 0, hy - 1.001)
        cc, rr = np.floor(col).astype(int), np.floor(row).astype(int); fc, fr = col - cc, row - rr
        hv = h[rr, cc] * (1 - fc) * (1 - fr) + h[rr, cc + 1] * fc * (1 - fr) + h[rr + 1, cc] * (1 - fc) * fr + h[rr + 1, cc + 1] * fc * fr
        v[:, 2] *= hv; return v
    outer = body.warp_batch(lift)
    # inner surface = outer surface pushed in by WALL (ball erosion of the height field); open at the back
    R = int(np.ceil(WALL / s)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; rr = np.hypot(yy, xx) * s
    ball = np.where(rr <= WALL, np.sqrt(np.clip(WALL ** 2 - rr ** 2, 0, None)), -1e3)
    hm = np.where(sd > 0, h, -50.0)
    hin = ndi.grey_erosion(hm, structure=ball, mode='constant', cval=-50.0)
    hin = ndi.gaussian_filter(np.maximum(hin, -2.0), 0.8 / s)
    sdi = ndi.gaussian_filter(sdf(hin > 0.4), 2.0) * s
    ipolys = [np.c_[c[:, 1] * s, -c[:, 0] * s][::3] for c in measure.find_contours(sdi, 0.0) if len(c) > 30]
    ics = mf.CrossSection(ipolys, mf.FillRule.EvenOdd).simplify(0.03)
    def ilift(v):
        v = np.array(v, dtype=float)
        col = np.clip(v[:, 0] / s, 0, hx - 1.001); row = np.clip(-v[:, 1] / s, 0, hy - 1.001)
        cc, rr_ = np.floor(col).astype(int), np.floor(row).astype(int); fc, fr = col - cc, row - rr_
        hv = hin[rr_, cc] * (1 - fc) * (1 - fr) + hin[rr_, cc + 1] * fc * (1 - fr) + hin[rr_ + 1, cc] * (1 - fc) * fr + hin[rr_ + 1, cc + 1] * fc * fr
        v[:, 2] = -1.0 + v[:, 2] * (np.maximum(hv, 0.4) + 1.0); return v
    inner = mf.Manifold.extrude(ics, 1.0).refine_to_length(0.7).warp_batch(ilift)
    me = (outer - inner).to_mesh()
    mesh = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    off = mesh.bounds[0].copy(); off[2] = 0
    pos = [(c0 - x0all) * s + off[0], -(r0 - y0all) * s + off[1]]
    mesh.apply_translation(-off); mesh.export(f'out6/ppomo-letter-{name}.stl')
    ang = trimesh.triangles.angles(mesh.triangles).min(1)
    info['letters'][name] = {'size_mm': [round(float(e), 1) for e in mesh.extents], 'volume_cm3': round(mesh.volume / 1000, 1),
        'watertight': bool(mesh.is_watertight), 'winding_ok': bool(mesh.is_winding_consistent), 'triangles': len(mesh.faces),
        'slivers_lt5deg_pct': round(float((ang < np.radians(5)).mean() * 100), 2), 'holes': int(measure.label(holes).max()), 'wall_mm': WALL, 'solid_volume_cm3': round(outer.volume() / 1000, 1),
        'pos_mm': [round(float(p), 1) for p in pos]}
    sm = mesh.copy(); sm.apply_translation([pos[0], pos[1], 0]); scene.append(sm)
    print(name, info['letters'][name])
trimesh.util.concatenate(scene).export('out6/ppomo-sign-letters-assembled.stl')
json.dump(info, open('out6/info.json', 'w'), indent=1)
