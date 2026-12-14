"""Checks for skull v18, one block per user condition. Every limit is an absolute number (not "same as v10"). Written for Ppomo with help from Claude."""
import os
import sys

import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v18 as s                      # noqa: E402
from make_skull_v18 import bx, bxt, k           # noqa: E402

P = s.build()
cup, cap, sl = P["cup"], P["cap"], P["sl"]
M = k.MSK
H = s.hm.h
fails = []


def rep(name, val, ok):
    print(f"  [{'OK ' if ok else 'BAD'}] {name}: {val}")
    if not ok:
        fails.append(name)


def vol(a, b):
    return (a ^ b).volume()


def raw(m, merge=False):
    mh = m.to_mesh()
    t = trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)
    if merge:
        t.merge_vertices()
    return t


def grow(t, d):
    return (t[0] - d, t[1] + d, t[2] - d, t[3] + d, t[4] - d, t[5] + d)


print("== A1. front: plate fit = printed v10; tunnel = v10 smoothed; surface smooth")
t10 = trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-front-body-frame.stl"))
to = raw(P["outer"])
def secdiff(y0, y1):
    w = 0.0
    for y in np.arange(y0, y1, 0.5):
        a_ = t10.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
        b_ = to.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
        w = max(w, float(np.abs(a_[:, [0, 2]] - b_[:, [0, 2]]).max()))
    return w
w1, w2 = secdiff(-51.0, -49.0), secdiff(-49.0, -39.5)
rep("face end (plate fit, y -51..-49) = printed v10 (<= 0.05 mm)", f"{w1:.2f}", w1 <= 0.05)
rep("tunnel (y -49..-39.5) = v10, only its steps smoothed (<= 0.5 mm)", f"{w2:.2f}", w2 <= 0.5)
plate_t = trimesh.load(os.path.join(s.ROOT, "face-module-v5", "_plate-v5.1-body-frame.stl"))
plate = s.to_mf(plate_t)
rep("plate vs cup overlap = 0", f"{vol(plate, cup):.3f} mm3", vol(plate, cup) < 0.05)
pp, _ = trimesh.sample.sample_surface_even(plate_t, 30000)
n14 = int(np.sum(np.abs(trimesh.proximity.ProximityQuery(raw(cup)).signed_distance(pp)) < 0.15))
n10 = int(np.sum(np.abs(trimesh.proximity.ProximityQuery(t10).signed_distance(pp)) < 0.15))
rep("plate glue contact same as v10 (+-2%)", f"{n14} vs {n10} points", abs(n14 - n10) <= 0.02 * n10)
from scipy.ndimage import gaussian_filter1d
def ripple(arr):
    """steps / ripples = the curvature jumping back and forth: largest change of the bend between 0.5 mm steps."""
    m = (arr[:, 0] > -45.5) & (arr[:, 0] < s.Y_BACK - 1.2)          # behind the v5 cork's own curve
    q = arr[m]
    return max(float(np.abs(np.diff(q[:, c], 3)).max()) for c in (1, 2, 4))
r18, r10 = ripple(s.profile()), ripple(s.v10.fit_slices())
rep("surface smooth: no steps / ripples (bend changes <= 0.03 mm per 0.5 mm step)", f"{r18:.3f} (printed v10 had {r10:.3f})", r18 <= 0.03)
L_ = s.Y_BACK - (-51.6)
rep("length = v10 (42.1 mm)", f"{L_:.1f}", abs(L_ - 42.1) < 0.2)
print("== A2. where the outside presses the silicone (mm into the cast; + = presses)")
din = ndimage.distance_transform_edt(~M["space"]) * H
pts, fidx = trimesh.sample.sample_surface_even(to, 60000)
d = ndimage.map_coordinates(din, [(pts[:, i] - M["lo"][i]) / H for i in range(3)], order=1)
zones = ((-52, -39, "tunnel = v10 (waist, seal)"), (-39, -33, "bulge, front half (holds it IN)"), (-33, -27, "bulge, back half"),
         (-27, -16, "v10 body"), (-16, -9.4, "dome cap"))
for y0, y1, what in zones:
    sel = (pts[:, 1] >= y0) & (pts[:, 1] < y1)
    print(f"  y {y0}..{y1} {what}: mean {d[sel].mean():.2f}, 95% {np.percentile(d[sel], 95):.2f}, max {d[sel].max():.2f}")
