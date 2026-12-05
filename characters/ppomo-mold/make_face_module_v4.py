"""
Ppomo face module, VERSION 4: everything inside the module, no rails.

  * SHAPE = version 2's cylinder (the version 3 bulb was too big and lifted the face off the silicone).
    0.5 mm bigger than the 40 x 22 tunnel at the face, 1.1 mm in the middle of the tunnel, 1.3 mm just behind it.
  * FACE PLATE = face C without the pink marks (big oval eyes + open smile), a separate plate printed standing
    and glued on the closed front wall. The mouth is the pull grip (pocket with an undercut).
  * SNAP CAP = the version 2/3 cap that fitted well, WITHOUT the rails and without the wire notch.
  * ALL PARTS INSIDE: battery on top of the XIAO, the BMP280 board (Adafruit STEMMA QT, 25.6 x 17.8 x 4.6) under it.
  * USB-C HELD FIRMLY, so a child can push the cable in and pull it out:
      - pulling: the XIAO's board edge (17.8 mm wide) sits against the inside of the cap around the USB-C hole
        (12.5 mm wide), so the board cannot come out through the hole;
      - pushing: a STOP FINGER from the front wall touches the far end of the board (0.4 mm gap), so the board
        cannot be pushed into the module;
      - plus hot glue between the socket / board edge and the inside of the cap (this also stops it sliding sideways).
      Nothing touches the XIAO's edge pins, where the wires are soldered.
  * The BMP280 sits under the front half of the XIAO, so the back half (the battery pads on the XIAO's underside,
    and room for the wires) stays free: 8.7 mm under the XIAO at the USB-C end.
  * TWO AIR HOLES in the cap (the hot glue may close the gap around the USB-C), so the sensor reads the body's air.

Charging: pull the face out by the mouth, plug the cable into the back of the module, push it back in.

  python make_face_module_v4.py  ->  face-module-v4/face-shell-v4.stl, face-plate-v4.stl, face-cap-v4.stl
Print: shell face up (open back on the bed); plate STANDING on its flat bottom edge (brim); cap flat on its outer face.
PLA or PETG, 4 walls. Glue the plate with super glue (gel).
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1
from make_hollow_mold import mm, sk, prism_y, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v4")
Z = sk.WIN_Z
WALL, FRONT = 2.0, 2.4
PLATE_T = 3.4                                  # the face plate in front of the shell's front wall
Y_FACE, Y_TUNNEL_END, Y_BULB_END, Y_BACK = -54.0, -41.0, -29.0, -17.5
SEAL, BARREL, BULB = 0.5, 0.6, 0.8             # version 2 values (cylinder, small swell)
CAP_T, LIP_T, CAP_GAP = 2.0, 1.2, 0.25
TAB_T, TAB_W, TAB_GAP = 1.0, 6.0, 0.55
BUMP = 1.4
WIN_Y = (-28.0, -25.4)
CLEAR = 0.3


def offset(y):
    if y <= Y_FACE:
        return SEAL
    if y <= Y_TUNNEL_END:
        return SEAL + BARREL * np.sin(np.pi * (y - Y_FACE) / (Y_TUNNEL_END - Y_FACE))
    if y <= Y_BULB_END:
        return SEAL + BULB * np.sin(np.pi * (y - Y_TUNNEL_END) / (Y_BULB_END - Y_TUNNEL_END))
    return SEAL


def loft(extra, y0, y1, step=0.5):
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


AI_BACK = sk.WIN_A + SEAL - WALL               # 18.5
BI_BACK = sk.WIN_B + SEAL - WALL               # 9.5


def bump_wedge(s):
    x0 = AI_BACK - TAB_GAP
    w0, w1 = WIN_Y
    pts = [(x0 - 0.3, w0 + 0.05), (x0, w0 + 0.05), (x0 + BUMP, w0 + 0.85), (x0 + BUMP, w1 - 0.85), (x0, w1 - 0.05), (x0 - 0.3, w1 - 0.05)]
    w = Manifold.extrude(CrossSection([pts]), TAB_W).translate([0, 0, Z - TAB_W / 2])
    return w if s > 0 else w.mirror([1, 0, 0])


# ---- parts (body frame: x across, y front(-) to back(+), z up) ----
BOARD_Z = Z - 1.2 - 1.6                        # XIAO board bottom: its USB-C socket centred on the cap hole
Y_CAP_IN = Y_BACK - CAP_T                      # inside face of the cap
XIAO = (-8.9, 8.9, Y_CAP_IN - 21.0, Y_CAP_IN, BOARD_Z, BOARD_Z + 1.2)
XIAO_TOP = (-8.9, 8.9, XIAO[2], XIAO[3] - 1.5, BOARD_Z + 1.2, BOARD_Z + 4.4)   # shield can, parts (not near the socket)
USBC = (-4.5, 4.5, Y_CAP_IN - 7.4, Y_CAP_IN, BOARD_Z + 1.2, BOARD_Z + 4.46)   # the socket, 8.94 x 3.26
BATTERY = (-15.5, 15.5, -38.75, -21.25, BOARD_Z + 4.8, BOARD_Z + 9.1)          # EEMB LP401730, 31 x 17.5 x 4.3
SENSOR = (-12.8, 12.8, -46.0, -28.2, BOARD_Z - 0.6 - 4.6, BOARD_Z - 0.6)        # Adafruit BMP280 STEMMA QT, 25.6 x 17.8 x 4.6

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    body = mm.to_manifold(trimesh.load(mm.BODY_STL))
    outer = loft(0.0, -75.0, Y_BACK) ^ body.translate([0, PLATE_T, 0])
    inner = loft(-WALL, -75.0, Y_BACK + 5.0) ^ body.translate([0, PLATE_T + FRONT, 0])
    shell = outer - inner

    # stop finger: from the front wall to 0.4 mm in front of the XIAO's far edge, at board height, in the middle
    finger = box((-3.0, 3.0, -70.0, XIAO[2] - 0.4, BOARD_Z + 0.1, BOARD_Z + 1.9)) ^ outer
    shell = shell + finger

    # face plate (face C without the pink marks)
    import make_face_candidates as fc
    feats = fc.candidates(pink=False)["C-open-smile"][0]
    face = (loft(0.0, -75.0, Y_BACK) ^ (body - body.translate([0, PLATE_T, 0]))) - feats["cut"]
    for sx in (-1, 1):
        face = face + fc.ellipsoid(fc.on_surface(sx * 9.6, 18.8, 0.3), (2.6, 1.3, 3.4))
    face = face + feats["white"]
    zb = face.bounding_box()[2] + 0.6
    face = face - box((-40, 40, -90, 0, -10, zb))

    # snap windows + fingernail notch in the back rim
    for s in (-1, 1):
        x0, x1 = sorted((s * (AI_BACK - 0.5), s * (sk.WIN_A + 3.0)))
        shell -= box((x0, x1, WIN_Y[0], WIN_Y[1], Z - TAB_W / 2 - 0.4, Z + TAB_W / 2 + 0.4))
    shell -= box((-3.0, 3.0, Y_BACK - 1.0, Y_BACK + 1.0, Z + BI_BACK - 0.6, Z + 20.0))

    # ---- cap: plate + lip + snap tabs + air holes (no rails, no wire notch) ----
    plate = prism_y(AI_BACK - CAP_GAP, BI_BACK - CAP_GAP, Y_CAP_IN, Y_BACK)
    lip = prism_y(sk.WIN_A + SEAL - 0.6, sk.WIN_B + SEAL - 0.6, Y_BACK, Y_BACK + LIP_T)
    cap = plate + lip
    for s in (-1, 1):
        x0, x1 = sorted((s * (AI_BACK - TAB_GAP - TAB_T), s * (AI_BACK - TAB_GAP)))
        cap += box((x0, x1, WIN_Y[0] - 0.7, Y_CAP_IN + 0.2, Z - TAB_W / 2, Z + TAB_W / 2))
        cap += bump_wedge(s)
    cap -= box((-6.25, 6.25, Y_CAP_IN - 1, Y_BACK + LIP_T + 1, Z - 3.5, Z + 3.5))           # USB-C plug hole
    for s in (-1, 1):                                                                           # air holes, 2.4 mm
        hole = Manifold.cylinder(10, 1.2, 1.2, 32).rotate([-90, 0, 0]).translate([s * 11.0, Y_CAP_IN - 2, Z + 5.0])
        cap -= hole

    # ---- checks ----
    ok = True

    def check(name, v, want=0.05):
        global ok
        good = v <= want
        ok &= good
        print(f"  {name}: {v:.2f} mm3", "OK" if good else "FAIL")

    print("shell one piece:", len(shell.decompose()) == 1, "| cap one piece:", len(cap.decompose()) == 1,
          "| plate one piece:", len(face.decompose()) == 1)
    check("cap vs shell", (cap ^ shell).volume(), 0.5)
    parts = {"XIAO board": XIAO, "XIAO parts": XIAO_TOP, "USB-C socket": USBC, "battery": BATTERY, "BMP280": SENSOR}
    for n, b in parts.items():
        check(f"{n} vs shell", (box(b) ^ shell).volume())
        check(f"{n} vs cap", (box(b) ^ cap).volume())
    names = list(parts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if {names[i], names[j]} <= {"XIAO board", "XIAO parts", "USB-C socket"}:
                continue
            check(f"{names[i]} vs {names[j]}", (box(parts[names[i]]) ^ box(parts[names[j]])).volume(), 0.0)

    def clearance(b):
        """smallest gap from a part's box to the shell (mm), by growing the box until it touches."""
        for g in np.arange(0.0, 3.01, 0.1):
            gb = (b[0] - g, b[1] + g, b[2] - g, b[3] + g, b[4] - g, b[5] + g)
            if (box(gb) ^ shell).volume() > 0.01 or (box(gb) ^ cap).volume() > 0.01:
                return g
        return 3.0
    for n in ("battery", "BMP280"):
        print(f"  {n}: gap to the walls {clearance(parts[n]):.1f} mm")
    print(f"  BMP280 top to XIAO bottom: {XIAO[4] - SENSOR[5]:.1f} mm; battery bottom to XIAO parts top: "
          f"{BATTERY[4] - XIAO_TOP[5]:.1f} mm")
    print(f"  stop finger ends {XIAO[2] - 0.4:.1f}, board far edge {XIAO[2]:.1f} (0.4 mm gap)")
    print(f"  outside: {2 * (sk.WIN_A + SEAL):.1f} x {2 * (sk.WIN_B + SEAL):.1f} at the face, "
          f"{2 * (sk.WIN_A + SEAL + BARREL):.1f} x {2 * (sk.WIN_B + SEAL + BARREL):.1f} mid-tunnel, "
          f"{2 * (sk.WIN_A + SEAL + BULB):.1f} x {2 * (sk.WIN_B + SEAL + BULB):.1f} behind it")
    gap = ((loft(0.0, -75.0, Y_BACK) ^ body) - body.translate([0, PLATE_T + FRONT, 0])) - face - shell - feats["cut"]
    gap = gap - box((-40, 40, -90, 0, -10, zb))
    print(f"  plate vs shell overlap {(face ^ shell).volume():.2f} mm3, gap left {gap.volume():.1f} mm3 (want ~0)")

    # ---- export ----
    ts = mm.to_trimesh(shell)
    ts.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    tc = mm.to_trimesh(cap)
    tc.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    tf = mm.to_trimesh(face)
    for name, t in (("face-shell-v4.stl", ts), ("face-plate-v4.stl", tf), ("face-cap-v4.stl", tc)):
        t = v1.save_clean(t, os.path.join(OUT, name))
        print(f"{name}: watertight {t.is_watertight}, bodies {len(t.split(only_watertight=False))}, "
              f"{np.round(t.extents, 1)} mm, ~{t.volume / 1000 * 1.24:.0f} g")
    for k, b in parts.items():
        mm.to_trimesh(box(b)).export(os.path.join(OUT, "_part-" + k.lower().replace(" ", "-") + ".stl"))
    mm.to_trimesh(shell).export(os.path.join(OUT, "_shell-body-frame.stl"))
    mm.to_trimesh(cap).export(os.path.join(OUT, "_cap-body-frame.stl"))
    mm.to_trimesh(face).export(os.path.join(OUT, "_plate-body-frame.stl"))
    print("ALL CHECKS OK" if ok else "CHECK FAILED")
