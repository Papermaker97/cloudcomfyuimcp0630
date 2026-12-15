# Ppomo sign v8: v7 + cavity roof capped at 50 deg so the inside prints with NO support (outside unchanged).
# (was v7:) v6 (mask-style hollow, same outline) with a smooth inflation surface:
# height = sqrt of a Poisson solution (no creases along the stroke middles), soft-capped.
# Written with help from Claude.
import numpy as np, os, json
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
from skimage.color import rgb2hsv
import trimesh, manifold3d as mf
import scipy.sparse as sp, scipy.sparse.linalg as spl
import pymeshlab

def prism(cs, L=0.5):
    """Flat 1 mm prism of a cross-section, remeshed to even ~L mm triangles (no sliver fans) before the height warp."""
    m = mf.Manifold.extrude(cs, 1.0).to_mesh()
    ms = pymeshlab.MeshSet(); ms.add_mesh(pymeshlab.Mesh(np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(np.int32)))
    ms.meshing_isotropic_explicit_remeshing(targetlen=pymeshlab.PureValue(L), featuredeg=30, iterations=6)
    o = ms.current_mesh()
    return mf.Manifold(mf.Mesh(vert_properties=o.vertex_matrix().astype(np.float32), tri_verts=o.face_matrix().astype(np.uint32)))

def inflate(D, ds):
    """-lap u = 2 inside D, u = 0 outside -> sqrt(u) is a round (circle) cross-section for a strip."""
    idx = -np.ones(D.shape, int); n = int(D.sum()); idx[D] = np.arange(n)
    r, c = np.nonzero(D); rows = [np.arange(n)]; cols = [np.arange(n)]; vals = [np.full(n, 4.0)]
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc; ok = (rr >= 0) & (rr < D.shape[0]) & (cc >= 0) & (cc < D.shape[1])
        ok[ok] = D[rr[ok], cc[ok]]; rows.append(idx[r[ok], c[ok]]); cols.append(idx[rr[ok], cc[ok]]); vals.append(-np.ones(ok.sum()))
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    u = np.zeros(D.shape); u[D] = spl.spsolve(A.tocsc(), np.full(n, 2.0 * ds * ds)); return u

SIGN_W = float(os.environ.get('SIGN_LETTERS_MM', '450'))   # the 5 letters together, mm
WALL = float(os.environ.get("WALL_MM", "2.0"))
BASE = 1.0; CAP = float(os.environ.get("PUFF_MM", "23"))   # balloon: round cross-section, rise = local half-width, capped (mm)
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
os.makedirs('out8', exist_ok=True)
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
    F = 2; Hc, Wc = (d.shape[0] // F) * F, (d.shape[1] // F) * F
    Dfull = ndi.binary_dilation(reach & ~holes, iterations=3) & ~ndi.binary_erosion(holes, iterations=3)   # ~0.4 mm past the outline: no zero-height dents at the edge
    Dc = Dfull[:Hc, :Wc].reshape(Hc // F, F, Wc // F, F).mean((1, 3)) > 0.5
    uc = inflate(Dc, s * F)
    u = np.zeros(d.shape); u[:Hc, :Wc] = ndi.zoom(uc, F, order=1)[:Hc, :Wc]
    r0_ = np.sqrt(np.clip(u, 0, None)) * Dfull
    r0_ = ndi.gaussian_filter(r0_, 0.6 / s)
    hs = r0_ / (1 + (r0_ / CAP) ** 4) ** 0.25          # soft cap: thin strokes stay round, fat junctions don't tower
    h = BASE + hs
    print(name, "rise mm max/p95", round(float(hs[mm].max()), 1), round(float(np.percentile(hs[mm], 95)), 1))
    polys = [np.c_[c[:, 1] * s, -c[:, 0] * s][::3] for c in measure.find_contours(sd, 0.0) if len(c) > 30]
    cs = mf.CrossSection(polys, mf.FillRule.EvenOdd).simplify(0.03)
    body = prism(cs)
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
    ROOF = float(os.environ.get('ROOF_SLOPE', '1.19'))   # tan(50 deg): roof steeper than 50 deg from horizontal -> self-supporting
    # Lipschitz envelope: largest surface under the wall offset whose slope never exceeds ROOF (pointed roofs, no flat ceilings)
    g = np.where(hin > 0.4, hin, 0.0)
    steps = [(dy, dx, np.hypot(dy, dx) * s * ROOF) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    for it in range(2000):
        gp = np.pad(g, 1, constant_values=0.0); new_g = g.copy()
        for dy, dx, c in steps:
            new_g = np.minimum(new_g, gp[1 + dy:1 + dy + g.shape[0], 1 + dx:1 + dx + g.shape[1]] + c)
        if np.allclose(new_g, g, atol=1e-6): break
        g = new_g
    hin = np.where(hin > 0.4, np.maximum(g, 0.0), hin)
    sdi = ndi.gaussian_filter(sdf(hin > 0.4), 2.0) * s
    ipolys = [np.c_[c[:, 1] * s, -c[:, 0] * s][::3] for c in measure.find_contours(sdi, 0.0) if len(c) > 30]
    ics = mf.CrossSection(ipolys, mf.FillRule.EvenOdd).simplify(0.03)
    def ilift(v):
        v = np.array(v, dtype=float)
        col = np.clip(v[:, 0] / s, 0, hx - 1.001); row = np.clip(-v[:, 1] / s, 0, hy - 1.001)
        cc, rr_ = np.floor(col).astype(int), np.floor(row).astype(int); fc, fr = col - cc, row - rr_
        hv = hin[rr_, cc] * (1 - fc) * (1 - fr) + hin[rr_, cc + 1] * fc * (1 - fr) + hin[rr_ + 1, cc] * (1 - fc) * fr + hin[rr_ + 1, cc + 1] * fc * fr
        v[:, 2] = -1.0 + v[:, 2] * (np.maximum(hv, 0.4) + 1.0); return v
    inner = prism(ics).warp_batch(ilift)
    me = (outer - inner).to_mesh()
    mesh = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    off = mesh.bounds[0].copy(); off[2] = 0
    pos = [(c0 - x0all) * s + off[0], -(r0 - y0all) * s + off[1]]
    mesh.apply_translation(-off); mesh.export(f'out8/ppomo-letter-{name}.stl')
    ang = trimesh.triangles.angles(mesh.triangles).min(1)
    info['letters'][name] = {'size_mm': [round(float(e), 1) for e in mesh.extents], 'volume_cm3': round(mesh.volume / 1000, 1),
        'watertight': bool(mesh.is_watertight), 'winding_ok': bool(mesh.is_winding_consistent), 'triangles': len(mesh.faces),
        'slivers_lt5deg_pct': round(float((ang < np.radians(5)).mean() * 100), 2), 'holes': int(measure.label(holes).max()), 'wall_mm': WALL, 'solid_volume_cm3': round(outer.volume() / 1000, 1),
        'pos_mm': [round(float(p), 1) for p in pos]}
    sm = mesh.copy(); sm.apply_translation([pos[0], pos[1], 0]); scene.append(sm)
    print(name, info['letters'][name])
trimesh.util.concatenate(scene).export('out8/ppomo-sign-letters-assembled.stl')
json.dump(info, open('out8/info.json', 'w'), indent=1)