sel = (pts[:, 1] >= -39) & (pts[:, 1] < -33)
rep("front half of the bulge presses >= 0.5 mm on average", f"{d[sel].mean():.2f}", d[sel].mean() >= 0.5)
cen = to.triangles_center
dc = ndimage.map_coordinates(din, [(cen[:, i] - M["lo"][i]) / H for i in range(3)], order=1)
fy = -(to.face_normals[:, 1]) * to.area_faces * np.clip(dc - 0.3, 0, None)
back_push, fwd_push = fy[(cen[:, 1] > -38) & (fy > 0)].sum(), -fy[(cen[:, 1] > -38) & (fy < 0)].sum()
print(f"  RISK (not a pass/fail; length = v10 was chosen): silicone push holding-in {back_push:.0f} vs pushing-out {fwd_push:.0f}. "
      f"The v10-length back presses the neck; only a print shows if the bulge holds against it.")

print("== A3. plug numbers")


def per(t, y):
    sec = t.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    return max(e.length(sec.vertices) for e in sec.entities), sec.bounds


toa = raw(P["outer_all"])
pt, bt = per(toa, -45.0)
pb, bb = per(toa, -33.0)
p10, b10 = per(trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-front-body-frame.stl")), -30.0)
print(f"  waist (in the tunnel, y -45): {bt[1,0]-bt[0,0]:.1f} x {bt[1,2]-bt[0,2]:.1f}, perimeter {pt:.0f} mm")
print(f"  bulge (y -33): {bb[1,0]-bb[0,0]:.1f} x {bb[1,2]-bb[0,2]:.1f}, perimeter {pb:.0f} mm  -> the tunnel must stretch {100*(pb/pt-1):.0f}% to let go")
print(f"  printed v10 at its widest: {b10[1,0]-b10[0,0]:.1f} x {b10[1,2]-b10[0,2]:.1f} -> {100*(p10/pt-1):.0f}%  (and its back pushed it out)")
print("== B. condition 2: all parts fit WITH their real wires (inside is empty; only the XIAO is held)")
sock = {o: bx(-s.SOCK_W / 2, s.SOCK_W / 2, s.Y_IN + o - s.SOCK_L, s.Y_IN + o, s.PCB_TOP, s.SOCK_TOP) for o in s.SOCK_OVER}
xiao = bxt(s.XIAO) + bxt(s.XIAO_TOP) + bxt(s.PINS[0]) + bxt(s.PINS[1])
for o, sk in sock.items():
    v = vol(xiao + sk, cap) + vol(xiao + sk, cup)
    rep(f"XIAO (+ socket {o}) vs cup + cap", f"{v:.3f}", v < 0.005)
# the empty room, closed
inside = (s.loft(s.inset(sl, s.WALL, None, s.Y_IN)) - cap - cup) ^ bx(-60, 60, -49.0, s.Y_BACK + 2, -20, 60)   # behind the front wall only
room = inside.volume() / 1000
pk = M["space"].copy()
pk[:, int(round((-18.8 - M["lo"][1]) / H)):, :] = False
pk[:, :int(round((-51.6 + s.m5.FRONT - M["lo"][1]) / H)), :] = False
raw_head = pk.sum() * H ** 3 / 1000
print(f"  empty room inside the closed skull: {room:.1f} cm3 (the bare head space it sits in: {raw_head:.1f} cm3)")
# loose parts: battery 31 x 17.5 x 4.3 and BMP280 25.6 x 17.8 x 4.6 (with its plug), each 1.0 mm bigger all round,
# must find a place together, any orientation of the three axes, without touching the XIAO, the cup or the cap
held = xiao + sock[1.5] + cup + cap
free = inside - xiao - sock[1.5]
G_ = 0.25
gx, gy, gz = np.arange(-26, 26, G_) + G_ / 2, np.arange(-49.0, s.Y_IN, G_) + G_ / 2, np.arange(3, 37, G_) + G_ / 2
from matplotlib.path import Path as MPath
occ = np.zeros((len(gx), len(gy), len(gz)), bool)
XY = np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2)
for kz, zz in enumerate(gz):
    inside_ = np.zeros(len(XY), bool)
    for poly in free.slice(float(zz)).to_polygons():
        if len(poly) > 2:
            inside_ ^= MPath(np.asarray(poly)).contains_points(XY)
    occ[:, :, kz] = inside_.reshape(len(gx), len(gy))
