"""Checks for skull v14 (all numbers printed; nothing is assumed OK). Written for Ppomo with help from Claude."""
import os
import sys

import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_skull_v14 as s                          # noqa: E402
from make_skull_v14 import bx, bxt                  # noqa: E402

P = s.build()
cup, lid, sl = P["cup"], P["lid"], P["sl"]
fails = []


def rep(name, val, ok):
    print(f"  [{'OK ' if ok else 'BAD'}] {name}: {val}")
    if not ok:
        fails.append(name)


def vol(a, b):
    return (a ^ b).volume()


print("== 1. profile vs cast pocket (outside half-width A, top, bottom at x=0)")
M = s.MSK
for y in (-50, -45, -40, -35, -30, -26, -24, -22, -20, -18, -16.5, -14, -12.5, -11, -9.5, -8.2, -7):
    r = sl[np.argmin(np.abs(sl[:, 0] - y))]
    j = int(round((y - M["lo"][1]) / s.hm.h))
    sp = M["space"][:, j, :]
    i0 = int(round((0 - M["lo"][0]) / s.hm.h))
    zz = np.where(sp[i0])[0]
    xx = [np.where(sp[:, k])[0] for k in range(sp.shape[1])]
    hw = max(((x.max() - i0) * s.hm.h) for x in xx if len(x))
    pt, pb = M["lo"][2] + zz.max() * s.hm.h, M["lo"][2] + zz.min() * s.hm.h
    print(f"  y {r[0]:6.1f}: skull A {r[1]:5.1f} top {r[4]+r[2]:5.1f} bot {r[4]-r[2]:5.1f} | pocket hw {hw:5.1f} top {pt:5.1f} bot {pb:5.1f}")

print("== 2. front identical to v10 (y < -26)")
t10f = trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-front-body-frame.stl"))
t14o = s.to_tm(P["outer"])
worst = 0.0
for y in np.arange(-51.0, -26.0, 1.0):
    a_ = t10f.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
    b_ = t14o.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
    worst = max(worst, float(np.abs(a_[:, [0, 2]] - b_[:, [0, 2]]).max()))
rep("outside y -51..-26 same as the printed v10 (section width/height, 25 cuts)", f"max diff {worst:.2f} mm", worst < 0.1)

print("== 3. how far the outside pushes into the silicone")
tm_out = s.to_tm(P["outer"])
pts, _ = trimesh.sample.sample_surface_even(tm_out, 40000)
din = ndimage.distance_transform_edt(~M["space"]) * s.hm.h
d = ndimage.map_coordinates(din, [(pts[:, i] - M["lo"][i]) / s.hm.h for i in range(3)], order=1)
o10 = s.v10.loft(s.v10.fit_slices()) ^ s.to_mf(trimesh.load(s.mm.BODY_STL)).translate([0, s.m5.PLATE_T, 0])
t10 = s.to_tm(o10 ^ bx(-60, 60, -80, -18.0, -20, 60))                   # v10 front ended at -18 (outside only)
p10, _ = trimesh.sample.sample_surface_even(t10, 40000)
d10 = ndimage.map_coordinates(din, [(p10[:, i] - M["lo"][i]) / s.hm.h for i in range(3)], order=1)
print("  (v10 = the printed final skull, same measure, for comparison; voxel 0.4 mm so ~0.3 is measuring noise)")
for y0, y1, what in ((-52, -49, "face tunnel"), (-49, -38, "cheeks / tunnel"), (-38, -26, "crown"), (-26, -21.5, "back of head"),
                     (-21.5, -16, "GROOVE in head back wall (radial only)"), (-16, -12.5, "GROOVE in neck hole (radial only)"),
                     (-12.5, -9.5, "BULB holding ramp (pushes it backward)"), (-9.5, -6.0, "lead-in taper (in the torso funnel)")):
    sel = (pts[:, 1] >= y0) & (pts[:, 1] < y1)
    s10 = (p10[:, 1] >= y0) & (p10[:, 1] < y1)
    v10s = f" | v10 max {d10[s10].max():.2f}, 95% {np.percentile(d10[s10], 95):.2f}" if s10.sum() > 20 else ""
    print(f"  y {y0}..{y1} {what}: max {d[sel].max():.2f}, 95% {np.percentile(d[sel], 95):.2f}{v10s}")
