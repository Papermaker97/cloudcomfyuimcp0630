"""Ppomo skull v18 = v10 updated. Written for Ppomo with help from Claude.

  * size and length of v10 (face .. -9.5, 42 mm); smooth surface (the v10 voxel steps are smoothed out)
  * only the middle bulges (y -40..-26, peak 48.7 x 30.8 at -33) so the face opening closes over it like a stopper
  * long front CUP (face .. -16), empty inside: battery, BMP280 and the soldered wires go in loose
  * short round dome CAP (-16 .. -9.5) like the back of an earbud; the XIAO sits in two corner slots on its back
    wall (a drop of hot glue in each) and its USB-C opens straight out of the dome's back face, nothing in front of it
  * the seam has a V groove all round and a deeper notch at each side for a fingernail; light click (0.2 mm)
Body frame: face at y -54, +y to the back, z up. Units mm.
"""
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, OpType

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "face-module-v14"))
os.chdir(ROOT)
import make_skull_v14 as k   # noqa: E402  (helpers: pocket fit, superellipse points, masks)

m5, v10, hm, mm = k.m5, k.v10, k.hm, k.mm
bx, bxt, rrect_y, to_mf, sup_pts = k.bx, k.bxt, k.rrect_y, k.to_mf, k.sup_pts
OUT = HERE
WALL = 1.6

# ---- outside
Y_V10 = -39.0                                   # up to here: the printed v10 (tunnel + plate fit), smoothed
BUMP = (-40.0, -26.0, -33.0)                    # middle bulge: from, to, peak
_A, _B, _ZC = k.pocket_section(-32.75, 2.3)
# how far the bulge goes past the head space: sides, top, bottom (mm). Printed v18: 1.6 / 1.6 / 1.6.
# Variants (user: bulge a bit too big on top and sides): SKULL_BULGE="1.1,1.1,1.6" (slightly smaller), "0.6,0.6,1.6" (much smaller)
BULGE_SIDE, BULGE_TOP, BULGE_BOT = (float(v) for v in os.environ.get("SKULL_BULGE", "1.6,1.6,1.6").split(","))
P = dict(A=_A + 0.25 + BULGE_SIDE, top=_ZC + _B + 0.25 + BULGE_TOP, bot=_ZC - _B - 0.25 - BULGE_BOT, e=2.3)   # peak section
Y_S = -16.0                                     # seam: long cup | short dome cap
# SKULL_CAP_EXT (mm): make the dome cap deeper. The back keeps the v10 end section (about 29 x 14) and runs
# straight back by this much; the cup and the seam do not change, so only the cap is reprinted.
CAP_EXT = float(os.environ.get("SKULL_CAP_EXT", "0"))
Y_BACK = -9.5 + CAP_EXT                         # v10 length (+ the cap extension)
Y_IN = Y_BACK - WALL                            # inside of the back wall = XIAO PCB end

# ---- XIAO (21 x 17.8 x 1.2, USB-C 8.94 x 3.26)
PCB_L, PCB_W, PCB_T = 21.0, 17.8, 1.2
SOCK_W, SOCK_H, SOCK_L = 8.94, 3.26, 7.35
SOCK_OVER = (0.3, 1.5)
SOCK_ZC = 17.5                                  # centre of the v10 back face
PCB_TOP = SOCK_ZC - SOCK_H / 2
PCB_BOT = PCB_TOP - PCB_T
SOCK_TOP = PCB_TOP + SOCK_H
Y_FAR = Y_IN - PCB_L
HX = PCB_W / 2
XIAO = (-HX, HX, Y_FAR, Y_IN, PCB_BOT, PCB_TOP)
XIAO_TOP = (-7.6, 7.6, Y_FAR + 0.6, Y_IN - 1.5, PCB_TOP, PCB_TOP + 2.6)            # parts / shield can
PINS = [(sx * 7.3 if sx > 0 else -HX, HX if sx > 0 else -7.3, Y_FAR + 2.0, Y_IN - 2.0, PCB_BOT - 0.8, PCB_TOP + 0.8)
        for sx in (-1, 1)]                                                          # edge pins: solder both sides

