"""Ppomo skull v17. Written for Ppomo with help from Claude.

The user's conditions, all of them:
  1. stays in when Ppomo is squeezed; comes out when the fingernail notch is lifted. HOW: like a silicone band holding a
     tracker capsule, the soft face opening (the body's own lip: 2.8 mm narrower per side than the head behind it)
     closes over the skull's shoulder. The shoulder is 1.6 mm bigger than the head space behind the lip, only there.
  2. all parts fit WITH their real wires (user's photo: loose in the head space they fit easily). HOW: the inside is
     EMPTY. Only the XIAO is held; battery and BMP280 go in loose (tape if wanted), wires as long as they are.
  3. USB-C at the back surface, charge by taking the skull out; the plug cannot push the board (window + slots + glue).
  4. seals the face (front = v10/v5 cork fit for the v5.1 plate), 2 breathing holes in the back.
  5. ends inside the head space: nothing goes into the neck.
  6. cup + cap, click with pry slots (opens with a fingernail / coin, no metal pin).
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
SNUG = 1.6                                      # shoulder 1.6 mm bigger than the head space behind the lip (tunnel stretches 14% to let go)
_A, _B, _ZC = k.pocket_section(-32.75, 2.3)      # 0.25 mm clear fit -> grow by 0.25 + SNUG
P = dict(A=_A + 0.25 + SNUG, top=_ZC + _B + 0.25 + SNUG, bot=_ZC - _B - 0.25 - SNUG, e=2.3)
Y_S = Y_P1                                      # seam cup | cap = rear end of the plateau
Y_R = -29.5                                     # behind the bulge the skull is back inside the pocket (0.25 clear) by here
Y_BACK = -18.8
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
BMP = (-12.8, 12.8, -43.4, -25.6, BEAM_Z1, BEAM_Z1 + 4.6)        # on the beams
TAPE = 0.3
BAT = (-15.5, 15.5, -46.3, -28.8, BEAM_Z0 - TAPE - 4.3, BEAM_Z0 - TAPE)   # taped under the beams

# ---- joint
T_GAP, T_T, T_L = 0.2, 1.2, 2.0                 # tongue: gap, thickness, length (inside the plateau)
CATCH = 0.3                                     # click bumps catch the cup by this much (v10: 0.4, gap 0.1, no pry slot)


def row(y, A, top, bot, e):
    return (y, A, (top - bot) / 2, e, (top + bot) / 2)


def lerp(r0, r1, t):
    return tuple(a + (b - a) * t for a, b in zip(r0, r1))


def profile():
    sl10 = v10.fit_slices()
    at10 = lambda y: tuple(float(np.interp(y, sl10[:, 0], sl10[:, c])) for c in range(5))
    rP = row(0, P["A"], P["top"], P["bot"], P["e"])
    rows = [tuple(r) for r in sl10 if r[0] <= Y_V10 + 1e-6]
    r0 = at10(Y_V10)

    def fit(y):                                   # largest section inside the pocket (0.25 clear); rounder at the back
        e = 2.3 + 0.7 * float(np.clip((y + 26.0) / 5.0, 0, 1))
        A, B, zc = k.pocket_section(y, e)
        return (y, A, B, e, zc)

    ys = sorted(set(np.round(np.arange(Y_V10 + 0.5, Y_BACK + 1e-6, 0.5), 3)) | {Y_P0, Y_P1, Y_R, Y_BACK, Y_IN})
    back = np.array([fit(y) for y in ys if y >= Y_R - 1e-9])
    for c in (1, 2):                              # smooth the voxel steps (only ever shrink)
        sm = np.convolve(np.pad(back[:, c], 2, mode="edge"), np.ones(5) / 5, mode="valid")
        back[:, c] = np.minimum(back[:, c], sm)
    back[:, 4] = np.convolve(np.pad(back[:, 4], 2, mode="edge"), np.ones(5) / 5, mode="valid")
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
    # XIAO holder on the back wall: socket window + web over the socket (holds it down) + a 2 mm slot at each PCB end
    # corner: ledge under, guide at the side. Nothing over the top corners (the XIAO's buttons sit beside the USB-C).
    # Edge pads start about 2 mm from the USB end, so the slots touch no solder. A drop of hot glue in each slot keeps
    # the plug from pushing the board in.
    for sx in (-1, 1):
        m = lambda t: t if sx > 0 else t.mirror([1, 0, 0])
        x0, x1 = 6.9, HX + 1.6
        cap += m(bx(x0, x1, Y_IN - 2.0, Y_IN + 0.01, PCB_BOT - 1.2, PCB_BOT - 0.1))          # ledge under
        cap += m(bx(HX + 0.15, x1, Y_IN - 2.0, Y_IN + 0.01, PCB_BOT - 1.2, PCB_TOP + 1.0))   # side guide
    return dict(sl=sl, cup=cup, cap=cap, outer=outer, outer_all=outer_all, body=body, cup_in=cup_in, cap_in=cap_in,
                zcP=zcP, rP=rP)


if __name__ == "__main__":
    P_ = build()
    for n in ("cup", "cap"):
        print(n, "pieces", len(P_[n].decompose()), "g", round(P_[n].volume() * 1.24 / 1000, 1))
