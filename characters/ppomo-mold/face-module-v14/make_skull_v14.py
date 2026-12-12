"""
Ppomo face module, VERSION 14: the skull that locks at the NECK.

Why the neck (from the body model, make_hollow_mold.masks()):
  * the face opening is 41.6 x 22 mm with only 4-6 mm of silicone above/below it. Every version up to v13 locked
    there, and every one crept or popped out.
  * the neck hole between the head pocket and the torso is 15 x 16 mm (y -16..-12) with ~21 mm of silicone at the
    sides and ~12 mm above and below: the thickest silicone in the body.
  * v10 pushed a round back (narrowing toward the back) through the neck: the stretched neck squeezed it forward
    like a seed. That is why kids pressing made it pop out.
So: a GROOVE where the neck hole is, a small BULB behind it in the torso. The stretched neck now sits in the groove
and holds the skull back instead of squeezing it out. The sealed area is the groove section (~3 cm2), not the
face (~9 cm2), so the air pushes about a third as hard.

One shell from the face to the bulb (the deep cup). Its back is open; a small SLIDE LID closes it:
  * the lid slides in sideways (x) between the cup's back face and two rail lips: pulling the USB cable pulls the
    board against the lid, and the rails take that force (no snap carries load).
  * the USB-C socket sits in a slot of the lid, the plug pocket on the outside: the cable goes straight in.
  * a small bump keeps the lid from sliding open; push it sideways with a fingernail to open (repair only).
Parts go in through the back opening, one by one (wires attached): BMP280 (flat, lengthwise, at the bottom),
battery (flat, lengthwise, on top), XIAO last (slides in at its height until its far edge sits in the fork).

Front: identical to v10 (the v5.1 face plate glues on it as before; the tunnel part did not stretch the cheeks).
Head: fills the cast's head pocket (0.25 mm clearance), no stretching.

Written for the Ppomo project with help from Claude.
"""
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, OpType
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import make_face_module_v5 as m5          # noqa: E402
import make_face_skull_v10 as v10         # noqa: E402
import make_hollow_mold as hm             # noqa: E402
from make_hollow_mold import mm           # noqa: E402

OUT = HERE
WALL = 1.6
STEP = 0.5
CLEAR = 0.25                              # head part vs cast pocket
# neck lock (body frame): neck hole y -16..-12, 15.2 x 16 mm, z 12.4..28.4
GROOVE = dict(A=13.5, B=9.8, zc=18.75, e=4.0)         # outside 27 x 19.6 (z 8.95..28.55)
BULB = dict(A=16.0, B=10.6, zc=18.75, e=4.0)          # outside 32 x 21.2 (perimeter 94 mm; v10 pushed 90 mm through)
Y_GROOVE0, Y_GROOVE1 = -21.5, -12.5                    # constant section from where the head pocket holds it (-21.5)
#                                                        through the back wall and neck: radial squeeze only, no push forward
Y_BULB0, Y_BULB1 = -10.0, -9.5                         # holding ramp -12.5..-10.0 (3 mm/side over 2.5 mm, ~50 deg),
#                                                        full bulb -10.0..-9.5
BACK = dict(A=15.0, B=10.6, ch=0.6)                    # ch: 45 deg chamfer on the leading back edge                            # back face (lid + rails); -9.5 -> -6.6 is the lead-in taper
#                                                        (1.5 mm/side over 2.9 mm, ~27 deg) so it pushes in through the neck
Y_SEAT = -8.2                                          # cup back face = lid inner face = XIAO PCB end
LID_T = 2.0                                            # rail lips behind the tongues 0.95 mm deep (cable pull)
Y_BACK = Y_SEAT + LID_T                                # -6.2
Y_FRAME = Y_SEAT - 1.6                                 # back frame wall -9.8..-8.2
OPEN_X, OPEN_Z0, OPEN_Z1 = 10.6, 11.2, 26.1            # back opening (parts go through it)
# XIAO nRF52840 Plus (datasheet 21 x 17.8; PCB thickness / socket overhang not measured)
PCB_L, PCB_W, PCB_T = 21.0, 17.8, 1.2
SOCK_W, SOCK_H = 8.94, 3.26
SOCK_OVER = (0.3, 1.5)                                 # socket overhang range the design works for
PCB_TOP = 13.7                                         # XIAO at the bottom (BMP280 and battery above it)
PCB_BOT = PCB_TOP - PCB_T
SOCK_ZC = PCB_TOP + SOCK_H / 2
XIAO = (-PCB_W / 2, PCB_W / 2, Y_SEAT - PCB_L, Y_SEAT, PCB_BOT, PCB_TOP)
XIAO_TOP = (-PCB_W / 2 + 0.4, PCB_W / 2 - 0.4, Y_SEAT - PCB_L + 0.6, Y_SEAT - 1.5, PCB_TOP, PCB_TOP + 2.6)  # shield can, parts
XIAO_BOT_L = (-PCB_W / 2, -PCB_W / 2 + 1.6, Y_SEAT - PCB_L, Y_SEAT, PCB_BOT - 0.8, PCB_BOT)    # solder blobs (edge pins)
XIAO_BOT_R = (PCB_W / 2 - 1.6, PCB_W / 2, Y_SEAT - PCB_L, Y_SEAT, PCB_BOT - 0.8, PCB_BOT)
# battery EEMB LP401730 31 x 17.5 x 4.3 and Adafruit BMP280 25.6 x 17.8 x 4.6, both lengthwise (long side along y)
BMP_Z0 = PCB_TOP + 2.6 + 0.3     # 16.6..21.2 on top of the XIAO
BAT_Z0 = BMP_Z0 + 4.6 + 0.3      # 21.5..25.8 on top of the BMP280


