"""
Ppomo face cap, VERSION 6: a new back cap for the UNCHANGED v5 shell (face-shell-v5.stl) and v5.1 face plate.

What changed from the v5 cap (one of its snap tabs broke):
  * SNAP TABS THAT DO NOT BREAK. The v5 tab was 7 mm long from the bump to its root and bent 0.85 mm:
    about 1.8 % strain across the print layers, more than PLA's layer bond takes. Now the tab runs
    through slots in the collar and lip and grows out of the dome wall: 10.4 mm long, it bends 0.6 mm,
    with a fillet at the root: about 0.8 % strain. The bump has a gentle front ramp (about 37 deg, an
    easy push and a clear click) and a steep back face (about 64 deg, it holds).
  * DOME BACK. A rounded cone section, 7 mm deep, instead of the flat plate: the back of the module goes into
    the silicone pocket nose first, and there is more room inside. Printed on its flat back face, every
    slope is 48 deg or less, so no supports.
  * USB-C THAT STAYS PUT, EASY FOR KIDS. The XIAO stays where it is (the shell's stop finger stops it
    when a plug is pushed in). The cap grips the board's end (both sides, above and below, last 1.5 mm)
    and a rounded tunnel 13.4 x 7.4 mm with a funnel mouth leads the plug straight into the socket: put
    the cable near the hole and push, it slides in. The board's end rests on the tunnel and the clamps,
    so pulling the cable out does not drag the board.
  * BREATHING HOLES for the pressure sensor: 4 x 2.2 mm in the back face and 2 x 2.5 mm on top of the
    dome, besides the USB tunnel (which is open to the inside too).

  python make_face_cap_v6.py  ->  face-module-v6/face-cap-v6.stl (+ preview, body-frame copy)
Print: flat back face on the bed (as exported), no supports. PETG best (bends without cracking), PLA OK.
4 walls, 0.2 mm layers.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

import make_mold_v1 as v1
import make_face_module_v5 as m5
from make_hollow_mold import mm, sk, prism_y, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v6")
Z = sk.WIN_Z
box = m5.box
Y_BACK, Y_CAP_IN = m5.Y_BACK, m5.Y_CAP_IN            # -17.5 (shell's back face), -19.5 (board end / socket face)
AI_BACK, BI_BACK = m5.AI_BACK, m5.BI_BACK            # 18.5 x 9.5: inside of the shell at the back
WIN_Y = m5.WIN_Y                                      # the shell's snap windows (-28.0 .. -25.4)

# collar (inside the shell) and lip (on the shell's back face): as v5, but hollow
COL_A, COL_B = AI_BACK - m5.CAP_GAP, BI_BACK - m5.CAP_GAP          # 18.25 x 9.25
IN_A, IN_B = 16.65, 7.65                                            # inside of the collar (1.6 mm wall)
LIP_A, LIP_B = sk.WIN_A + m5.SEAL - 0.6, sk.WIN_B + m5.SEAL - 0.6   # 19.9 x 10.9
Y_LIP = Y_BACK + m5.LIP_T                                           # -16.3
# dome
DOME_H, DOME_W = 7.0, 1.6
Y_END = Y_LIP + DOME_H                                              # -9.3: flat back face
END_A, END_B, POW = 13.9, 6.3, 1.3
# snap tabs
TAB_T, TAB_W = 1.0, 6.0
TAB_X1 = AI_BACK - m5.TAB_GAP                                       # 17.95 outer face of the tab
TAB_X0 = TAB_X1 - TAB_T
BUMP = 1.15                                                         # bump top at 19.10: 0.6 mm into the 2 mm wall
SLOT_X, SLOT_Z = 16.5, TAB_W / 2 + 0.5
# USB-C
UZ = m5.USBC[4] + (m5.USBC[5] - m5.USBC[4]) / 2                    # socket centre height
TUN_W, TUN_H, TUN_R, TUN_T = 13.4, 7.4, 3.0, 1.2                    # inside of the tunnel (plug overmold: <= 12.35 x 6.5 per spec)
FUNNEL = 1.5
BOARD_Z0, BOARD_Z1 = m5.XIAO[4], m5.XIAO[5]
GRIP = 1.5                                                          # how far the clamps hold the board's end


def a_out(u):
    return LIP_A - (LIP_A - END_A) * (np.clip(u, 0, DOME_H) / DOME_H) ** POW


def b_out(u):
    return LIP_B - (LIP_B - END_B) * (np.clip(u, 0, DOME_H) / DOME_H) ** POW


def slope(u, d):
    u = np.clip(u, 1e-6, DOME_H)
    return d * POW * (u / DOME_H) ** (POW - 1) / DOME_H


def a_in(u):
    return np.minimum(a_out(u) - DOME_W * np.sqrt(1 + slope(u, LIP_A - END_A) ** 2), IN_A + u)


def b_in(u):
    return np.minimum(b_out(u) - DOME_W * np.sqrt(1 + slope(u, LIP_B - END_B) ** 2), IN_B + u)


def swept(fa, fb, y0, y1, step=0.25):
    """a superellipse section swept along y from y0 to y1, its half-sizes fa(u), fb(u) with u = y - Y_LIP."""
    n = max(1, int(round((y1 - y0) / step)))
    cs = CrossSection([superellipse(1.0, 1.0, sk.WIN_E, 192).tolist()])
    m = Manifold.extrude(cs, y1 - y0, n - 1).rotate([-90, 0, 0]).mirror([0, 0, 1]).translate([0, y0, Z])

    def warp(v):
        v = np.array(v, dtype=np.float64)
        u = v[:, 1] - Y_LIP
        v[:, 0] *= fa(u)
        v[:, 2] = Z + (v[:, 2] - Z) * fb(u)
        return v

    return m.warp_batch(warp)


def rrect_y(w, h, r, y0, y1, zc):
    cs = CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, JoinType.Round, circular_segments=48)
    return Manifold.extrude(cs, y1 - y0).rotate([-90, 0, 0]).mirror([0, 0, 1]).translate([0, y0, zc])


def bump_wedge(s):
    x0, x1 = TAB_X1, TAB_X1 + BUMP
    w0, w1 = WIN_Y
    pts = [(x0 - 0.3, w0 - 0.6), (x0, w0 - 0.6), (x1, w0 + 0.9), (x1, w1 - 0.6), (x0, w1 - 0.05), (x0 - 0.3, w1 - 0.05)]
    w = Manifold.extrude(CrossSection([pts]), TAB_W).translate([0, 0, Z - TAB_W / 2])
    return w if s > 0 else w.mirror([1, 0, 0])


def root_fillet(s):
    pts = [(TAB_X0, Y_LIP + 0.5), (TAB_X0, Y_LIP - 2.0), (TAB_X0 - 0.6, Y_LIP + 0.5)]
    pts = pts if CrossSection([pts]).area() > 0 else pts[::-1]
    w = Manifold.extrude(CrossSection([pts]), TAB_W).translate([0, 0, Z - TAB_W / 2])
    return w if s > 0 else w.mirror([1, 0, 0])


def build():
    collar = prism_y(COL_A, COL_B, Y_CAP_IN, Y_BACK) - prism_y(IN_A, IN_B, Y_CAP_IN - 1, Y_BACK + 0.01)
    lip = prism_y(LIP_A, LIP_B, Y_BACK, Y_LIP) - prism_y(IN_A, IN_B, Y_BACK - 1, Y_LIP + 0.01)
    dome_out = swept(a_out, b_out, Y_LIP, Y_END)
    dome_in = swept(a_in, b_in, Y_LIP - 0.01, Y_END - DOME_W)
    cap = collar + lip + (dome_out - dome_in)
    envelope = prism_y(COL_A, COL_B, Y_CAP_IN, Y_BACK) + prism_y(LIP_A, LIP_B, Y_BACK, Y_LIP) + dome_out

    # slots so the tabs can bend, then the tabs (rooted in the dome wall at y = Y_LIP)
    for s in (-1, 1):
        x0, x1 = sorted((s * SLOT_X, s * 30.0))
        cap -= box((x0, x1, Y_CAP_IN - 1, Y_LIP, Z - SLOT_Z, Z + SLOT_Z))
    for s in (-1, 1):
        x0, x1 = sorted((s * TAB_X0, s * TAB_X1))
        cap += box((x0, x1, WIN_Y[0] - 0.7, Y_LIP + 0.5, Z - TAB_W / 2, Z + TAB_W / 2))
        cap += bump_wedge(s) + root_fillet(s)

    # USB-C tunnel: from the socket face to the back face, funnel mouth
    tun_out = rrect_y(TUN_W + 2 * TUN_T, TUN_H + 2 * TUN_T, TUN_R + TUN_T, Y_CAP_IN, Y_END, UZ)
    cap += tun_out ^ envelope
    # ribs above and below the tunnel to the dome wall
    for zz in ((UZ + TUN_H / 2, Z + 20), (Z - 20, UZ - TUN_H / 2)):
        cap += box((-0.6, 0.6, Y_BACK - 1.0, Y_END, zz[0], zz[1])) ^ envelope
    # board-end clamps, both sides: under, beside, and (only at the outer edge) over the board
    for s in (-1, 1):
        x0, x1 = sorted((s * (TUN_W / 2 + TUN_T - 0.2), s * 10.3))
        blk = box((x0, x1, Y_CAP_IN - GRIP, Y_BACK, Z - 4.0, Z - 0.6))
        blk -= box((-9.1, 9.1, Y_CAP_IN - GRIP - 1, Y_CAP_IN + 0.05, BOARD_Z0 - 0.15, BOARD_Z1 + 0.15))      # the board slot
        x0, x1 = sorted((0.0, s * 8.3))
        blk -= box((x0, x1, Y_CAP_IN - GRIP - 1, Y_CAP_IN + 0.05, BOARD_Z1, Z + 1))                           # no top ledge over the parts
        cap += blk
        # 45 deg gusset under the clamp (it would hang in the air when printed on the back face)
        gx = s * (TUN_W / 2 + TUN_T - 0.2)
        pts = [(gx, Y_BACK), (s * 10.3, Y_BACK), (gx, Y_BACK + (10.3 - abs(gx)))]
        pts = pts if CrossSection([pts]).area() > 0 else pts[::-1]
        cap += Manifold.extrude(CrossSection([pts]), 3.4).translate([0, 0, Z - 4.0])
    hole = rrect_y(TUN_W, TUN_H, TUN_R, Y_CAP_IN - GRIP - 2, Y_END + 1, UZ)
    mouth = Manifold.hull(rrect_y(TUN_W, TUN_H, TUN_R, Y_END - FUNNEL, Y_END - FUNNEL + 0.01, UZ) +
                          rrect_y(TUN_W + 2 * FUNNEL, TUN_H + 2 * FUNNEL, TUN_R + FUNNEL, Y_END, Y_END + 0.5, UZ))
    cap -= hole + mouth

    # breathing holes: 4 in the back face (along y), 2 on top of the dome (along z)
    for sx in (-1, 1):
        for dz in (-2.0, 2.0):
            cap -= Manifold.cylinder(6, 1.1, 1.1, 32).rotate([-90, 0, 0]).translate([sx * 10.2, Y_END - 4, Z + dz])
        cap -= Manifold.cylinder(12, 1.25, 1.25, 32).translate([sx * 4.0, Y_LIP + 3.2, UZ + TUN_H / 2 + 0.5])
    return cap


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cap = build()
    shell = mm.to_manifold(trimesh.load(os.path.join(HERE, "face-module-v5", "_shell-body-frame.stl")))
    ok = True

    def check(name, v, want=0.05):
        global ok
        good = v <= want
        ok &= good
        print(f"  {name}: {v:.2f} mm3", "OK" if good else "FAIL")

    print("cap one piece:", len(cap.decompose()) == 1)
    ok &= len(cap.decompose()) == 1
    check("cap vs shell", (cap ^ shell).volume(), 0.05)
    parts = {"XIAO board": m5.XIAO, "XIAO parts": m5.XIAO_TOP, "USB-C socket": m5.USBC, "battery": m5.BATTERY, "BMP280": m5.SENSOR}
    for n, b in parts.items():
        check(f"{n} vs cap", (box(b) ^ cap).volume())
    # the tab bent in by 0.65 mm (bump top just inside the wall) must not hit the shell
    for s in (-1, 1):
        x0, x1 = sorted((s * TAB_X0, s * TAB_X1))
        moved = (box((x0, x1, WIN_Y[0] - 0.7, Y_CAP_IN - 0.5, Z - TAB_W / 2, Z + TAB_W / 2)) + bump_wedge(s)).translate([-s * 0.65, 0, 0])
        check(f"tab {'R' if s > 0 else 'L'} pushed in 0.65 mm vs shell", (moved ^ shell).volume())
    # contact faces for the board end (pull stop) and how much it is held
    end = box((-9.0, 9.0, Y_CAP_IN, Y_CAP_IN + 0.2, BOARD_Z0, BOARD_Z1))
    print(f"  board end touches the cap over {(end ^ cap).volume() / 0.2:.1f} mm2 (pull stop)")
    L = Y_LIP - (WIN_Y[0] + WIN_Y[1]) / 2
    d = TAB_X1 + BUMP - AI_BACK
    print(f"  tab: length {L:.1f} mm, bends {d:.2f} mm, strain ~{300 * TAB_T * d / (2 * L * L):.2f} % "
          f"(v5: {300 * 1.0 * 0.85 / (2 * 7.2 ** 2):.2f} %)")
    # overhangs when printed on the back face: dome slope
    u = np.linspace(0, DOME_H, 200)
    mx = np.degrees(np.arctan(max(slope(u, LIP_A - END_A).max(), slope(u, LIP_B - END_B).max())))
    print(f"  steepest dome slope {mx:.0f} deg from vertical (want <= 50)")
    print(f"  tunnel {TUN_W} x {TUN_H} mm, {Y_END - Y_CAP_IN:.1f} mm from the back face to the socket; "
          f"funnel mouth {TUN_W + 2 * FUNNEL:.1f} x {TUN_H + 2 * FUNNEL:.1f}")
    print(f"  back face {2 * END_A:.1f} x {2 * END_B:.1f} mm, cap {2 * LIP_A:.1f} x {2 * LIP_B:.1f} at the lip, "
          f"{Y_END - Y_BACK:.1f} mm behind the shell")

    t = mm.to_trimesh(cap)
    mm.to_trimesh(cap).export(os.path.join(OUT, "_cap-v6-body-frame.stl"))
    t.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    t = v1.save_clean(t, os.path.join(OUT, "face-cap-v6.stl"))
    print(f"face-cap-v6.stl: watertight {t.is_watertight}, bodies {len(t.split(only_watertight=False))}, "
          f"{np.round(t.extents, 1)} mm, ~{t.volume / 1000 * 1.24:.1f} g PLA, min z {t.bounds[0][2]:.2f}")
    print("ALL CHECKS OK" if ok else "CHECK FAILED")