# ---- sled on the cap
BEAM_X0, BEAM_X1 = 9.6, 11.6                    # two spring beams beside the PCB
BEAM_Z0, BEAM_Z1 = PCB_BOT - 1.37, SOCK_TOP + 0.22   # top 0.2 above the socket: the BMP280 may sit over it
STOP_GAP = 0.25
Y_TIP = Y_FAR - STOP_GAP - 1.6
HOOK_X = 8.1                                    # hooks reach 0.8 mm over the PCB far corners
BMP = (-9.7, 8.3, -45.5, -19.7, 8.5, 13.3)          # one way it fits (found by check_v18): under the XIAO, long side along y
TAPE = 0.3
BAT = (-17.7, 13.3, -40.7, -23.3, 19.0, 23.3)        # one way it fits: over the XIAO

# ---- joint
T_GAP, T_T, T_L = 0.2, 1.2, 2.0                 # tongue: gap, thickness, length (inside the plateau)
CATCH = 0.2                                     # click bumps catch the cup by this much (v10: 0.4, gap 0.1, no pry slot)


def row(y, A, top, bot, e):
    return (y, A, (top - bot) / 2, e, (top + bot) / 2)


def lerp(r0, r1, t):
    return tuple(a + (b - a) * t for a, b in zip(r0, r1))


def profile(bump=True):
    """v10 smoothed (no voxel steps) + a smooth bulge in the middle only."""
    sl10 = v10.fit_slices()
    ys = np.round(np.arange(sl10[0, 0], Y_BACK + 1e-6, 0.5), 3)
    arr = np.array([[y] + [float(np.interp(y, sl10[:, 0], sl10[:, c])) for c in range(1, 5)] for y in ys])
    keep = arr[:, 0] <= -49.0                        # the v5 cork + plate fit stays exactly as printed
    from scipy.ndimage import gaussian_filter1d
    for c in (1, 2, 3, 4):
        sm = gaussian_filter1d(arr[:, c], 3.0, mode="nearest")      # sigma 1.5 mm
        w = np.clip((arr[:, 0] + 49.0) / 3.0, 0, 1)
        w = w * w * (3 - 2 * w)                                     # smooth blend over -49..-46 (the cork's own curve)
        arr[:, c] = np.where(keep, arr[:, c], arr[:, c] * (1 - w) + sm * w)
    # the bulge: cos^2 bell from BUMP[0] to BUMP[1], growing the section to P at the peak
    y0, y1, yp = BUMP
    i = np.argmin(np.abs(arr[:, 0] - yp))
    dA = P["A"] - arr[i, 1]
    dTop = P["top"] - (arr[i, 4] + arr[i, 2])
    dBot = (arr[i, 4] - arr[i, 2]) - P["bot"]
    for j, y in enumerate(arr[:, 0]):
        if bump and y0 < y < y1:
            t = (y - y0) / (yp - y0) if y < yp else (y1 - y) / (y1 - yp)
            g = np.sin(np.pi / 2 * t) ** 2
            top, bot = arr[j, 4] + arr[j, 2] + dTop * g, arr[j, 4] - arr[j, 2] - dBot * g
            arr[j, 1] += dA * g
            arr[j, 2], arr[j, 4] = (top - bot) / 2, (top + bot) / 2
            arr[j, 3] = arr[j, 3] * (1 - g) + P["e"] * g
    # top hump: SKULL_TOP_HUMP scales how far the top rises above the straight line from y -42 to -20
    # (1 = as printed; 0.5 = half: the top no longer lifts the face opening; bottom and sides stay)
    hump = float(os.environ.get("SKULL_TOP_HUMP", "1.0"))
    if hump != 1.0:
        ya, yb = -42.0, -20.0
        ta = float(np.interp(ya, arr[:, 0], arr[:, 4] + arr[:, 2]))
        tb = float(np.interp(yb, arr[:, 0], arr[:, 4] + arr[:, 2]))
        for j, y in enumerate(arr[:, 0]):
            if ya < y < yb:
                top, bot = arr[j, 4] + arr[j, 2], arr[j, 4] - arr[j, 2]
                base = ta + (tb - ta) * (y - ya) / (yb - ya)
                u = min(y - ya, yb - y) / 5.0                    # fade in/out over 5 mm: no kink at the ends
                w = 1.0 if u >= 1 else u * u * (3 - 2 * u)
                top = base + (1 - (1 - hump) * w) * (top - base)
                arr[j, 2], arr[j, 4] = (top - bot) / 2, (top + bot) / 2
    for j in np.where(arr[:, 0] > Y_BACK - 1.0)[0]:             # round the back edge r = 1
        d = arr[j, 0] - (Y_BACK - 1.0)
        q = 1.0 - np.sqrt(max(1.0 - d * d, 0.0))
        arr[j, 1] -= q
        arr[j, 2] -= q
    return arr