def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def bxt(t):
    return bx(*t)


def sup_pts(A, B, e, zc, y, n=128):
    return v10.sup_pts(A, B, e, zc, y, n)


# ---------------------------------------------------------------- profile
MSK = hm.masks()
_SP, _LO, _H = MSK["space"], MSK["lo"], hm.h


def pocket_section(y, e=3.0):
    """largest superellipse (e) inside the cast pocket at y with CLEAR clearance (v10 method)."""
    j = int(round((y - _LO[1]) / _H))
    sl = _SP[:, j, :]
    din = ndimage.distance_transform_edt(sl) * _H
    i0 = int(round((0 - _LO[0]) / _H))
    zs = MSK["Z"][0, j, :][sl[i0, :]]
    zc = float((zs.min() + zs.max()) / 2)
    k = int(round((zc - _LO[2]) / _H))
    xs = MSK["X"][:, j, 0][sl[:, k]]
    A0, B0 = float(xs.max()), float((zs.max() - zs.min()) / 2)

    def ok(s):
        p = sup_pts(A0 * s, B0 * s, e, zc, y)
        d = ndimage.map_coordinates(din, [(p[:, 0] - _LO[0]) / _H, (p[:, 2] - _LO[2]) / _H], order=1)
        return d.min() >= CLEAR + _H / 2

    a, b = 0.3, 1.0
    for _ in range(25):
        m = (a + b) / 2
        a, b = (m, b) if ok(m) else (a, m)
    return A0 * a, B0 * a, zc


def contain(A, B, zc, e, G):
    """grow (A, B) so the section contains section G (same e)."""
    for _ in range(200):
        p = sup_pts(G["A"], G["B"], G["e"], G["zc"], 0.0, 96)
        v = np.abs(p[:, 0] / A) ** e + np.abs((p[:, 2] - zc) / B) ** e
        if v.max() <= 1.0:
            return A, B
        A, B = A * 1.005, B * 1.005
    return A, B