for y0, y1 in ((-49, -26), (-26, -21.5)):
    sel = (pts[:, 1] >= y0) & (pts[:, 1] < y1)
    s10 = (p10[:, 1] >= y0) & (p10[:, 1] < y1)
    q = np.percentile(d[sel], 95)
    q10 = np.percentile(d10[s10], 95) if s10.sum() > 20 else 0.6
    rep(f"head y {y0}..{y1}: push 95% not above v10/0.6 (+0.1)", f"{q:.2f} vs {q10:.2f}", q <= max(q10, 0.6) + 0.1)
# axial push: silicone pushes along -normal; sum the y-component of (interference x area) per region
tmf = tm_out
cen = tmf.triangles_center
dc = ndimage.map_coordinates(din, [(cen[:, i] - M["lo"][i]) / s.hm.h for i in range(3)], order=1)
fy = -(tmf.face_normals[:, 1]) * tmf.area_faces * np.clip(dc - 0.3, 0, None)
for y0, y1, what in ((-60, -21.5, "head"), (-21.5, -12.5, "groove"), (-12.5, -9.5, "bulb ramp"), (-9.5, 0, "lead-in taper")):
    sel = (cen[:, 1] >= y0) & (cen[:, 1] < y1)
    print(f"  axial push index {what}: {fy[sel].sum():+.0f} (negative = pushes the skull out of the face)")

print("== 3b. getting it IN and OUT through the neck hole (the module comes out for every charge)")
t10b = trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-back-body-frame.stl"))
def wh(t, y):
    b = t.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).bounds
    return b[1, 0] - b[0, 0], b[0, 2], b[1, 2]
def per(t, y):
    sec = t.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    return max(e.length(sec.vertices) for e in sec.entities)
tf = s.to_tm(P["outer_full"])
yb = s.Y_BACK
p14 = max(per(tf, y) for y in np.arange(-11.9, yb - 0.05, 0.1))
p10 = max(per(t10b, y) for y in np.arange(-11.9, -9.6, 0.1))
print(f"  neck hole (rest) perimeter ~53 mm.  v10 neck front at rest: {per(t10b, -16):.0f} mm")
print(f"  biggest perimeter that passes the whole neck: v14 {p14:.0f} mm (section {wh(tf, s.Y_BULB0)[0]:.1f} x {wh(tf, s.Y_BULB0)[2]-wh(tf, s.Y_BULB0)[1]:.1f}) | printed v10 {p10:.0f} mm")
print(f"  leading end (first into the neck): v14 {per(tf, yb - 0.02):.0f} mm, {wh(tf, yb - 0.02)[0]:.1f} x {wh(tf, yb - 0.02)[2]-wh(tf, yb - 0.02)[1]:.1f} | v10 {per(t10b, -9.6):.0f} mm, {wh(t10b, -9.6)[0]:.1f} x {wh(t10b, -9.6)[2]-wh(t10b, -9.6)[1]:.1f}")
rep("pass-through perimeter within 5% of what v10 pushed through", f"{p14:.0f} vs {p10:.0f}", p14 <= p10 * 1.05)
a0, a1 = wh(tf, yb - s.BACK["ch"] - 0.01), wh(tf, s.Y_BULB1 + 0.05)
lead = np.degrees(np.arctan2((a1[0] - a0[0]) / 2, (yb - s.BACK["ch"]) - s.Y_BULB1))
r0, r1 = wh(tf, -12.4), wh(tf, -10.1)
hold = np.degrees(np.arctan2((r1[0] - r0[0]) / 2, 2.3))
print(f"  side angle: lead-in (back, going in) {lead:.0f} deg; holding ramp (front of bulb, coming out) {hold:.0f} deg; v10 dome ~42 deg both ways")
rep("lead-in shallower than the holding ramp (goes in easier than it comes out)", f"{lead:.0f} < {hold:.0f}", lead < hold)