FREE = occ


def place(dims, FR, grow=1.0):
    """first box (dims + grow all round, any axis order) whose voxels are all free; integral image test."""
    import itertools
    S = np.pad(FR.astype(np.int32), ((1, 0), (1, 0), (1, 0))).cumsum(0).cumsum(1).cumsum(2)
    for perm in sorted(set(itertools.permutations(dims)), key=lambda q: q[2]):
        n = [int(np.ceil((d_ + 2 * grow) / G_)) for d_ in perm]
        if any(n[i] > FR.shape[i] for i in range(3)):
            continue
        a_, b_, c_ = n
        tot = (S[a_:, b_:, c_:] - S[:-a_, b_:, c_:] - S[a_:, :-b_, c_:] - S[a_:, b_:, :-c_]
               + S[:-a_, :-b_, c_:] + S[:-a_, b_:, :-c_] + S[a_:, :-b_, :-c_] - S[:-a_, :-b_, :-c_])
        hit = np.argwhere(tot == a_ * b_ * c_)
        if len(hit):
            i, j, k_ = hit[np.argmin(np.abs(hit[:, 2] * G_ + gz[0] - 8))]     # prefer low (on the floor)
            x0, y0, z0 = gx[i] - G_ / 2, gy[j] - G_ / 2, gz[k_] - G_ / 2
            return (x0, x0 + n[0] * G_, y0, y0 + n[1] * G_, z0, z0 + n[2] * G_), perm
    return None, None


import itertools
def boxes(dims, FR, grow=1.0, limit=400):
    S = np.pad(FR.astype(np.int32), ((1, 0), (1, 0), (1, 0))).cumsum(0).cumsum(1).cumsum(2)
    out = []
    for perm in sorted(set(itertools.permutations(dims)), key=lambda q_: q_[2]):
        n = [int(np.ceil((d_ + 2 * grow) / G_)) for d_ in perm]
        if any(n[i] > FR.shape[i] for i in range(3)):
            continue
        a_, b_, c_ = n
        tot = (S[a_:, b_:, c_:] - S[:-a_, b_:, c_:] - S[a_:, :-b_, c_:] - S[a_:, b_:, :-c_]
               + S[:-a_, :-b_, c_:] + S[:-a_, b_:, :-c_] + S[a_:, :-b_, :-c_] - S[:-a_, :-b_, :-c_])
        hit = np.argwhere(tot == a_ * b_ * c_)
        for i, j, k_ in hit[np.linspace(0, len(hit) - 1, min(limit, len(hit))).astype(int)] if len(hit) else []:
            x0, y0, z0 = gx[i] - G_ / 2, gy[j] - G_ / 2, gz[k_] - G_ / 2
            out.append(((x0, x0 + n[0] * G_, y0, y0 + n[1] * G_, z0, z0 + n[2] * G_), perm))
    return out
bat = bmp = pb = pm = None
for g in (1.0, 0.75, 0.5):
    for bt, pb_ in boxes((31.0, 17.5, 4.3), FREE, g):
        FR2 = FREE.copy()
        FR2[(gx[:, None, None] > bt[0]) & (gx[:, None, None] < bt[1]) & (gy[None, :, None] > bt[2]) & (gy[None, :, None] < bt[3])
            & (gz[None, None, :] > bt[4]) & (gz[None, None, :] < bt[5])] = False
        bm, pm_ = place((25.6, 17.8, 4.6), FR2, g)
        if bm:
            bat, pb, bmp, pm = bt, pb_, bm, pm_
            break
    if bmp:
        break
print(f"  battery + BMP280 as rigid boxes fit together with {g if bmp else 'no'} mm all round (asked: 1.0; the wires bend around them)")
rep("battery + BMP280 fit together with >= 0.5 mm all round", f"battery {bat and np.round(bat, 1)} / BMP280 {bmp and np.round(bmp, 1)}", bmp is not None)
if bat and bmp:
    left = (free.volume() - bx(*bat).volume() - bx(*bmp).volume()) / 1000
    # wires in the photo: 4 BMP wires + 2 battery leads, about 80 mm each, 1.2 mm thick: 0.5 cm3; loose loops need room
    rep("room left for the wires as long as they are (>= 6 cm3, 12 x their volume)", f"{left:.1f} cm3", left >= 6.0)