def profile():
    sl10 = v10.fit_slices()                              # proven v10 front (v5 cork + plate fit)
    rows = [tuple(r) for r in sl10 if r[0] <= -26.0 + 1e-6]
    ys = np.round(np.arange(-25.5, Y_BACK + 1e-6, STEP), 3)
    ys = sorted(set(list(ys) + [Y_SEAT, Y_BACK, Y_FRAME, Y_BULB0, Y_BULB1, Y_BACK - BACK["ch"]]))
    for y in ys:
        if y <= Y_GROOVE0:
            # blend shape (e 3 -> 4) and z-centre into the groove's over -25.5..-21.5; never smaller than the groove
            w = float(np.clip((y - (Y_GROOVE0 - 4.0)) / 4.0, 0, 1))
            e = 3.0 + w
            A, B, zc = pocket_section(y, e)
            zc = zc * (1 - w) + GROOVE["zc"] * w
            A, B = contain(A, B, zc, e, GROOVE)
            rows.append((y, A, B, e, zc))
        elif y <= Y_GROOVE1:
            rows.append((y, GROOVE["A"], GROOVE["B"], GROOVE["e"], GROOVE["zc"]))
        elif y <= Y_BULB0:
            t = (y - Y_GROOVE1) / (Y_BULB0 - Y_GROOVE1)
            rows.append((y, GROOVE["A"] + t * (BULB["A"] - GROOVE["A"]), GROOVE["B"] + t * (BULB["B"] - GROOVE["B"]), BULB["e"], BULB["zc"]))
        elif y <= Y_BULB1 + 1e-6:
            rows.append((y, BULB["A"], BULB["B"], BULB["e"], BULB["zc"]))
        else:                                            # lead-in taper to the back face
            t = (y - Y_BULB1) / (Y_BACK - Y_BULB1)
            c = max(0.0, y - (Y_BACK - BACK["ch"]))                      # chamfer
            rows.append((y, BULB["A"] + t * (BACK["A"] - BULB["A"]) - c, BULB["B"] + t * (BACK["B"] - BULB["B"]) - c, BULB["e"], BULB["zc"]))
    arr = np.array(sorted(rows, key=lambda r: r[0]))
    # light smoothing of the pocket-fit stretch only (voxel steps)
    sel = (arr[:, 0] > -26.0) & (arr[:, 0] < Y_GROOVE0)
    for c in (1, 2):
        sm = ndimage.uniform_filter1d(arr[:, c], 3, mode="nearest")
        arr[sel, c] = np.minimum(sm[sel], arr[sel, c])      # smoothing may only shrink (never push silicone)
    for i in np.where(sel)[0]:                              # ...but never below the groove
        G = dict(GROOVE)
        arr[i, 1], arr[i, 2] = contain(arr[i, 1], arr[i, 2], arr[i, 4], arr[i, 3], G)
    return arr


def loft(sl, inset=0.0, y0=None, y1=None):
    parts = []
    rows = [r for r in sl if (y0 is None or r[0] >= y0 - 1e-6) and (y1 is None or r[0] <= y1 + 1e-6)]
    for a, b in zip(rows[:-1], rows[1:]):
        pa = sup_pts(a[1] - inset, a[2] - inset, a[3], a[4], a[0])
        pb = sup_pts(b[1] - inset, b[2] - inset, b[3], b[4], b[0])
        parts.append(Manifold.hull_points(np.vstack([pa, pb])))
    return Manifold.batch_boolean(parts, OpType.Add)


def rrect_y(w, h, r, y0, y1, zc, xc=0.0):
    cs = CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, JoinType.Round, circular_segments=48)
    return Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([xc, y1, zc])


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.array(mesh.vert_properties)[:, :3], np.array(mesh.tri_verts), process=False)


def to_mf(tm):
    return mm.to_manifold(tm)