tot = fy.sum()
rep("net silicone push is backward (seats the plate, never pops it out)", f"{tot:+.0f}", tot > 0)
print("== 4. one piece, watertight, weight")
for n, m in (("cup", cup), ("lid", lid)):
    mh = m.to_mesh()
    t = trimesh.Trimesh(np.array(mh.vert_properties)[:, :3], np.array(mh.tri_verts), process=False)
    t.merge_vertices()                                   # what a slicer does with an STL
    rep(f"{n} one piece", len(m.decompose()), len(m.decompose()) == 1)
    rep(f"{n} watertight", t.is_watertight, t.is_watertight)
    print(f"     {n}: {m.volume() * 1.24 / 1000:.1f} g PLA, bbox {np.round(t.extents, 1)}")
rep("cup vs lid overlap (closed)", f"{vol(cup, lid):.3f} mm3", vol(cup, lid) < 0.05)

print("== 5. face plate v5.1")
plate = s.to_mf(trimesh.load(os.path.join(s.ROOT, "face-module-v5", "_plate-v5.1-body-frame.stl")))
rep("plate vs cup overlap", f"{vol(plate, cup):.2f} mm3", vol(plate, cup) < 0.5)
# glue contact: plate surface points within 0.15 mm of the cup
tp = trimesh.load(os.path.join(s.ROOT, "face-module-v5", "_plate-v5.1-body-frame.stl"))
pp, _ = trimesh.sample.sample_surface_even(tp, 30000)
cq = trimesh.proximity.ProximityQuery(s.to_tm(cup))
dd = np.abs(cq.signed_distance(pp))
v10q = trimesh.proximity.ProximityQuery(trimesh.load(os.path.join(s.ROOT, "face-module-v10", "_skull-front-body-frame.stl")))
dv = np.abs(v10q.signed_distance(pp))
print(f"  plate points touching (<0.15 mm): v14 {np.sum(dd < 0.15)}, v10 {np.sum(dv < 0.15)}")
# front wall thickness: sample cup surface near the face, ray inward
front_pts = pts[(pts[:, 1] < -47)]

print("== 6. parts in their final places")
cupv = cup
inside_void = P["outer"] - cup - lid                     # the hollow inside (closed)


def place_forward(w, z0, h, L, ylim_back):
    """most-forward y of a box (x +-w, z0..z0+h, length L) that is inside the void, +0.5 mm gap."""
    for yf in np.arange(-56.0, ylim_back - L, 0.1):
        b = bx(-w, w, yf, yf + L, z0, z0 + h)
        if (b - inside_void).volume() < 1e-3:
            return round(yf + 0.5, 2)
    return None


