"""
Ppomo face module, VERSION 3: separate face plate + rounder "skull" + room for the sensor wires.

What changed from version 2:
  * FACE PLATE. The face (big oval eyes + open smile, face C) is a separate 3.4 mm plate, printed STANDING so
    the layer lines run straight across the face instead of the contour rings of version 2. It is glued onto the
    shell's front wall, which stays CLOSED: the seal never depends on the glue.
  * MOUTH = PULL GRIP. The open smile is a pocket with an undercut under its top edge: hook a fingernail in it
    and pull. The separate slot under the mouth is gone.
  * ROUNDER SKULL. Behind the tunnel the plug swells to 3 mm bigger than the tunnel (was 1.3 mm), like the back
    of a head. The silicone closes behind it, so it locks like a cork and squeezing presses the silicone onto it.
  * SENSOR OUTSIDE THE PLUG, ON SHORT WIRES. A 25.6 x 17.8 mm sensor board (BMP388 / BMP580 / LPS28) does not
    fit next to the XIAO and the battery, so it sits just behind the cap, in the body's air (the body is one
    air space). Its 4 wires go through a notch in the bottom of the cap. It comes out with the face.
  * Cap, snap tabs and USB-C position are the same as version 2 (the cap fitted well).
  * v3.1 cap: NO XIAO RAILS. The rails sat under the XIAO's edge pins, where the sensor and power wires are
    soldered, so the board could not sit on them. The XIAO is held by its USB-C socket in the cap hole plus a dot
    of hot glue, and the battery lies on top of the XIAO (tape between them).

  python make_face_module_v3.py  ->  face-module-v3/face-shell-v3.stl, face-plate-v3.stl, face-cap-v3.stl
Print: shell face up (open back on the bed); plate STANDING on its flat bottom edge; cap flat on its outer face.
PLA or PETG, 4 walls. Glue the plate with super glue (gel), not foaming glue.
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
OUT = os.path.join(HERE, "face-module-v3")
Z = sk.WIN_Z
WALL, FRONT = 2.0, 2.4
PLATE_T = 3.4                                  # the face plate in front of the shell's front wall
WIRE = (3.5, 2.6)
NO_RAILS = True                                # v3.1: no XIAO rails (they hit the wires soldered on the XIAO's edge pins)                              # wire notch in the bottom of the cap (half width, height)
Y_FACE, Y_TUNNEL_END, Y_BULB_END, Y_BACK = -54.0, -41.0, -29.0, -17.5
SEAL, BARREL, BULB = 0.5, 0.6, 2.5          # base squeeze, extra in the middle of the tunnel, extra in the bulb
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
    outer = loft(0.0, -75.0, Y_BACK) ^ body.translate([0, PLATE_T, 0])
    inner = loft(-WALL, -75.0, Y_BACK + 5.0) ^ body.translate([0, PLATE_T + FRONT, 0])
    shell = outer - inner
    tm_body = trimesh.load(mm.BODY_STL)

    # face plate (face C without the pink marks): one shell of the body's surface, PLATE_T thick
    import make_face_candidates as fc
    feats = fc.candidates(pink=False)["C-open-smile"][0]
    face = (loft(0.0, -75.0, Y_BACK) ^ (body - body.translate([0, PLATE_T, 0]))) - feats["cut"]
    for sx in (-1, 1):                                     # eye domes (whole, so they fuse into the plate) + highlights
        face = face + fc.ellipsoid(fc.on_surface(sx * 9.6, 18.8, 0.3), (2.6, 1.3, 3.4))
    face = face + feats["white"]
    zb = face.bounding_box()[2] + 0.6                      # flat bottom edge to stand on while printing
    face = face - box((-40, 40, -90, 0, -10, zb))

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
    if not NO_RAILS:
        cap += (rails + stop) ^ room
    cap -= box((-6.25, 6.25, Y_BACK - CAP_T - 1, Y_BACK + LIP_T + 1, Z - 3.5, Z + 3.5))      # USB-C, centred
    zlow = Z - BI_BACK + CAP_GAP                                                              # bottom of the cap
    cap -= box((-WIRE[0], WIRE[0], Y_BACK - CAP_T - 1, Y_BACK + LIP_T + 1, zlow - 3.0, zlow + WIRE[1]))   # wire notch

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
    tf = mm.to_trimesh(face)                                                              # standing: as it sits
    for name, t in (("face-shell-v3.stl", ts), ("face-plate-v3.stl", tf), ("face-cap-v3.1-norails.stl" if NO_RAILS else "face-cap-v3.stl", tc)):
        t = v1.save_clean(t, os.path.join(OUT, name))
        print(f"{name}: watertight {t.is_watertight}, bodies {len(t.split(only_watertight=False))}, "
              f"{np.round(t.extents, 1)} mm, {t.volume / 1000:.1f} cm3 (~{t.volume / 1000 * 1.24:.0f} g)")
    for k, v in {"xiao": box(XIAO_TALL), "battery": box(BATTERY)}.items():
        mm.to_trimesh(v).export(os.path.join(OUT, f"_part-{k}.stl"))
    mm.to_trimesh(shell).export(os.path.join(OUT, "_shell-body-frame.stl"))
    mm.to_trimesh(cap).export(os.path.join(OUT, "_cap-body-frame.stl"))
    mm.to_trimesh(face).export(os.path.join(OUT, "_plate-body-frame.stl"))
    print("plate one piece:", len(face.decompose()) == 1, f"| plate vs shell overlap {(face ^ shell).volume():.2f} mm3")
    gap = ((loft(0.0, -75.0, Y_BACK) ^ body) - body.translate([0, PLATE_T + FRONT, 0])) - face - shell - feats["cut"]
    gap = gap - box((-40, 40, -90, 0, -10, zb))
    print(f"  gap left between plate and shell inside the outline: {gap.volume():.1f} mm3 (want ~0)")
    print("ALL CHECKS OK" if ok else "CHECK FAILED")