# ---------------------------------------------------------------- build
def build():
    sl = profile()
    body = to_mf(trimesh.load(mm.BODY_STL))
    outer_full = loft(sl)
    outer = outer_full ^ body.translate([0, m5.PLATE_T, 0])                      # front follows the face (v10)
    inner = loft(sl, WALL, None, Y_FRAME) ^ body.translate([0, m5.PLATE_T + m5.FRONT, 0])
    shell = outer - inner

    # ---- back: a 1.6 mm frame wall (Y_FRAME..Y_SEAT) with a rectangular opening the parts go through
    cup = shell ^ bx(-60, 60, -80, Y_SEAT, -20, 60)
    cup = cup + ((outer_full - inner) ^ bx(-60, 60, Y_FRAME - 0.01, Y_SEAT, -20, 60))
    cup = cup - bx(-OPEN_X, OPEN_X, Y_FRAME - 1, Y_SEAT + 0.01, OPEN_Z0, OPEN_Z1)
    slab = outer_full ^ bx(-60, 60, Y_SEAT, Y_BACK + 1, -20, 60)
    # lid = band of the slab over the opening (+-0.6), from X_STOP to +x: slides in from +x
    z_l0, z_l1 = OPEN_Z0 - 0.6, OPEN_Z1 + 0.6
    X_STOP = -(OPEN_X + 1.5)
    TONG, CLR = 0.8, 0.25
    Y_T1 = Y_SEAT + 0.8                                    # tongues / channels: Y_SEAT..Y_T1; rail lips behind
    band = bx(X_STOP, 60, Y_SEAT, Y_BACK + 1, z_l0, z_l1)
    XT = OPEN_X                                            # tongues only where the rail lips are thick (|x| <= 10.6)
    tongues = bx(-XT, XT, Y_SEAT, Y_T1, z_l1 - 0.01, z_l1 + TONG) + bx(-XT, XT, Y_SEAT, Y_T1, z_l0 - TONG, z_l0 + 0.01)
    lid = slab ^ (band + tongues)
    rails = (outer_full ^ bx(-60, 60, Y_SEAT - 0.05, Y_BACK + 1, -20, 60)) - (bx(X_STOP - CLR, 60, Y_SEAT - 1, Y_BACK + 1, z_l0 - CLR, z_l1 + CLR) +
                    bx(X_STOP - CLR, 60, Y_SEAT - 1, Y_T1 + CLR, z_l1 - 0.01, z_l1 + TONG + CLR) +
                    bx(X_STOP - CLR, 60, Y_SEAT - 1, Y_T1 + CLR, z_l0 - TONG - CLR, z_l0 + 0.01))
    cup = cup + rails
    lid = lid - (bx(-60, 60, Y_T1, Y_BACK + 1, z_l1 - CLR, z_l1 + 5) + bx(-60, 60, Y_T1, Y_BACK + 1, z_l0 - 5, z_l0 + CLR))
    # detent: 0.3 mm bump on the top tongue near +x (0.05 mm interference past the 0.25 gap), dimple in the channel
    xb = OPEN_X - 1.0
    bump = bx(xb - 1.0, xb + 1.0, Y_SEAT + 0.15, Y_T1 - 0.15, z_l1 + TONG - 0.01, z_l1 + TONG + 0.3)
    lid = lid + (bump ^ slab)
    cup = cup - bx(xb - 1.3, xb + 1.3, Y_SEAT - 0.1, Y_T1 + CLR + 0.1, z_l1 + TONG + CLR - 0.05, z_l1 + TONG + CLR + 0.45)
    in_A, z_in0, z_in1 = OPEN_X, OPEN_Z0, OPEN_Z1

    # ---- USB: slot open at the lid's leading end (-x) through the lid at the socket height; plug pocket outside
    s_z0, s_z1 = PCB_TOP - 0.1, SOCK_ZC + SOCK_H / 2 + 0.2
    lid = lid - bx(-60, SOCK_W / 2 + 0.2, Y_SEAT - 1, Y_BACK + 1, s_z0, s_z1)   # open at the lid's leading (-x) end
    POCK_W, POCK_H = 13.4, 7.4
    pocket_floor = Y_SEAT + SOCK_OVER[0]
    lid = lid - rrect_y(POCK_W, POCK_H, 2.5, pocket_floor, Y_BACK + 1, SOCK_ZC)
    # breathing holes (torso side of the neck seal): two 1.8 mm holes left of the socket
    for xx, zz in ((7.5, z_l1 - 2.0), (-7.5, z_l1 - 2.0)):
        lid = lid - Manifold.cylinder(LID_T + 2, 0.9, 0.9, 24).rotate([-90, 0, 0]).translate([xx, Y_SEAT - 1, zz])
    # fingernail grip: a shallow groove across the lid near +x
    lid = lid - bx(OPEN_X - 3.0, OPEN_X - 2.0, Y_BACK - 0.5, Y_BACK + 1, z_l0 + 0.5, s_z0 - 0.3)

    # ---- fork: push stop for the XIAO far edge, from the front wall, with jaws (lead-in) above/below the PCB
    y_far = XIAO[2]
    post = bx(-2.97, 2.97, -70.0, y_far - 0.3, 0.0, PCB_TOP + 0.6) ^ outer
    slot = bx(-3.5, 3.5, y_far - 0.3, y_far + 2, PCB_BOT - 0.15, PCB_TOP + 0.15)
    lead = Manifold.hull(bx(-3.5, 3.5, y_far - 0.31, y_far - 0.3, PCB_BOT - 0.15, PCB_TOP + 0.15) +
                         bx(-3.5, 3.5, y_far + 0.5, y_far + 0.51, PCB_BOT - 0.5, PCB_TOP + 0.55))
    jaws = bx(-3.0, 3.0, y_far - 1.2, y_far + 0.5, PCB_BOT - 0.55, PCB_TOP + 0.6) - slot - lead
    fork = (post + jaws) ^ outer
    cup = cup + fork
    return dict(sl=sl, cup=cup, lid=lid, outer=outer, outer_full=outer_full, inner=inner, body=body,
                z_l0=z_l0, z_l1=z_l1, X_STOP=X_STOP, in_A=in_A, z_in0=z_in0, z_in1=z_in1, slab=slab,
                fork=fork, jaws=jaws, y_far=y_far)


if __name__ == "__main__":
    P = build()
    print("built")