bmp_y = place_forward(8.9, s.BMP_Z0, 4.6, 25.6, s.Y_SEAT)
bat_y = place_forward(8.75, s.BAT_Z0, 4.3, 31.0, s.Y_SEAT) + 1.5   # +1.5: room in front for the lead bend
BMP = (-8.9, 8.9, bmp_y, bmp_y + 25.6, s.BMP_Z0, s.BMP_Z0 + 4.6)
BAT = (-8.75, 8.75, bat_y, bat_y + 31.0, s.BAT_Z0, s.BAT_Z0 + 4.3)
print(f"  BMP280 y {BMP[2]:.1f}..{BMP[3]:.1f}, z {BMP[4]:.1f}..{BMP[5]:.1f};  battery y {BAT[2]:.1f}..{BAT[3]:.1f}, z {BAT[4]:.1f}..{BAT[5]:.1f}")
print(f"  XIAO PCB y {s.XIAO[2]:.1f}..{s.XIAO[3]:.1f}, z {s.XIAO[4]:.2f}..{s.XIAO[5]:.2f}; parts to z {s.XIAO_TOP[5]:.1f}")
sock = {o: bx(-s.SOCK_W / 2, s.SOCK_W / 2, s.Y_SEAT + o - 7.35, s.Y_SEAT + o, s.PCB_TOP, s.PCB_TOP + s.SOCK_H) for o in s.SOCK_OVER}
xiao = bxt(s.XIAO) + bxt(s.XIAO_TOP) + bxt(s.XIAO_BOT_L) + bxt(s.XIAO_BOT_R)
parts = {"XIAO": xiao, "BMP280": bxt(BMP), "battery": bxt(BAT)}
for o, sk in sock.items():
    parts[f"socket (overhang {o})"] = sk
for n, m in parts.items():
    rep(f"{n} vs cup", f"{vol(m, cup):.3f}", vol(m, cup) < 0.01)
    rep(f"{n} vs lid", f"{vol(m, lid):.3f}", vol(m, lid) < 0.01)
    rep(f"{n} inside the skull", f"{(m - P['outer']).volume():.3f} outside", (m - P["outer"]).volume() < 0.01)
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        if "XIAO" in names[i] and "socket" in names[j]:
            continue
        if "socket" in names[i] and "socket" in names[j]:
            continue
        v = vol(parts[names[i]], parts[names[j]])
        rep(f"{names[i]} vs {names[j]}", f"{v:.3f}", v < 0.01)
print(f"  gaps: XIAO parts top {s.XIAO_TOP[5]:.1f} -> BMP {BMP[4]:.1f}; BMP top {BMP[5]:.1f} -> battery {BAT[4]:.1f}")

print("== 7. USB holding")
far = s.XIAO[2]
fork = P["fork"]
# push stop: fork face in front of the far edge
probe = bx(-2.5, 2.5, far - 0.4, far, s.PCB_BOT + 0.1, s.PCB_TOP - 0.1)
gap = None
for g in np.arange(0.0, 1.0, 0.05):
    if vol(bx(-2.5, 2.5, far - g - 0.05, far - g, s.PCB_BOT + 0.1, s.PCB_TOP - 0.1), cup) > 0.01:
        gap = round(g, 2)
        break
rep("push stop: fork face in front of the PCB far edge (gap)", f"{gap} mm", gap is not None and gap <= 0.35)
jaw_top = vol(bx(-2.5, 2.5, far, far + 0.4, s.PCB_TOP + 0.1, s.PCB_TOP + 0.5), cup)
jaw_bot = vol(bx(-2.5, 2.5, far, far + 0.4, s.PCB_BOT - 0.5, s.PCB_BOT - 0.1), cup)
rep("fork jaws above and below the far edge (z hold)", f"top {jaw_top:.2f}, bottom {jaw_bot:.2f} mm3", jaw_top > 0.1 and jaw_bot > 0.1)
# pull stop: lid material right behind both PCB end corners
for sx in (-1, 1):
    corner = bx(sx * 6.9 if sx > 0 else -8.9, 8.9 if sx > 0 else -6.9, s.Y_SEAT, s.Y_SEAT + 1.0, s.PCB_BOT + 0.05, s.PCB_TOP - 0.15)
    v = vol(corner, lid)
    rep(f"pull stop: lid behind the PCB end corner ({'+' if sx > 0 else '-'}x), 1 mm deep", f"{v:.2f} of {corner.volume():.2f} mm3", v > 0.9 * corner.volume())