def loft(rows):
    parts = []
    for a, b in zip(rows[:-1], rows[1:]):
        pa = sup_pts(a[1], a[2], a[3], a[4], a[0], 192)
        pb = sup_pts(b[1], b[2], b[3], b[4], b[0], 192)
        parts.append(Manifold.hull_points(np.vstack([pa, pb])))
    return Manifold.batch_boolean(parts, OpType.Add)


def inset(arr, d, y0=None, y1=None):
    """rows with the section made smaller by d (d may be a function of y), cut to y0..y1 (rows added at the ends)."""
    ys = set(arr[:, 0])
    for yy in (y0, y1):
        if yy is not None:
            ys.add(yy)
    out = []
    for y in sorted(ys):
        if (y0 is not None and y < y0 - 1e-9) or (y1 is not None and y > y1 + 1e-9):
            continue
        r = [float(np.interp(y, arr[:, 0], arr[:, c])) for c in range(5)]
        dd = d(y) if callable(d) else d
        out.append((y, r[1] - dd, r[2] - dd, r[3], r[4]))
    return out


def wedge_x(x0, x1, ya, yb, z0, z1):
    """block x0..x1 (x1 = the beam face) that is full from ya forward and ramps to nothing at yb (> ya): prints
    without support with the cap standing on its back face."""
    full = bx(min(x0, x1), max(x0, x1), ya - 0.01, ya, z0, z1)
    edge = bx(x1 - 0.01 if x1 > x0 else x1, x1 if x1 > x0 else x1 + 0.01, yb - 0.01, yb, z0, z1)
    return Manifold.hull(full + edge)


