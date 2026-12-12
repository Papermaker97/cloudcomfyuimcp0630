"""Checks for skull v16. Every limit is an absolute number (not "same as v10"). Written for Ppomo with help from Claude."""
import os
import sys

import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v16 as s                      # noqa: E402
from make_skull_v16 import bx, bxt, k           # noqa: E402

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
         (-31.5, -29.5, "rear of the bulge (cap rim)"), (-29.5, -21, "back = v10 (round)"), (-21, -16, "back = v5 shell 41 x 23"),
         (-16, -9.4, "back = v6 dome (USB face)"))
for y0, y1, what in zones:
    sel = (pts[:, 1] >= y0) & (pts[:, 1] < y1)
    print(f"  y {y0}..{y1} {what}: mean {d[sel].mean():.2f}, 95% {np.percentile(d[sel], 95):.2f}, max {d[sel].max():.2f}")
sel = pts[:, 1] >= -29.5
print(f"  NOTE: behind -29.5 the back is the v10 / v5 / v6 back (length). Against the CAD pocket it presses 95% "
      f"{np.percentile(d[sel], 95):.2f}, max {d[sel].max():.2f} mm; the real cast already held these shapes. "
      f"What decides holding is the push balance below.")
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
print("== B1. parts in place (overlap must be 0)")
sock = {o: bx(-s.SOCK_W / 2, s.SOCK_W / 2, s.Y_IN + o - s.SOCK_L, s.Y_IN + o, s.PCB_TOP, s.SOCK_TOP) for o in s.SOCK_OVER}
xiao = bxt(s.XIAO) + bxt(s.XIAO_TOP) + bxt(s.PINS[0]) + bxt(s.PINS[1])
parts = {"XIAO": xiao, "BMP280": bxt(s.BMP), "battery": bxt(s.BAT)}
for o, sk in sock.items():
    parts[f"socket(+{o})"] = sk
for n, m in parts.items():
    v1, v2 = vol(m, cup), vol(m, cap)
    rep(f"{n} vs cup / cap", f"{v1:.3f} / {v2:.3f}", v1 < 0.005 and v2 < 0.005)
ns = list(parts)
for i in range(len(ns)):
    for j in range(i + 1, len(ns)):
        if "socket" in ns[j] and ("XIAO" in ns[i] or "socket" in ns[i]):
            continue
        v = vol(parts[ns[i]], parts[ns[j]])
        rep(f"{ns[i]} vs {ns[j]}", f"{v:.3f}", v < 0.005)
print("== B2. room (parts made 0.5 mm bigger must still not touch the cup or the cap; the face they are taped on stays)")
for n, t, keep in (("BMP280", s.BMP, 4), ("battery", s.BAT, 5)):
    v = vol(bxt(grow(t, 0.5)), cup)
    rep(f"{n} + 0.5 mm vs cup", f"{v:.3f}", v < 0.005)
    g_ = list(grow(t, 0.5))
    g_[keep] = t[keep]
    v = vol(bxt(tuple(g_)), cap)
    rep(f"{n} + 0.5 mm vs cap (sideways and away from the beams)", f"{v:.3f}", v < 0.005)
print(f"  layers: battery top {s.BAT[5]:.2f} | PCB {s.PCB_BOT:.2f}..{s.PCB_TOP:.2f} (gap under PCB {s.PCB_BOT - s.BAT[5]:.2f}) | parts to {s.XIAO_TOP[5]:.2f} | BMP {s.BMP[4]:.2f}..{s.BMP[5]:.2f}")
rep("gap battery -> PCB underside >= 1.5 (battery wires + pads)", f"{s.PCB_BOT - s.BAT[5]:.2f}", s.PCB_BOT - s.BAT[5] >= 1.5)
ch_w, ch_h = s.BEAM_X0 - 7.6, s.BMP[4] - s.PCB_TOP
rep("wire channel over each PCB edge >= 2.0 x 2.5 mm", f"{ch_w:.1f} x {ch_h:.1f}", ch_w >= 2.0 and ch_h >= 2.5)
fw = None
for yy in np.arange(-50, s.Y_TIP, 0.1):
    if vol(bx(-3, 3, yy, yy + 0.1, s.PCB_BOT, s.PCB_TOP), cup) < 1e-4:
        fw = yy
        break
rep("free space in front of the sled tip >= 3 mm", f"{s.Y_TIP - fw:.1f}", s.Y_TIP - fw >= 3.0)


def wire(pts_, d=1.8):
    m = Manifold_()
    for p0, p1 in zip(pts_[:-1], pts_[1:]):
        flat = len(p1) > 3
        p0, p1 = np.array(p0[:3], float), np.array(p1[:3], float)
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(p1 - p0) / 0.4))):
            c = p0 + t * (p1 - p0)
            hx, hz = (1.0, 0.5) if flat else (d / 2, d / 2)
            m += bx(c[0] - hx, c[0] + hx, c[1] - hx, c[1] + hx, c[2] - hz, c[2] + hz)
    return m


