"""
Ppomo face module, VERSION 2 (after the first fit tests on the cast body).

What changed from version 1 (make_face_module_wireless.py):
  * CORK SHAPE. The sides are no longer straight. Inside the 15 mm face tunnel the plug bulges a little in the
    middle (0.5 mm bigger than the tunnel at the ends, 1.1 mm in the middle), so the silicone grips it in a ring,
    like a cork. Behind the tunnel, where the head pocket opens up, it swells to 1.3 mm (a soft round bulb that
    holds it in and gives more room inside). The last 11.5 mm is straight, for the cap.
  * SNAP CAP. The back cap clicks in: two springy tabs with a ramped bump click into two windows in the shell's
    sides. Ramped on both sides, so it pulls out again (for repairs) without glue. The windows are behind the
    tunnel, inside Ppomo's air, so they do not leak. A small notch at the top of the rim takes a fingernail.
  * USB-C IN THE MIDDLE of the cap. The XIAO now sits higher, so its socket is on the centre line.
    No more extra air holes: the gap around the USB-C socket lets the body's air in.
  * PULL NOTCH under the mouth: a small slot with an undercut lip, for a fingernail to pull the face out.
  * The pressure sensor (the borrowed MPRLS with its sockets and long wires) goes into the body, not the plug:
    the whole body is one air space, so it reads the same pressure there. The plug holds the XIAO + battery.

Measured against the first cast (124 mm core): tunnel from the face (y = -54) to y = -41, head pocket behind.
  python make_face_module_v2.py  ->  face-module-v2/face-shell-v2.stl, face-cap-v2.stl (+ parts for pictures)
Print: shell face up (open back on the bed), cap flat on its outer face (tabs and rails up).
PLA or PETG, 4 walls. For a smoother face: 0.08-0.12 mm layers (or variable layer height), or print it in resin.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
from scipy import ndimage

import make_hollow_mold as hm
import make_mold_v1 as v1
from make_hollow_mold import mm, mv, sk, prism_y, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v2")
Z = sk.WIN_Z
WALL, FRONT = 2.0, 2.4
Y_FACE, Y_TUNNEL_END, Y_BULB_END, Y_BACK = -54.0, -41.0, -29.0, -17.5
SEAL, BARREL, BULB = 0.5, 0.6, 0.8          # base squeeze, extra in the middle of the tunnel, extra in the bulb
CAP_T, LIP_T, CAP_GAP = 2.0, 1.2, 0.25
TAB_T, TAB_W, TAB_GAP = 1.0, 6.0, 0.55        # snap tab thickness (x), width (z), gap to the (curved) wall
BUMP = 1.4                                    # how far the snap bump stands out from the tab
WIN_Y = (-28.0, -25.4)                        # the snap windows in the shell (y), 9 mm tall
CLEAR = 0.3


def offset(y):
    """how much bigger than the 40 x 22 tunnel the outside of the plug is, at depth y."""
    if y <= Y_FACE:
        return SEAL
    if y <= Y_TUNNEL_END:
        return SEAL + BARREL * np.sin(np.pi * (y - Y_FACE) / (Y_TUNNEL_END - Y_FACE))
    if y <= Y_BULB_END:
        return SEAL + BULB * np.sin(np.pi * (y - Y_TUNNEL_END) / (Y_BULB_END - Y_TUNNEL_END))
    return SEAL


def loft(extra, y0, y1, step=0.5):
    """a superellipse tube along y whose size follows offset(y) + extra: one extrusion, warped (stays one clean solid)."""
    n = max(1, int(round((y1 - y0) / step)))
    cs = CrossSection([superellipse(sk.WIN_A, sk.WIN_B, sk.WIN_E, 192).tolist()])
    m = Manifold.extrude(cs, y1 - y0, n - 1).rotate([-90, 0, 0]).mirror([0, 0, 1]).translate([0, y0, Z])
    off = np.vectorize(offset)

    def warp(v):
        v = np.array(v, dtype=np.float64)
        o = off(v[:, 1]) + extra
        v[:, 0] *= (sk.WIN_A + o) / sk.WIN_A
        v[:, 2] = Z + (v[:, 2] - Z) * (sk.WIN_B + o) / sk.WIN_B
        return v

    return m.warp_batch(warp)


def box(b):
    return v1.box(*b)


def bump_wedge(s):
    """the snap bump: ramps on both sides, flat in the middle. s = +1 right, -1 left."""
    x0 = AI_BACK - TAB_GAP
    w0, w1 = WIN_Y
    pts = [(x0 - 0.3, w0 + 0.05), (x0, w0 + 0.05), (x0 + BUMP, w0 + 0.85), (x0 + BUMP, w1 - 0.85), (x0, w1 - 0.05), (x0 - 0.3, w1 - 0.05)]
    w = Manifold.extrude(CrossSection([pts]), TAB_W).translate([0, 0, Z - TAB_W / 2])
    return w if s > 0 else w.mirror([1, 0, 0])


AI_BACK = sk.WIN_A + SEAL - WALL               # inner half width in the straight back part (18.5)
BI_BACK = sk.WIN_B + SEAL - WALL               # inner half height there (9.5)
# the XIAO, lying flat, components up, its USB-C socket on the centre line of the cap
BOARD_Z = Z - 1.2 - 1.6                        # board bottom: socket (3.2 mm) centred on Z
XIAO = (-8.9, 8.9, Y_BACK - CAP_T - 21.0, Y_BACK - CAP_T, BOARD_Z, BOARD_Z + 1.2)
XIAO_TALL = (-8.9, 8.9, XIAO[2], XIAO[3], BOARD_Z, BOARD_Z + 4.4)
USB = (-4.5, 4.5, XIAO[3] - 7.4, XIAO[3] + 1.0, BOARD_Z + 1.2, BOARD_Z + 4.4)
BATTERY = (-15.5, 15.5, -38.75, -21.25, BOARD_Z + 4.8, BOARD_Z + 9.1)        # EEMB LP401730, 31 x 17.5 x 4.3
SLOT_Z, SLOT_W = 9.6, 10.0                     # pull notch under the mouth

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    body = mm.to_manifold(trimesh.load(mm.BODY_STL))
    outer = loft(0.0, -75.0, Y_BACK) ^ body
    inner = loft(-WALL, -75.0, Y_BACK + 5.0) ^ body.translate([0, FRONT, 0])
    shell = outer - inner

    sp = hm.skull_plug()
    bumps = mm.to_manifold(mv.mc(ndimage.gaussian_filter(sp["face"].astype(np.float32), 0.5), sk.h, sp["g"]["lo"], level=0.4))
    del sp
    shell = shell + bumps

    # pull notch: a slot under the mouth with an undercut lip above it (a fingernail hooks under the lip)
    tm_body = trimesh.load(mm.BODY_STL)
    ys = tm_body.ray.intersects_location([[0, -80, SLOT_Z + 1.1]], [[0, 1, 0]], multiple_hits=False)[0][0][1]
    boss = box((-7.0, 7.0, ys + 1.5, ys + 5.0, SLOT_Z - 1.6, SLOT_Z + 5.0)) ^ (loft(-0.5, -75.0, Y_BACK) ^ body)
    shell = shell + boss
    shell -= box((-SLOT_W / 2, SLOT_W / 2, ys - 5.0, ys + 0.9, SLOT_Z, SLOT_Z + 2.2))          # the opening
    shell -= box((-SLOT_W / 2, SLOT_W / 2, ys + 0.9, ys + 1.9, SLOT_Z, SLOT_Z + 3.4))          # the undercut

    # snap windows through both side walls, and a fingernail notch in the top of the back rim
    for s in (-1, 1):
        x0, x1 = sorted((s * (AI_BACK - 0.5), s * (sk.WIN_A + 3.0)))
        shell -= box((x0, x1, WIN_Y[0], WIN_Y[1], Z - TAB_W / 2 - 0.4, Z + TAB_W / 2 + 0.4))
    shell -= box((-3.0, 3.0, Y_BACK - 1.0, Y_BACK + 1.0, Z + BI_BACK - 0.6, Z + 20.0))

    # ---- cap: plate + lip + snap tabs + rails for the XIAO + front stop ----
    room = loft(-WALL - CLEAR, -60.0, Y_BACK)
    plate = prism_y(AI_BACK - CAP_GAP, BI_BACK - CAP_GAP, Y_BACK - CAP_T, Y_BACK)
    lip = prism_y(sk.WIN_A + SEAL - 0.6, sk.WIN_B + SEAL - 0.6, Y_BACK, Y_BACK + LIP_T)
    cap = plate + lip
    for s in (-1, 1):
        x0, x1 = sorted((s * (AI_BACK - TAB_GAP - TAB_T), s * (AI_BACK - TAB_GAP)))
        cap += box((x0, x1, WIN_Y[0] - 0.7, Y_BACK - CAP_T + 0.2, Z - TAB_W / 2, Z + TAB_W / 2))
        cap += bump_wedge(s)
    rails = Manifold()
    for s in (-1, 1):
        x0, x1 = sorted((s * 6.4, s * 10.5))
        rails += box((x0, x1, XIAO[2] - 1.0, Y_BACK - CAP_T + 0.1, 0.0, BOARD_Z))
        x0, x1 = sorted((s * 9.25, s * 10.5))
        rails += box((x0, x1, XIAO[2] - 1.0, Y_BACK - CAP_T + 0.1, 0.0, BOARD_Z + 1.6))
    stop = box((-8.0, 8.0, XIAO[2] - 1.0, XIAO[2] - 0.15, BOARD_Z - 3.0, BOARD_Z + 1.6))
    cap += (rails + stop) ^ room
    cap -= box((-6.25, 6.25, Y_BACK - CAP_T - 1, Y_BACK + LIP_T + 1, Z - 3.5, Z + 3.5))      # USB-C, centred

    # ---- checks ----
    ok = True

    def check(name, v, want):
        global ok
        good = v <= want
        ok &= good
        print(f"  {name}: {v:.2f} mm3 (want <= {want})", "OK" if good else "FAIL")

    print("shell one piece:", len(shell.decompose()) == 1, "| cap one piece:", len(cap.decompose()) == 1)
    check("cap vs shell (bumps sit in the windows)", (cap ^ shell).volume(), 0.5)
    for name, b in (("XIAO", XIAO_TALL), ("battery", BATTERY)):
        check(f"{name} vs shell", (box(b) ^ shell).volume(), 0.5)
        check(f"{name} vs cap", ((box(XIAO) if name == "XIAO" else box(b)) ^ cap).volume(), 0.5)
    check("battery vs XIAO", (box(BATTERY) ^ box(XIAO_TALL)).volume(), 0.0)
    eng = (AI_BACK - TAB_GAP + BUMP) - AI_BACK
    bend = (AI_BACK - TAB_GAP + BUMP) - AI_BACK * (1 - (TAB_W / 2 / BI_BACK) ** sk.WIN_E) ** (1 / sk.WIN_E)
    L = abs(WIN_Y[0] - (Y_BACK - CAP_T))
    print(f"  snap: bump reaches {eng:.2f} mm into the window; tab bends {bend:.2f} mm over {L:.1f} mm "
          f"(strain ~{3 * TAB_T * bend / (2 * L ** 2) * 100:.1f} %, PLA is fine below ~3 %)")
    print(f"  USB-C opening centre z = {Z:.1f} (the tunnel's centre line); socket centre z = {BOARD_Z + 1.2 + 1.6:.1f}")
    print(f"  outside: {2 * (sk.WIN_A + SEAL):.1f} x {2 * (sk.WIN_B + SEAL):.1f} at the face, "
          f"{2 * (sk.WIN_A + SEAL + BARREL):.1f} x {2 * (sk.WIN_B + SEAL + BARREL):.1f} mid-tunnel, "
          f"{2 * (sk.WIN_A + SEAL + BULB):.1f} x {2 * (sk.WIN_B + SEAL + BULB):.1f} at the bulb")

    # ---- export ----
    ts = mm.to_trimesh(shell)
    ts.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))   # face up, open back on the bed
    tc = mm.to_trimesh(cap)
    tc.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))   # cap's outer face down
    for name, t in (("face-shell-v2.stl", ts), ("face-cap-v2.stl", tc)):
        t = v1.save_clean(t, os.path.join(OUT, name))
        print(f"{name}: watertight {t.is_watertight}, bodies {len(t.split(only_watertight=False))}, "
              f"{np.round(t.extents, 1)} mm, {t.volume / 1000:.1f} cm3 (~{t.volume / 1000 * 1.24:.0f} g)")
    for k, v in {"xiao": box(XIAO_TALL), "battery": box(BATTERY)}.items():
        mm.to_trimesh(v).export(os.path.join(OUT, f"_part-{k}.stl"))
    mm.to_trimesh(shell).export(os.path.join(OUT, "_shell-body-frame.stl"))
    mm.to_trimesh(cap).export(os.path.join(OUT, "_cap-body-frame.stl"))
    print("ALL CHECKS OK" if ok else "CHECK FAILED")
