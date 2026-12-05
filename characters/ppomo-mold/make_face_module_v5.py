"""
Ppomo face module, VERSION 5 = version 4 (everything inside, no rails, snap cap, USB-C stop) with:

  * STRAIGHT, SLIGHTLY TAPERED PLUG instead of the bulge. The bulge gave no extra room (the parts are tightest
    elsewhere: battery 0.5 mm, BMP280 0.3 mm either way) and pushed the silicone so the front edge lifted.
    Now the plug is 0.8 mm bigger than the 40 x 22 tunnel at the face and 0.5 mm at the back of the tunnel, like
    a wine cork: it presses hardest at the front edge (where it leaked) and comes free as soon as it moves.
  * FACE PLATE WITH A RIM + CHEEK GRIPS. The original face (dot eyes, nose, w mouth). The plate's front is a
    1.6 mm layer on top of the silicone that reaches 2.5 mm past the opening all round (rounded edge): it covers
    and protects the thin silicone edge, hides the gap and stops the plug at the same depth every time. Two round
    cheeks on the rim (left and right) are the grips: pinch both cheeks and pull. Nobody pulls on the silicone.

TEST FIRST: squeeze the body very hard with the module in. The air pushes the plug out with up to ~9 N.
If it pops out, the next step is a small 0.3 mm lock ring behind the tunnel.

  python make_face_module_v5.py  ->  face-module-v5/face-shell-v5.stl, face-plate-v5.stl, face-cap-v5.stl
Print: shell face up (open back on the bed); plate STANDING on its flat bottom edge (brim; tree supports under
the cheeks if your slicer asks); cap flat on its outer face. PLA or PETG, 4 walls. Glue the plate with gel super glue.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1
from make_hollow_mold import mm, sk, prism_y, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v5")
Z = sk.WIN_Z
WALL, FRONT = 2.0, 2.4
PLATE_T = 3.4                                  # the face plate in front of the shell's front wall
Y_FACE, Y_TUNNEL_END, Y_BULB_END, Y_BACK = -54.0, -41.0, -29.0, -17.5
SEAL, FRONT_SEAL = 0.5, 0.8                     # bigger than the tunnel: at the back of the tunnel, at the face
RIM, RIM_T, RIM_R = 2.5, 1.6, 1.2               # rim past the opening, its thickness, its edge rounding
CHEEK_X, CHEEK_Z, CHEEK_R = 22.3, 14.5, (3.8, 3.0, 3.4)   # cheek grips (centre x, z; radii x, y, z)
CHEEKS = False                                  # v5.1: no cheeks; a fingernail pocket under the chin instead
NAIL_W, NAIL_H, NAIL_GAP = 14.0, 3.0, 1.2        # pocket under the bottom rim: width, height, gap to the silicone
CHIN_T, CHIN_DROP, CHIN_FADE = 3.0, 1.5, 6.0     # bottom rim there: thickness, extra length down, fade to the sides
CAP_T, LIP_T, CAP_GAP = 2.0, 1.2, 0.25
TAB_T, TAB_W, TAB_GAP = 1.0, 6.0, 0.55
BUMP = 1.4
WIN_Y = (-28.0, -25.4)
CLEAR = 0.3


def offset(y):
    """how much bigger than the 40 x 22 tunnel the outside of the plug is, at depth y: tapered, no bulge."""
    if y <= Y_FACE:
        return FRONT_SEAL
    if y <= Y_TUNNEL_END:
        return FRONT_SEAL + (SEAL - FRONT_SEAL) * (y - Y_FACE) / (Y_TUNNEL_END - Y_FACE)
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

    # face plate: the original face, a rim over the silicone, two cheek grips
    import make_face_candidates as fc
    from make_face_plate_classic import classic_features
    core = loft(0.0, -75.0, Y_BACK) ^ (body.translate([0, -0.1, 0]) - body.translate([0, PLATE_T, 0]))         # inside the opening
    rim = Manifold()
    for k in range(9):                                                                  # rounded edge in 9 slabs
        d0, d1 = RIM_T * k / 9, RIM_T * (k + 1) / 9
        dm = (d0 + d1) / 2 - (RIM_T - RIM_R)
        inset = 0.0 if dm <= 0 else RIM_R - np.sqrt(max(RIM_R ** 2 - dm ** 2, 0.0))
        a, b = sk.WIN_A + FRONT_SEAL + RIM - inset, sk.WIN_B + FRONT_SEAL + RIM - inset
        rim += prism_y(a, b, -90.0, -20.0) ^ (body.translate([0, -d1, 0]) - body.translate([0, -d0 + 0.05, 0]))
    shift = lambda m_: m_.translate([0, -RIM_T, 0])                                     # features sit on the new front
    eyes, nose, mouth = classic_features()
    cheeks = Manifold()
    for sx in (-1, 1):
        cheeks += fc.ellipsoid(fc.on_surface(sx * CHEEK_X, CHEEK_Z, -RIM_T - 0.4), CHEEK_R)
    face = core + rim + shift(eyes + nose + mouth) + (cheeks if CHEEKS else Manifold())
    if not CHEEKS:
        # chin: the bottom rim in the middle is CHIN_T thick and reaches CHIN_DROP lower, fading to the normal rim
        z_open = Z - (sk.WIN_B + FRONT_SEAL)                       # bottom of the opening
        z_low = z_open - RIM - CHIN_DROP                            # bottom of the chin
        # one solid CHIN_T thick, then bent smoothly: full thickness and drop in the middle, fading (cosine) to the
        # normal rim to the sides and up into the face, so there is no step anywhere
        z_top = z_open + 2.0                                       # fade ends just above the opening edge
        w_full, w_all = NAIL_W / 2 + 1.5, NAIL_W / 2 + 1.5 + CHIN_FADE
        z_rim_bot = z_open - RIM
        chin = box((-w_all, w_all, -90.0, -20.0, z_low, z_top)) ^ (body.translate([0, -CHIN_T, 0]) - body.translate([0, 0.05, 0]))
        chin = chin.refine_to_length(0.35)

        def ease(u):                                                # 1 -> 0 smoothly for u in 0..1
            u = np.clip(u, 0.0, 1.0)
            return 0.5 * (1 + np.cos(np.pi * u))

        def bend(v):
            v = np.array(v, dtype=np.float64)
            gx = ease((np.abs(v[:, 0]) - w_full) / CHIN_FADE)
            ys0 = np.array([fc.surf_y(x, z) for x, z in zip(v[:, 0], v[:, 2])]) + 0.05
            depth = np.clip(ys0 - v[:, 1], 0, None) / (CHIN_T + 0.05)      # 0 on the silicone ... 1 at the front
            zb_ = z_rim_bot - CHIN_DROP * gx                            # bottom edge here
            v[:, 2] = z_top - (z_top - v[:, 2]) * (z_top - zb_) / (z_top - z_low)
            hz = ease((v[:, 2] - z_open) / (z_top - z_open))
            t = RIM_T * 0.8 + (CHIN_T - RIM_T * 0.8) * gx * hz           # thickness here
            ys = np.array([fc.surf_y(x, z) for x, z in zip(v[:, 0], v[:, 2])]) + 0.05
            v[:, 1] = ys - depth * t
            return v

        chin = chin.warp_batch(bend)
        face = face + chin
        # the pocket: between the chin and the silicone, open at the bottom, for a fingernail
        pocket = box((-NAIL_W / 2, NAIL_W / 2, -90.0, -20.0, z_low - 2.0, z_low + NAIL_H)) ^ \
            (body.translate([0, -NAIL_GAP, 0]) - body.translate([0, 1.0, 0]))
        face = face - pocket
        print(f"  chin pocket: {NAIL_W:.0f} mm wide, {NAIL_H:.0f} mm up from the chin's bottom (z {z_low:.1f}), "
              f"{NAIL_GAP} mm gap; chin {CHIN_T} mm thick, {CHIN_T - NAIL_GAP:.1f} mm in front of the pocket")
    zb = face.bounding_box()[2] + 0.6
    face = face - box((-40, 40, -90, 0, -10, zb))
    feats = {"cut": Manifold()}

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
    print(f"  outside: {2 * (sk.WIN_A + FRONT_SEAL):.1f} x {2 * (sk.WIN_B + FRONT_SEAL):.1f} at the face, "
          f"{2 * (sk.WIN_A + SEAL):.1f} x {2 * (sk.WIN_B + SEAL):.1f} from the back of the tunnel on; "
          f"rim {2 * (sk.WIN_A + FRONT_SEAL + RIM):.1f} x {2 * (sk.WIN_B + FRONT_SEAL + RIM):.1f}")
    cb = cheeks.bounding_box()
    if CHEEKS: print(f"  cheeks: {2 * CHEEK_R[0]:.1f} x {2 * CHEEK_R[2]:.1f} mm, outer edges at x = +-{cb[3]:.1f}")
    gap = ((loft(0.0, -75.0, Y_BACK) ^ body) - body.translate([0, PLATE_T + FRONT, 0])) - face - shell - feats["cut"]
    gap = gap - box((-40, 40, -90, 0, -10, zb))
    print(f"  plate vs shell overlap {(face ^ shell).volume():.2f} mm3, gap left {gap.volume():.1f} mm3 (want ~0)")

    # ---- export ----
    ts = mm.to_trimesh(shell)
    ts.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    tc = mm.to_trimesh(cap)
    tc.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    tf = mm.to_trimesh(face)
    for name, t in (("face-shell-v5.stl", ts), ("face-plate-v5.1.stl" if not CHEEKS else "face-plate-v5.stl", tf), ("face-cap-v5.stl", tc)):
        t = v1.save_clean(t, os.path.join(OUT, name))
        print(f"{name}: watertight {t.is_watertight}, bodies {len(t.split(only_watertight=False))}, "
              f"{np.round(t.extents, 1)} mm, ~{t.volume / 1000 * 1.24:.0f} g")
    for k, b in parts.items():
        mm.to_trimesh(box(b)).export(os.path.join(OUT, "_part-" + k.lower().replace(" ", "-") + ".stl"))
    mm.to_trimesh(shell).export(os.path.join(OUT, "_shell-body-frame.stl"))
    mm.to_trimesh(cap).export(os.path.join(OUT, "_cap-body-frame.stl"))
    mm.to_trimesh(face).export(os.path.join(OUT, "_plate-body-frame.stl" if CHEEKS else "_plate-v5.1-body-frame.stl"))
    print("ALL CHECKS OK" if ok else "CHECK FAILED")