from manifold3d import Manifold as Manifold_   # noqa: E402
print("== B3. wires (all on the sled, none crosses the joint)")
zc_ch = (s.PCB_TOP + 0.8 + s.BMP[4]) / 2 + 0.05
W = {
    "BMP280 <-> XIAO pins, +x (2 wires)": [(8.55, s.Y_FAR + 6.4, zc_ch), (8.55, s.BMP[3] - 2.5, zc_ch)],
    "BMP280 <-> XIAO pins, -x (2 wires)": [(-8.55, s.Y_FAR + 6.4, zc_ch), (-8.55, s.BMP[3] - 2.5, zc_ch)],
    "battery leads -> round the front of the sled tip -> pads under the PCB": [
        (16.5, s.Y_TIP - 1.35, 13.0), (16.5, s.Y_TIP - 1.35, s.BAT[5] + 0.55), (5.0, s.Y_TIP - 1.35, s.BAT[5] + 0.55, "flat"),
        (5.0, s.Y_TIP + 5.25, s.BAT[5] + 0.55, "flat")],
}
wires = Manifold_()
for n, wp in W.items():
    w = wire(wp, 1.8 if "battery" in n else 1.3)
    wires += w
    hit = {q: round(vol(w, m), 3) for q, m in parts.items() if "socket" not in q}
    own = "battery" if "battery" in n else None
    bad = [q for q, v in hit.items() if v > 0.01 and q != own]
    rep(f"{n}", f"cup {vol(w, cup):.3f}, cap {vol(w, cap):.3f}, parts {hit}", vol(w, cup) < 0.01 and vol(w, cap) < 0.01 and not bad)

print("== B4. putting the XIAO on the sled (tilt the socket end in, press the far end down between the hooks)")
piv = np.array([0, s.Y_IN, s.PCB_BOT])
hooks_zone = bx(-12, 12, s.Y_TIP - 1, s.Y_FAR + 2.3, s.PCB_BOT - 2, s.PCB_TOP + 2)
cap_nohook = cap - hooks_zone
x_all = xiao + sock[1.5]
for th in (8, 6, 4, 2, 1):
    mv = x_all.translate(list(-piv)).rotate([-th, 0, 0]).translate(list(piv + np.array([0, -0.2, 0.05])))
    v = vol(mv, cap_nohook)
    rep(f"tilt {th} deg: XIAO vs cap (hooks aside)", f"{v:.3f}", v < 0.02)
lift = vol(x_all.translate([0, 0, 0.6]), cap ^ hooks_zone)
rep("in place, the far corners are caught under the hooks (lifting 0.6 mm hits them)", f"{lift:.2f} mm3", lift > 0.3)
print("== B5. USB")
push = None
for g in np.arange(0, 1, 0.05):
    if vol(bxt(s.XIAO).translate([0, -g, 0]), cap) > 0.01:
        push = round(g, 2)
        break
rep("plug push: hooks stop the far corners after <= 0.3 mm", f"{push}", push is not None and push <= 0.3)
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
rep("PCB rests on ledges / lips (0.3 mm down hits)", f"{dn:.2f}", dn > 0.3)
vent = 2 * np.pi * 1.0 ** 2
print(f"  air: 2 vents of 2 mm ({vent:.1f} mm2) + socket window gaps, in the back face, facing the neck hole")

print("== C. closing the cap (sled with all parts and wires goes into the cup)")
rep("closed: cup vs cap overlap = 0", f"{vol(cup, cap):.3f}", vol(cup, cap) < 0.01)
load = cap + xiao + bxt(s.BMP) + bxt(s.BAT) + wires + sock[0.3]
stuff = xiao + bxt(s.BMP) + bxt(s.BAT) + wires
worst_stuff, worst_cap, click = 0.0, 0.0, 0.0
for dy in np.arange(0.0, 36.01, 0.25):
    worst_stuff = max(worst_stuff, vol(stuff.translate([0, dy, 0]), cup))
    vc = vol(cap.translate([0, dy, 0]), cup)
    if dy <= 2.2:
        click = max(click, vc)
    else:
        worst_cap = max(worst_cap, vc)
rep("parts + wires never touch the cup on the way in", f"{worst_stuff:.3f}", worst_stuff < 0.005)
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
L_ = s.Y_IN - s.Y_TIP
strain = 3 * (s.BEAM_X1 - s.BEAM_X0) * (s.BEAM_X0 - s.HOOK_X - 0.7) / (2 * L_ ** 2) * 100
rep("spring beams: strain when the XIAO snaps in <= 0.6 % (PLA across layers takes about 1 %)", f"{strain:.2f} % (beam {L_:.1f} mm long, pushed {s.BEAM_X0 - s.HOOK_X - 0.7:.1f} mm)", strain <= 0.6)
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} BAD: " + "; ".join(fails))