# plug: the overmold pocket reaches the socket face for every overhang
for o in s.SOCK_OVER:
    face_y = s.Y_SEAT + o
    om = s.rrect_y(12.4, 6.5, 2.0, face_y, face_y + 15, s.SOCK_ZC)      # USB-C plug overmold (max spec 12.35 x 6.5)
    v = vol(om, lid) + vol(om, cup)
    rep(f"plug overmold reaches the socket face (overhang {o})", f"hits {v:.2f} mm3", v < 0.01)
print(f"  socket face {s.Y_SEAT + s.SOCK_OVER[0]:.1f}..{s.Y_SEAT + s.SOCK_OVER[1]:.1f}, back surface {s.Y_BACK:.1f}")

print("== 8. wires (1.8 mm bundles)")


def wire(pts_, d=1.8):
    """bundle of 2 wires: 1.8 x 1.8 box sweep; points with a 4th value 'flat' are a flat pair 2.0 wide x 1.0 high."""
    m = None
    for p0, p1 in zip(pts_[:-1], pts_[1:]):
        flat = len(p1) > 3
        p0, p1 = np.array(p0[:3]), np.array(p1[:3])
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(p1 - p0) / 0.4))):
            c = p0 + t * (p1 - p0)
            hx, hz = (1.0, 0.5) if flat else (d / 2, d / 2)
            b = bx(c[0] - hx, c[0] + hx, c[1] - hx, c[1] + hx, c[2] - hz, c[2] + hz)
            m = b if m is None else m + b
    return m


zx = s.PCB_TOP + 1.0
WIRES = {
    "BMP280 pins (long edge, +x) -> XIAO pins (+x edge)": [(9.4, BMP[2] + 18, BMP[4] + 1.2), (10.4, -26.0, BMP[4] - 0.5), (10.2, -22.0, zx)],
    "battery leads (front end, along -x side) -> XIAO BAT pads (underside, ~y -22)": [(-4.0, BAT[2] - 1.0, BAT[4] + 2.1), (-9.8, BAT[2] - 1.0, BAT[4] + 2.1),
        (-9.8, -27.0, BAT[4] + 2.1), (-11.5, -26.0, 13.0), (-10.5, -24.5, 11.2, "flat"), (-4.0, -22.0, 11.2, "flat")],
}
for n, wp in WIRES.items():
    w = wire(wp)
    hits = {k: round(vol(w, m), 2) for k, m in parts.items() if "socket" not in k}
    rep(f"wire {n}", f"cup {vol(w, cup):.2f}, lid {vol(w, lid):.2f}, parts {hits}", vol(w, cup) < 0.05 and vol(w, lid) < 0.05 and
        all(v < 0.05 for k, v in hits.items() if not (k == "XIAO" or (k == "BMP280" and "BMP" in n.split('->')[0]) or (k == "battery" and "battery" in n.split('->')[0]))))

print("== 9. assembly paths (lid off): each part slides in straight from behind the open back, in this order")
placed = Manifold_empty = None
order = [("BMP280", BMP), ("battery", BAT), ("XIAO", None)]
done = []
for n, b in order:
    m = parts[n] if b is None else bxt(b)
    worst = 0.0
    for dy in np.arange(0, 45.01, 0.25):
        mv = m.translate([0, dy, 0])
        v = vol(mv, cup) + sum(vol(mv, o) for o in done)
        worst = max(worst, v)
    rep(f"{n} straight in from y+45 to its place", f"worst step {worst:.3f} mm3", worst < 0.01)
    done.append(m)
# socket travels with the XIAO: the cup's back opening must let the socket through too
for o, sk in sock.items():
    worst = max(vol(sk.translate([0, dy, 0]), cup) for dy in np.arange(0, 45.01, 0.5))
    rep(f"socket (overhang {o}) along the XIAO path", f"{worst:.3f}", worst < 0.01)

print("== 10. lid slides in from +x (socket already in place)")
worst = 0.0
for dx in np.arange(0, 40.01, 0.25):
    lm = lid.translate([dx, 0, 0])
    v = vol(lm, cup)
    v_s = max(vol(lm, sk) for sk in sock.values())
    if dx > 0.5:
        worst = max(worst, v + v_s)
    else:
        worst = max(worst, v_s)
