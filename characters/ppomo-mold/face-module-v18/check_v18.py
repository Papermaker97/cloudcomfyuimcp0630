"""Checks for skull v17, one block per user condition. Every limit is an absolute number (not "same as v10"). Written for Ppomo with help from Claude."""
import os
import sys

import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v17 as s                      # noqa: E402
from make_skull_v17 import bx, bxt, k           # noqa: E402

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


print("== A1. front (y <= -37.5) is the printed v10; face plate v5.1")
t10 = trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-front-body-frame.stl"))
to = raw(P["outer"])
worst = 0.0
for y in np.arange(-51.0, -37.6, 0.5):
    a_ = t10.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
    b_ = to.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
    worst = max(worst, float(np.abs(a_[:, [0, 2]] - b_[:, [0, 2]]).max()))
rep("outside y -51..-37.5 = printed v10 (max section difference <= 0.05 mm)", f"{worst:.2f}", worst <= 0.05)
plate_t = trimesh.load(os.path.join(s.ROOT, "face-module-v5", "_plate-v5.1-body-frame.stl"))
plate = s.to_mf(plate_t)
rep("plate vs cup overlap = 0", f"{vol(plate, cup):.3f} mm3", vol(plate, cup) < 0.05)
pp, _ = trimesh.sample.sample_surface_even(plate_t, 30000)
n14 = int(np.sum(np.abs(trimesh.proximity.ProximityQuery(raw(cup)).signed_distance(pp)) < 0.15))
n10 = int(np.sum(np.abs(trimesh.proximity.ProximityQuery(t10).signed_distance(pp)) < 0.15))
rep("plate glue contact same as v10 (+-2%)", f"{n14} vs {n10} points", abs(n14 - n10) <= 0.02 * n10)

print("== A2. where the outside presses the silicone (mm into the cast; + = presses)")
din = ndimage.distance_transform_edt(~M["space"]) * H
pts, fidx = trimesh.sample.sample_surface_even(to, 60000)
d = ndimage.map_coordinates(din, [(pts[:, i] - M["lo"][i]) / H for i in range(3)], order=1)
zones = ((-52, -37.5, "tunnel = v10 (waist, seal)"), (-37.5, -34, "front shoulder (holds it IN)"), (-34, -31.5, "bulge top"),
         (-31.5, -29.5, "rear of the bulge (cap rim)"), (-29.5, -24, "round back, front part"), (-24, -18, "round back, rear part"))
for y0, y1, what in zones:
    sel = (pts[:, 1] >= y0) & (pts[:, 1] < y1)
    print(f"  y {y0}..{y1} {what}: mean {d[sel].mean():.2f}, 95% {np.percentile(d[sel], 95):.2f}, max {d[sel].max():.2f}")
sel = pts[:, 1] >= -29.5
rep("behind y -29.5 nothing presses the silicone (95% <= 0.35 = measuring noise, max <= 0.8)",
    f"95% {np.percentile(d[sel], 95):.2f}, max {d[sel].max():.2f}", np.percentile(d[sel], 95) <= 0.35 and d[sel].max() <= 0.8)
sel = (pts[:, 1] >= -37.5) & (pts[:, 1] < -34)
rep("front shoulder presses >= 0.5 mm on average", f"{d[sel].mean():.2f}", d[sel].mean() >= 0.5)
cen = to.triangles_center
dc = ndimage.map_coordinates(din, [(cen[:, i] - M["lo"][i]) / H for i in range(3)], order=1)
fy = -(to.face_normals[:, 1]) * to.area_faces * np.clip(dc - 0.3, 0, None)
back_push, fwd_push = fy[(cen[:, 1] > -38) & (fy > 0)].sum(), -fy[(cen[:, 1] > -38) & (fy < 0)].sum()
rep("silicone push: holding-in part at least 1.5 x the pushing-out part", f"in {back_push:.0f} vs out {fwd_push:.0f}", back_push >= 1.5 * fwd_push)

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
A_ = lambda y: float(np.interp(y, sl[:, 0], sl[:, 1]))
ang = np.degrees(np.arctan2(A_(s.Y_S) - A_(s.Y_R), s.Y_R - s.Y_S))
rep("rear of the bulge is steep (>= 45 deg): on the way out the tunnel pushes the cap TOWARD the cup", f"{ang:.0f} deg", ang >= 45)
print("== B. condition 2: all parts fit WITH their real wires (inside is empty; only the XIAO is held)")
sock = {o: bx(-s.SOCK_W / 2, s.SOCK_W / 2, s.Y_IN + o - s.SOCK_L, s.Y_IN + o, s.PCB_TOP, s.SOCK_TOP) for o in s.SOCK_OVER}
xiao = bxt(s.XIAO) + bxt(s.XIAO_TOP) + bxt(s.PINS[0]) + bxt(s.PINS[1])
for o, sk in sock.items():
    v = vol(xiao + sk, cap) + vol(xiao + sk, cup)
    rep(f"XIAO (+ socket {o}) vs cup + cap", f"{v:.3f}", v < 0.005)
# the empty room, closed
inside = (s.loft(s.inset(sl, s.WALL, None, s.Y_IN)) - cap - cup) ^ bx(-60, 60, -49.0, 0, -20, 60)   # behind the front wall only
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


bat, pb = place((31.0, 17.5, 4.3), FREE)
rep("battery (+1.0 mm all round) has a place", f"{bat and np.round(bat, 1)} as {pb}", bat is not None)
FR2 = FREE.copy()
if bat:
    FR2[(gx[:, None, None] > bat[0]) & (gx[:, None, None] < bat[1]) & (gy[None, :, None] > bat[2]) & (gy[None, :, None] < bat[3])
        & (gz[None, None, :] > bat[4]) & (gz[None, None, :] < bat[5])] = False
bmp, pm = place((25.6, 17.8, 4.6), FR2) if bat else (None, None)
rep("BMP280 (+1.0 mm all round) has a place beside the battery", f"{bmp and np.round(bmp, 1)} as {pm}", bmp is not None)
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
for dy in np.arange(0.0, 26.01, 0.25):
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
rep(f"wall left under the {len(slots)} pry slots >= 0.95 mm", f"{us:.2f}", len(slots) == 2 and us >= 0.95)
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} BAD: " + "; ".join(fails))