def build():
    sl = profile()
    body = to_mf(trimesh.load(mm.BODY_STL))
    outer_all = loft(sl)
    outer = outer_all ^ body.translate([0, m5.PLATE_T, 0])
    rP = (0.0,) + tuple(float(np.interp(Y_S, sl[:, 0], sl[:, c])) for c in range(1, 5))   # section at the seam
    zcP = rP[4]
    prows = lambda d, y0, y1: [(y0, rP[1] - d, rP[2] - d, rP[3], rP[4]), (y1, rP[1] - d, rP[2] - d, rP[3], rP[4])]

    # ---------------- CUP: face .. seam, wall 1.6, empty
    cup_in = loft(inset(sl, WALL, None, Y_S + 0.5)) ^ body.translate([0, m5.PLATE_T + m5.FRONT, 0])
    cup = (outer ^ bx(-60, 60, -80, Y_S, -20, 60)) - cup_in

    # ---------------- CAP: seam .. back. Wall 1.6, thicker ring at the seam that carries the tongue
    t_in = WALL + T_GAP + T_T                                        # 3.0
    ring = lambda y: t_in if y <= Y_S + 1.4 else max(WALL, t_in - (y - (Y_S + 1.4)))
    cap_in = loft(inset(sl, ring, Y_S - 0.5, Y_IN))
    # under the pry slots the ring is 0.6 mm thicker (the rim is steep there: 1.6 mm measured radially is only 0.8 mm of wall)
    pz = bx(-60, -8, -60, 0, zcP + 3.5, zcP + 10.5) + bx(8, 60, -60, 0, zcP + 3.5, zcP + 10.5)
    cap_in = (cap_in - pz) + (loft(inset(sl, lambda y: ring(y) + 0.6 * float(np.clip((Y_S + 3.4 - y) / 0.6, 0, 1)), Y_S - 0.5, Y_IN)) ^ pz)
    cap = (outer_all ^ bx(-60, 60, Y_S, Y_BACK + 2, -20, 60)) - cap_in
    tongue = loft(prows(WALL + T_GAP, Y_S - T_L, Y_S + 0.05)) - loft(prows(t_in - 0.02, Y_S - T_L - 1, Y_S + 0.2))
    cap += tongue
    # click bumps (left / right, 6 mm tall): long ramp going in, steep catch; recess in the cup wall;
    # a pry slot at the seam above each bump (coin / flat blade) to open it again
    h = T_GAP + CATCH
    for sx in (-1, 1):
        xo = rP[1] - WALL - T_GAP                                    # tongue outer face at z = zcP
        pts = [(xo - 0.2, Y_S - 1.9), (xo + h, Y_S - 1.3), (xo + h, Y_S - 1.0), (xo - 0.2, Y_S - 0.75)]
        cs = CrossSection([pts])
        cs = cs if cs.area() > 0 else CrossSection([pts[::-1]])
        b = Manifold.extrude(cs, 6.0).translate([0, 0, zcP - 3.0])
        cap += b if sx > 0 else b.mirror([1, 0, 0])
        rc = [(xo - 0.3, Y_S - 2.1), (xo + h + 0.15, Y_S - 1.5), (xo + h + 0.15, Y_S - 0.92), (xo - 0.3, Y_S - 0.65)]
        cr = CrossSection([rc])
        cr = cr if cr.area() > 0 else CrossSection([rc[::-1]])
        r = Manifold.extrude(cr, 6.8).translate([0, 0, zcP - 3.4])
        cup -= r if sx > 0 else r.mirror([1, 0, 0])
        x0, x1 = sorted((sx * 10.0, sx * 40))
        # fingernail notch at each side (above the click): 1.0 mm long into the cap, 1.4 mm deep
        cap -= bx(x0, x1, Y_S - 0.01, Y_S + 1.0, zcP + 4.5, zcP + 9.5) ^ (outer_all - loft(inset(sl, 1.4, Y_S - 1, Y_S + 2)))
    # V groove all round the seam (1.6 wide, 0.8 deep): a fingernail finds the seam anywhere
    sec = lambda y: [float(np.interp(y, sl[:, 0], sl[:, c])) for c in range(1, 5)]
    vrows = []
    for y, dd in ((Y_S - 1.1, -0.3), (Y_S, 0.8), (Y_S + 1.1, -0.3)):
        A_, B_, e_, zc_ = sec(y)
        vrows.append((y, A_ - dd, B_ - dd, e_, zc_))
    vg = bx(-60, 60, Y_S - 1.1, Y_S + 1.1, -20, 60) - loft(vrows)
    cup -= vg
    cap -= vg

    # back wall: plug pocket (outer 1.0 mm) + socket window in a 0.6 mm web (holds the socket top) + 2 vents
    cap -= rrect_y(13.4, 7.4, 2.5, Y_IN + 0.6, Y_BACK + 1, SOCK_ZC)
    cap -= bx(-SOCK_W / 2 - 0.2, SOCK_W / 2 + 0.2, Y_IN - 0.1, Y_IN + 0.61, PCB_TOP - 0.2, SOCK_TOP + 0.25)
    for xx in (-4.0, 4.0):
        cap -= Manifold.cylinder(WALL + 2, 1.0, 1.0, 24).rotate([-90, 0, 0]).translate([xx, Y_IN - 1, 13.6])
    # XIAO holder on the back wall: socket window + web over the socket (holds it down) + a 2 mm slot at each PCB end
    # corner: ledge under, guide at the side. Nothing over the top corners (the XIAO's buttons sit beside the USB-C).
    # Edge pads start about 2 mm from the USB end, so the slots touch no solder. A drop of hot glue in each slot keeps
    # the plug from pushing the board in.
    for sx in (-1, 1):
        m = lambda t: t if sx > 0 else t.mirror([1, 0, 0])
        x0, x1 = 6.9, HX + 1.6
        cap += m(bx(x0, x1, Y_IN - 2.0, Y_IN + 0.01, PCB_BOT - 1.2, PCB_BOT - 0.1))          # ledge under
        cap += m(bx(HX + 0.15, x1, Y_IN - 2.0, Y_IN + 0.01, PCB_BOT - 1.2, PCB_TOP + 1.0))   # side guide
    cup = max(cup.decompose(), key=lambda m_: m_.volume())          # drop zero-volume slivers
    cap = max(cap.decompose(), key=lambda m_: m_.volume())
    return dict(sl=sl, cup=cup, cap=cap, outer=outer, outer_all=outer_all, body=body, cup_in=cup_in, cap_in=cap_in,
                zcP=zcP, rP=rP)


if __name__ == "__main__":
    P_ = build()
    for n in ("cup", "cap"):
        print(n, "pieces", len(P_[n].decompose()), "g", round(P_[n].volume() * 1.24 / 1000, 1))
