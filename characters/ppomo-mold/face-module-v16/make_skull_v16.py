"""Ppomo skull v16 = v15 made as LONG as v10 (v15 stopped at -18.8 and was 9 mm shorter). Written for Ppomo with help from Claude.

v16: the back is the v10 back again (the v5 shell section 41 x 23 to -16, then the v6 dome to -9.5): the shapes that
already went into the real body. Front and bulge as v15. The XIAO moves back so its USB-C is on the v10 back face.


Idea (the user's): like a stopper / an earbud. A round, complete unit. Narrow waist in the face tunnel, a local bulge
right behind it (only y -37.5..-29.5, not the cheeks), round back of the head that does NOT touch the neck.
  * front (y <= -37.5): identical to the printed v10, so the v5.1 face plate (the cork) fits
  * bulge: 2 mm wider per side / 1 mm higher than the pocket at y -34..-31.5 -> the tunnel has to stretch to let go
  * back: inside the pocket with clearance, ends flat at -18.8 (USB-C), nothing pushes it forward
  * two prints: CUP (face .. -31.5, empty shell) and CAP (round back). The cap carries a sled with everything:
    XIAO snaps between two spring beams, BMP280 on top, battery under. No wire crosses the joint.
  * the seam is at the widest place (opening 48 x 26 mm); a real click with pry slots holds the cap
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
Y_V10 = -37.5                                   # up to here: the printed v10 (tunnel + plate fit)
Y_P0, Y_P1 = -34.0, -31.5                       # bulge plateau (constant section: the joint slides in it)
P = dict(A=25.6, top=34.6, bot=5.2, e=2.3)      # pocket there: hw 23.6, top 33.6, bottom 4.8
Y_S = Y_P1                                      # seam cup | cap = rear end of the plateau
Y_R = -29.5                                     # behind the bulge the skull is back inside the pocket (0.25 clear) by here
Y_BACK = -9.5                                   # v10 / v6 length (v15 stopped at -18.8: too short)
Y_IN = Y_BACK - WALL                            # inside of the back wall = XIAO PCB end

# ---- XIAO (21 x 17.8 x 1.2, USB-C 8.94 x 3.26)
PCB_L, PCB_W, PCB_T = 21.0, 17.8, 1.2
SOCK_W, SOCK_H, SOCK_L = 8.94, 3.26, 7.35
SOCK_OVER = (0.3, 1.5)
SOCK_ZC = 19.45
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
BMP = (-12.8, 12.8, -35.0, -17.2, BEAM_Z1, BEAM_Z1 + 4.6)        # on the beams
TAPE = 0.3
BAT = (-15.5, 15.5, -40.0, -22.5, BEAM_Z0 - TAPE - 4.3, BEAM_Z0 - TAPE)   # taped under the beams

# ---- joint
T_GAP, T_T, T_L = 0.2, 1.2, 2.0                 # tongue: gap, thickness, length (inside the plateau)
CATCH = 0.3                                     # click bumps catch the cup by this much (v10: 0.4, gap 0.1, no pry slot)


def row(y, A, top, bot, e):
    return (y, A, (top - bot) / 2, e, (top + bot) / 2)


def lerp(r0, r1, t):
    return tuple(a + (b - a) * t for a, b in zip(r0, r1))


def profile():
    sl10 = v10.fit_slices()          # full v10 (to -9.5)
    at10 = lambda y: tuple(float(np.interp(y, sl10[:, 0], sl10[:, c])) for c in range(5))
    rP = row(0, P["A"], P["top"], P["bot"], P["e"])
    rows = [tuple(r) for r in sl10 if r[0] <= Y_V10 + 1e-6]
    r0 = at10(Y_V10)

    def back_row(y):                              # v10 behind the bulge: v5 shell 41 x 23 to -16, v6 dome to -9.5
        return tuple([y] + [float(np.interp(y, sl10[:, 0], sl10[:, c])) for c in range(1, 5)])

    ys = sorted(set(np.round(np.arange(Y_V10 + 0.5, Y_BACK + 1e-6, 0.5), 3)) | {Y_P0, Y_P1, Y_R, Y_BACK, Y_IN})
    back = np.array([back_row(y) for y in ys if y >= Y_R - 1e-9])
    rR = tuple(back[0])
    for y in ys:
        if y < Y_P0:
            rows.append((y,) + lerp(r0, rP, (y - Y_V10) / (Y_P0 - Y_V10))[1:])
        elif y <= Y_P1:
            rows.append((y,) + rP[1:])
        elif y < Y_R:
            rows.append((y,) + lerp(rP, rR, (y - Y_P1) / (Y_R - Y_P1))[1:])
    rows += [tuple(r) for r in back]
    arr = np.array(sorted(rows, key=lambda r: r[0]))
    for i in np.where(arr[:, 0] > Y_BACK - 1.0)[0]:          # round the back edge r = 1
        d = arr[i, 0] - (Y_BACK - 1.0)
        s_ = 1.0 - np.sqrt(max(1.0 - d * d, 0.0))
        arr[i, 1] -= s_
        arr[i, 2] -= s_
    return arr


def loft(rows):
    parts = []
    for a, b in zip(rows[:-1], rows[1:]):
        pa = sup_pts(a[1], a[2], a[3], a[4], a[0])
        pb = sup_pts(b[1], b[2], b[3], b[4], b[0])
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
    rP = row(0, P["A"], P["top"], P["bot"], P["e"])
    zcP = rP[4]
    prows = lambda d, y0, y1: [(y0, rP[1] - d, rP[2] - d, rP[3], rP[4]), (y1, rP[1] - d, rP[2] - d, rP[3], rP[4])]

    # ---------------- CUP: face .. seam, wall 1.6, empty
    cup_in = loft(inset(sl, WALL, None, Y_S + 0.5)) ^ body.translate([0, m5.PLATE_T + m5.FRONT, 0])
    cup = (outer ^ bx(-60, 60, -80, Y_S, -20, 60)) - cup_in

    # ---------------- CAP: seam .. back. Wall 1.6, thicker ring at the seam that carries the tongue
    t_in = WALL + T_GAP + T_T                                        # 3.0
    ring = lambda y: t_in if y <= Y_S + 1.4 else max(WALL, t_in - (y - (Y_S + 1.4)))
    corners = bx(-60, -12.5, -60, 0, -20, 12.5) + bx(12.5, 60, -60, 0, -20, 12.5)     # the battery's lower corners pass here
    cap_in = loft(inset(sl, ring, Y_S - 0.5, Y_IN)) + (loft(inset(sl, WALL, Y_S - 0.5, Y_IN)) ^ corners)
    # under the pry slots the ring is 0.6 mm thicker (the rim is steep there: 1.6 mm measured radially is only 0.8 mm of wall)
    pz = bx(-60, -8, -60, 0, zcP + 3.5, zcP + 10.5) + bx(8, 60, -60, 0, zcP + 3.5, zcP + 10.5)
    cap_in = (cap_in - pz) + (loft(inset(sl, lambda y: ring(y) + 0.6 * float(np.clip((Y_S + 3.4 - y) / 0.6, 0, 1)), Y_S - 0.5, Y_IN)) ^ pz)
    cap = (outer_all ^ bx(-60, 60, Y_S, 0, -20, 60)) - cap_in
    tongue = loft(prows(WALL + T_GAP, Y_S - T_L, Y_S + 0.05)) - loft(prows(t_in - 0.02, Y_S - T_L - 1, Y_S + 0.2))
    cap += tongue - corners
    # room for the battery's rear lower corners: 0.6 mm around it, the wall there stays >= 1.0 mm
    cap -= (bx(BAT[0] - 0.6, BAT[1] + 0.6, Y_S - T_L - 1, BAT[3] + 0.6, BAT[4] - 0.6, BAT[5]) ^ corners
            ^ loft(inset(sl, 1.0, Y_S - T_L - 1.5, Y_IN)))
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
        cap -= bx(x0, x1, Y_S - 0.01, Y_S + 1.0, zcP + 4.5, zcP + 9.5) ^ (outer_all - loft(inset(sl, 1.4, Y_S - 1, Y_S + 2)))

    # back wall: plug pocket (outer 1.0 mm) + socket window in a 0.6 mm web (holds the socket top) + 2 vents
    cap -= rrect_y(13.4, 7.4, 2.5, Y_IN + 0.6, Y_BACK + 1, SOCK_ZC)
    cap -= bx(-SOCK_W / 2 - 0.2, SOCK_W / 2 + 0.2, Y_IN - 0.1, Y_IN + 0.61, PCB_TOP - 0.2, SOCK_TOP + 0.25)
    for xx in (-4.0, 4.0):
        cap -= Manifold.cylinder(WALL + 2, 1.0, 1.0, 24).rotate([-90, 0, 0]).translate([xx, Y_IN - 1, 13.6])
    sled = Manifold()
    for sx in (-1, 1):
        m = lambda t: t if sx > 0 else t.mirror([1, 0, 0])
        # ledge under each PCB end corner (z support at the socket end)
        sled += m(bx(6.9, BEAM_X0, Y_IN - 0.8, Y_IN + 0.01, PCB_BOT - 1.2, PCB_BOT - 0.15))
        # spring beam with a wire gate (battery leads pass under it)
        beam = bx(BEAM_X0, BEAM_X1, Y_TIP, Y_IN + 0.3, BEAM_Z0, BEAM_Z1) - bx(BEAM_X0 - 1, BEAM_X1 + 1, -36.0, -32.0, BEAM_Z0 - 1, PCB_BOT - 0.3)
        sled += m(beam)
        # hook at the tip: stop in front of the far corner + lips under and over it (C pocket), ramped for printing
        sled += m(bx(HOOK_X, BEAM_X0 + 0.01, Y_TIP, Y_FAR - STOP_GAP, PCB_BOT - 1.2, PCB_TOP + 1.2))
        for z0, z1 in ((PCB_BOT - 1.2, PCB_BOT - 0.15), (PCB_TOP + 0.15, PCB_TOP + 1.2)):
            sled += m(bx(HOOK_X, BEAM_X0 + 0.01, Y_FAR - STOP_GAP - 0.01, Y_FAR + 0.6, z0, z1))
            sled += m(wedge_x(HOOK_X, BEAM_X0 + 0.01, Y_FAR + 0.6, Y_FAR + 0.6 + (BEAM_X0 - HOOK_X), z0, z1))
        # side pad (x location of the far corner)
        sled += m(bx(HX + 0.2, BEAM_X0 + 0.01, Y_TIP, Y_FAR + 1.5, PCB_BOT - 0.15, PCB_TOP + 0.15))
        sled += m(wedge_x(HX + 0.2, BEAM_X0 + 0.01, Y_FAR + 1.5, Y_FAR + 1.5 + (BEAM_X0 - HX - 0.2), PCB_BOT - 0.15, PCB_TOP + 0.15))
        # lead-in chamfer on the upper lip (the PCB corner pushes the beam aside when pressed down)
        zt = PCB_TOP + 1.2
        ch = Manifold.extrude(CrossSection([[(HOOK_X - 0.1, zt + 0.1), (HOOK_X - 0.1, zt - 0.9), (HOOK_X + 0.9, zt + 0.1)]]), 6.0)
        ch = ch.rotate([90, 0, 0]).translate([0, Y_FAR + 3.0, 0])
        sled -= m(ch)
    cap += sled ^ outer_all
    return dict(sl=sl, cup=cup, cap=cap, outer=outer, outer_all=outer_all, body=body, cup_in=cup_in, cap_in=cap_in,
                zcP=zcP, rP=rP)


if __name__ == "__main__":
    P_ = build()
    for n in ("cup", "cap"):
        print(n, "pieces", len(P_[n].decompose()), "g", round(P_[n].volume() * 1.24 / 1000, 1))