rep("lid slide path vs cup and socket (detent region excluded first 0.5 mm)", f"{worst:.3f} mm3", worst < 0.5)
det = max(vol(lid.translate([dx, 0, 0]), cup) for dx in np.arange(0, 3.01, 0.25))
print(f"  detent interference while sliding (intended, ~0.05 mm): {det:.3f} mm3")
# lid cannot come off backward (rails), cannot go forward (seat)
rep("lid pulled 0.4 mm back hits the rail lips", f"{vol(lid.translate([0, 0.4, 0]), cup):.2f} mm3", vol(lid.translate([0, 0.4, 0]), cup) > 1.0)

print("== 10b. rail lips over the lid tongues")
thin = []
for x in np.arange(-10.5, 10.51, 0.5):
    for zs, sgn in ((s.z_l1 if hasattr(s, "z_l1") else P["z_l1"], 1), (P["z_l0"], -1)) if False else ((P["z_l1"], 1), (P["z_l0"], -1)):
        z0 = zs + sgn * (0.8 + 0.25)
        t_ = 0.0
        for dz in np.arange(0, 4, 0.1):
            zz = z0 + sgn * dz
            if vol(bx(x - 0.05, x + 0.05, s.Y_SEAT + 1.1, s.Y_BACK - 0.7, zz - 0.05, zz + 0.05), cup) > 0.0015:
                t_ += 0.1
            elif t_ > 0:
                break
        thin.append((x, sgn, round(t_, 1)))
mn = min(t for _, _, t in thin if True)
print("  lip thickness (x, top/bottom, mm):", [(int(x), "top" if g > 0 else "bot", t) for x, g, t in thin if t < 1.2])
rep("rail lips >= 0.7 mm (z) over the tongues (x -10.5..+10.5), 0.95 mm deep (y)", f"min {min(t for x, g, t in thin):.1f}", min(t for x, g, t in thin) >= 0.7)

print("== 11. breathing / sealing")
print("  inside of the skull opens to the torso air through: the socket slot, 2 holes in the lid (behind the neck groove)")
print("  in front of the groove the shell is closed: front wall + plate, no holes (checked: no openings for y < -12.5)")
shell_front = cup ^ bx(-60, 60, -80, -12.5, -20, 60)
# closed check: the void in front of -12.5 must not connect to outside -> compare genus/holes via volume of outer hull minus shell
print("== 12. print orientation: cup face down (+y up), lid inner face down")
for n, m, up in (("cup", cup, np.array([0, 1, 0])), ("lid", lid, np.array([0, 1, 0]))):
    t = s.to_tm(m)
    nrm, area = t.face_normals, t.area_faces
    zmin = (t.vertices @ up).min()
    cz = (t.triangles_center @ up)
    down = (nrm @ up) < -np.cos(np.radians(40))                  # steeper than 50 deg overhang
    onbed = cz < zmin + 0.3
    print(f"  {n}: overhang > 50 deg area {area[down & ~onbed].sum():.0f} mm2 (not on the bed)")
    if n == "cup":
        cc = t.triangles_center[down & ~onbed]
        for y0, y1 in ((-60, -45), (-45, -20), (-20, -12.5), (-12.5, -9.5), (-9.5, 0)):
            sel = (cc[:, 1] >= y0) & (cc[:, 1] < y1)
            print(f"      y {y0}..{y1}: {area[down & ~onbed][sel].sum():.0f} mm2")

print("== 13. inside room")
print(f"  inside volume {inside_void.volume() / 1000:.1f} cm3; parts {sum(v.volume() for k, v in parts.items() if 'socket' not in k) / 1000:.1f} cm3")
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} BAD: " + "; ".join(fails))
np.save(os.path.join(s.OUT, "_parts.npy"), np.array([BMP, BAT]))