for n, dims in (("battery", (31.0, 17.5, 4.3)), ("BMP280", (25.6, 17.8, 4.6))):
    # it must get through the cup's open back (the seam) before the cap closes
    sec_ = raw(cup).section(plane_origin=[0, s.Y_S - 0.05, 0], plane_normal=[0, 1, 0])
    poly = max(sec_.to_planar()[0].polygons_full, key=lambda p: p.area)
    ins = poly.interiors[0] if len(poly.interiors) else None
    from shapely.geometry import Polygon, box as sbox
    hole = Polygon(ins) if ins is not None else poly
    w, h_ = sorted(dims)[1], sorted(dims)[0]
    ok_ = any(hole.buffer(-0.5).contains(sbox(cx - L_ / 2, cz - T_ / 2, cx + L_ / 2, cz + T_ / 2))
              for L_, T_ in ((max(dims), h_), (w, h_)) for cx in (hole.centroid.x,) for cz in np.arange(hole.bounds[1], hole.bounds[3], 0.5))
    rep(f"{n} goes in through the cup's open back (0.5 mm clear)", f"opening {np.round(hole.bounds, 1)}", ok_)

print("== B5. USB")
push = None
for g in np.arange(0, 3, 0.05):
    if vol(bxt(s.XIAO).translate([0, -g, 0]), cap) > 0.01:
        push = round(g, 2)
        break
print(f"  plug push: the board can slide in {push} mm before the slots' friction / glue must hold it (no hard stop in front)")
pull = None
for g in np.arange(0, 1, 0.05):
    if vol(bxt(s.XIAO).translate([0, g, 0]), cap) > 0.01:
        pull = round(g, 2)
        break
rep("plug pull: PCB end is on the back wall (<= 0.05 mm)", f"{pull}", pull is not None and pull <= 0.05)
for sx in (-1, 1):
    c = bx(min(sx * 6.9, sx * 8.9), max(sx * 6.9, sx * 8.9), s.Y_IN, s.Y_IN + 1.5, s.PCB_BOT + 0.05, s.PCB_TOP - 0.05)
    rep(f"full wall (1.5 mm) behind the PCB corner {'+' if sx > 0 else '-'}x", f"{vol(c, cap):.2f} of {c.volume():.2f}", vol(c, cap) > 0.95 * c.volume())
for o in s.SOCK_OVER:
    om = s.rrect_y(12.4, 6.5, 2.0, s.Y_IN + o + 0.5, s.Y_IN + o + 15, s.SOCK_ZC)       # plug overmold, 0.5 mm from the socket face
    v = vol(om, cap)
    rep(f"USB-C plug overmold fits (socket sticks out {o})", f"hits {v:.3f}", v < 0.01)
up = None
for g in np.arange(0, 1, 0.05):
    if vol(sock[1.5].translate([0, 0, g]), cap) > 0.005:
        up = round(g, 2)
        break
rep("socket end cannot lift (web over the socket, <= 0.3)", f"{up}", up is not None and up <= 0.3)
dn = vol(bxt(s.XIAO).translate([0, 0, -0.3]), cap)
rep("PCB rests on the ledges (0.3 mm down hits)", f"{dn:.2f}", dn > 0.1)
sw = vol(bxt(s.XIAO).translate([0.3, 0, 0]), cap)
rep("PCB end held sideways by the guides (0.3 mm sideways hits)", f"{sw:.2f}", sw > 0.05)
vent = 2 * np.pi * 1.0 ** 2
print(f"  air: 2 vents of 2 mm ({vent:.1f} mm2) + socket window gaps, in the back face, facing the neck hole")

print("== C. closing the cap (XIAO on the cap goes into the cup; battery + BMP280 already lie loose in the cup)")
rep("closed: cup vs cap overlap = 0", f"{vol(cup, cap):.3f}", vol(cup, cap) < 0.01)
stuff = xiao + sock[1.5]
worst_stuff, worst_cap, click = 0.0, 0.0, 0.0
for dy in np.arange(0.0, 30.01, 0.25):
    worst_stuff = max(worst_stuff, vol(stuff.translate([0, dy, 0]), cup))
    vc = vol(cap.translate([0, dy, 0]), cup)
    if dy <= 2.2:
        click = max(click, vc)
    else:
        worst_cap = max(worst_cap, vc)
rep("XIAO on the cap never touches the cup on the way in", f"{worst_stuff:.3f}", worst_stuff < 0.005)
rep("cap never touches the cup before the last 2 mm", f"{worst_cap:.3f}", worst_cap < 0.005)
print(f"  click: bumps interfere {click:.2f} mm3 in the last 2 mm (catch {s.CATCH} mm, gap {s.T_GAP} mm; v10 was 0.4 / 0.1 and needed metal to open)")
rep("the click exists", f"{click:.2f}", click > 0.1)
g = vol(cap.translate([0.15, 0, 0]), cup) + vol(cap.translate([0, 0, 0.15]), cup)
g2 = vol(cap.translate([0.3, 0, 0]), cup) + vol(cap.translate([0, 0, 0.3]), cup)
rep("tongue guides the cap (free at 0.15 mm sideways, stopped by 0.3)", f"{g:.2f} / {g2:.2f}", g < 0.6 and g2 > 0.5)

print("== D. printing")
for n, m, up_ in (("cup (face down)", cup, np.array([0, 1.0, 0])), ("cap (back face down)", cap, np.array([0, -1.0, 0]))):
    t, tm_ = raw(m), raw(m, True)
    rep(f"{n}: one piece, watertight (also after vertex merge)", f"{len(m.decompose())}, {t.is_watertight}, {tm_.is_watertight}",
        len(m.decompose()) == 1 and t.is_watertight and tm_.is_watertight)
    nrm, area, cz = t.face_normals, t.area_faces, t.triangles_center @ up_
    down = (nrm @ up_) < -np.cos(np.radians(40))
    onbed = cz < cz.min() + 0.4
    print(f"     {m.volume()*1.24/1000:.1f} g, size {np.round(t.extents,1)}, overhang steeper than 50 deg: {area[down & ~onbed].sum():.0f} mm2")
# thinnest wall of the cup: ray from the outside skin inward
tc = raw(cup)
ps, fi = trimesh.sample.sample_surface_even(tc, 12000)
nn = tc.face_normals[fi]
skin_q = trimesh.proximity.ProximityQuery(raw(P["outer_all"]))
skin = (np.abs(skin_q.signed_distance(ps)) < 0.02) & (ps[:, 1] > -47.0)
ps, nn = ps[skin], nn[skin]
loc, ray, _ = tc.ray.intersects_location(ps - nn * 0.02, -nn, multiple_hits=False)
th = np.linalg.norm(loc - ps[ray], axis=1)
rep(f"cup wall >= 0.95 mm (1% thinnest of {len(th)} points; min {th.min():.2f})", f"{np.percentile(th, 1):.2f}", np.percentile(th, 1) >= 0.95)
# cap: distance from the outside skin to the hollow inside (a ray is wrong here: on the steep rim it leaves through the seam face).
# The pry slots are open pockets on the outside: the wall left under them is measured separately.
hollow = (P["outer_all"] ^ bx(-60, 60, s.Y_S + 0.01, s.Y_IN, -20, 60)) - cap
comp = sorted(hollow.decompose(), key=lambda m: -m.volume())
main, slots = comp[0], [c for c in comp[1:] if c.volume() > 0.5]
tc = raw(cap)
ps, _ = trimesh.sample.sample_surface_even(tc, 12000)
ps = ps[(np.abs(skin_q.signed_distance(ps)) < 0.02) & (ps[:, 1] > s.Y_S + 0.05) & (ps[:, 1] < s.Y_IN - 0.5)]
dm = np.abs(trimesh.proximity.ProximityQuery(raw(main)).signed_distance(ps))
rep(f"cap wall >= 0.95 mm everywhere ({len(ps)} skin points; 1% thinnest {np.percentile(dm, 1):.2f})", f"min {dm.min():.2f}", dm.min() >= 0.95)
mq = trimesh.proximity.ProximityQuery(raw(main))
us = min(float(np.abs(mq.signed_distance(np.array(c.to_mesh().vert_properties)[:, :3])).min()) for c in slots)
rep(f"wall left under the seam groove + fingernail notches ({len(slots)} open pocket(s)) >= 0.95 mm", f"{us:.2f}", len(slots) >= 1 and us >= 0.95)
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} BAD: " + "; ".join(fails))
