"""
Ppomo face module, VERSION 10: the skull, long AND round. Deep cup (round skull front) + round back lid with USB-C at its surface.

One idea instead of a cylinder + a back cap + a lock ring: the module is Ppomo's skull. Its outside follows the
head pocket of the cast silicone, and its inside follows its outside (an even 1.6 mm wall), so:
  * SEAL: at the face the skull is the v5 cork (0.8 mm bigger than the opening at the face, 0.5 mm further in),
    the part that is already proven to seal. The v5.1 face plate glues on the front, as before.
  * LOCK: right behind the narrow lip the skull swells into the wider pocket of the cast (the place the lock
    ring sat). The air pressure pushes the skull's shoulder against the back of the lip: it cannot creep out.
    It only fills the pocket (0.25 mm clearance), it does not stretch the silicone, so the face edge stays flat.
  * EASY IN: the back of the skull is round, the shape of the cast's own head pocket: it goes in nose first.
  * ROOM: the whole round inside is free space (no cylinder, no tunnel, no ribs).
  * USB-C AT THE SURFACE: the XIAO sits against the back wall; its socket comes through a window in the middle
    of the back of the skull, with a shallow pocket around it so the plug's overmold goes all the way in.
    Pull the module out of the face and plug the cable straight in, like earbuds.

TWO PARTS, joined at the widest point of the skull:
  * FRONT (face end): open at the back. A 3 mm tongue (inner half of the wall) with two small detent bumps.
    Inside, a post runs from the front wall to the XIAO's far edge; a small fork at its tip holds that edge.
  * BACK (back of the head): its rabbet slides over the tongue and the bumps click into two windows.
The XIAO is held only by clean surfaces: its socket in the back wall's window (pulling the cable cannot pull
the board), its far short edge in the post's fork (pushing the cable in cannot push the board). Its underside
(wires, battery pads) and its long edges (solder) touch nothing. Battery and BMP280 go anywhere in the free
space (keep the BMP280's little vent hole uncovered).
Assembly: XIAO into the back half (socket through the window), battery and sensor into the front half, close
the two halves until both tabs click. To open: press both bumps in through the windows with a pin and pull.

  python make_face_skull_v7.py -> face-module-v11/skull-front.stl, skull-back.stl (+ preview, body-frame copies)
Print: both halves as exported, on their open edges (the front half like the v5 shell: face up). No supports.
PETG best, PLA OK. 4 walls, 0.16-0.2 mm layers.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
from scipy.interpolate import PchipInterpolator
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, OpType
from scipy import ndimage

import make_face_module_v5 as m5
import make_hollow_mold as hm
from make_hollow_mold import mm, sk

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v11")
Z = sk.WIN_Z                                    # 17.5
WALL = 1.6
FRONT_T = m5.FRONT                              # 2.4 front wall (the v5.1 plate glues on it)
Y_FACE = m5.Y_FACE                              # -54
Y_V5_END = -49.0                                # v5 cork outside up to here, then the skull fills the pocket
CLEAR = 0.25                                    # skull vs cast pocket behind the lip
A_MAX, B_MAX = 22.5, 13.5                       # widest the skull may get (half sizes): pullable through the lip
Y_BACK = -9.5                                   # v10: the round back of the v6 dome cap: long AND round
STEP = 0.5

# XIAO nRF52840 Plus (datasheet; PCB thickness and socket overhang not measured)
PCB_L, PCB_W, PCB_T = 21.0, 17.8, 1.2
SOCK_W, SOCK_H = 8.94, 3.26
SOCK_OVER_MIN = 0.3                             # the pocket works for any socket overhang from this up
COLLAR_L, COLLAR_T = 2.5, 1.0                   # socket collar: depth into the inside, wall
SOCK_ZC = Z                                     # v8: socket centre on the v5 axis (17.5), like the v5 cap hole
PCB_TOP = SOCK_ZC - SOCK_H / 2
# window + plug pocket in the back wall
WIN_W, WIN_H, WIN_R = SOCK_W + 0.4, SOCK_H + 0.35, 1.3
POCK_W, POCK_H, POCK_R = 13.5, 7.5, 3.0
# joint
SLEEVE_L, SLEEVE_GAP = 3.0, 0.1                 # tongue length, gap
TAB_W, TAB_BUMP = 8.0, 0.4                      # v10.1: real click (was 6 mm, 0.15 mm)
MAX_OVERHANG = 55.0                             # back half: steepest slope when printed open edge down


def sup_pts(A, B, e, zc, y, n=96):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x = A * np.sign(c) * np.abs(c) ** (2 / e)
    z = zc + B * np.sign(s) * np.abs(s) ** (2 / e)
    return np.stack([x, np.full_like(x, y), z], 1)


def exponent(y):
    return float(np.interp(y, [-38.0, -32.0, -26.0, -21.0], [sk.WIN_E, 2.3, 2.3, sk.WIN_E]))


def fit_slices():
    """outer skull section (A, B, e, zc) for each y: the v5 cork at the face, then the largest superellipse that
    stays CLEAR inside the cast's pocket, capped at A_MAX x B_MAX."""
    msk = hm.masks()
    sp, lo, h = msk["space"], msk["lo"], hm.h
    ys = np.round(np.arange(Y_FACE - 8.0, Y_BACK + 1e-6, STEP), 3)
    out = []
    for y in ys:
        if y <= Y_V5_END:
            o = m5.offset(y)
            out.append((y, sk.WIN_A + o, sk.WIN_B + o, sk.WIN_E, Z))
            continue
        j = int(round((y - lo[1]) / h))
        sl = sp[:, j, :]
        din = ndimage.distance_transform_edt(sl) * h
        i0 = int(round((0 - lo[0]) / h))
        zs = msk["Z"][0, j, :][sl[i0, :]]
        zc = float((zs.min() + zs.max()) / 2)
        k = int(round((zc - lo[2]) / h))
        xs = msk["X"][:, j, 0][sl[:, k]]
        A0, B0 = float(xs.max()), float((zs.max() - zs.min()) / 2)
        e = exponent(y)

        def ok(s):
            p = sup_pts(A0 * s, B0 * s, e, zc, y)
            d = ndimage.map_coordinates(din, [(p[:, 0] - lo[0]) / h, (p[:, 2] - lo[2]) / h], order=1)
            return d.min() >= CLEAR + h / 2

        lo_s, hi_s = 0.3, 1.0
        for _ in range(25):
            mid = (lo_s + hi_s) / 2
            lo_s, hi_s = (mid, hi_s) if ok(mid) else (lo_s, mid)
        A, B = min(A0 * lo_s, A_MAX), min(B0 * lo_s, B_MAX)
        # never smaller than the v5 cork right behind the lip (the shoulder only grows from there)
        o = m5.offset(Y_V5_END)
        if y < -40:
            A, B = max(A, sk.WIN_A + o), max(B, sk.WIN_B + o)
        out.append((y, A, B, e, zc))
    arr = np.array(out)
    # from the lip to the widest point the skull only grows (no waist the silicone could grab the wrong way)
    i_w = int(np.argmax(arr[:, 1]))
    for c in (1, 2):
        for i in range(1, i_w + 1):
            if arr[i, 0] > Y_V5_END:
                arr[i, c] = max(arr[i, c], arr[i - 1, c])
    # behind the widest point: never steeper than MAX_OVERHANG (prints without supports, open edge down)
    k = np.tan(np.radians(MAX_OVERHANG)) * STEP
    for i in range(i_w + 1, len(arr)):
        for c in (1, 2):
            arr[i, c] = max(arr[i, c], arr[i - 1, c] - k)
    # smooth the back half a little (voxel steps)
    for c in (1, 2, 4):
        arr[:, c] = np.where(arr[:, 0] > Y_V5_END + 1, ndimage.uniform_filter1d(arr[:, c], 3, mode="nearest"), arr[:, c])
    # v10 profile behind the round skull front:
    #   up to -26: the v7 round skull (fit to the cast pocket), never smaller than the v5 shell
    #   -26..-16 : blends to the v5 shell section (41 x 23) and holds it
    #   -16..-9.5: the round back of the v6 dome cap, scaled to meet 41 x 23 at -16, USB on its back face
    DOME = [(-16.0, 39.6, 21.64), (-15.0, 38.45, 20.77), (-14.0, 36.98, 19.63), (-13.0, 35.28, 18.34),
            (-12.0, 33.43, 16.92), (-11.0, 31.44, 15.39), (-10.0, 29.34, 13.78), (-9.5, 28.24, 12.94)]
    dy, dA, dB = (np.array(c) for c in zip(*DOME))
    for i in range(len(arr)):
        y, A, B, e, zc = arr[i]
        if y <= Y_V5_END:
            continue
        o = m5.offset(min(y, m5.Y_BACK))
        a5, b5 = sk.WIN_A + o, sk.WIN_B + o
        e = exponent(y)
        # v11 skull: one smooth head. lock ridge = the printed ring (43.7 x 25.7, steep 60 deg front behind the lip),
        # held as the crown, then one smooth curve down into the round back of the head (v6 dome proportions).
        RC = 21.85 - (sk.WIN_A + 0.7)
        ridge = float(np.interp(y, [-47.5, -47.5 + RC / np.tan(np.radians(60))], [0.0, RC]))
        # crown: a gentle arc like a head (0.8 RC just behind the ridge, full RC at -34, smooth down to 0 at -13)
        crown = float(PchipInterpolator([-47.5, -44.0, -34.0, -26.0, -13.0], [0.8 * RC, 0.88 * RC, RC, 0.8 * RC, 0.0])(np.clip(y, -47.5, -13.0)))
        fa = float(PchipInterpolator(np.r_[-30.0, -22.0, dy], np.r_[1.0, 1.0, dA / 39.6])(min(y, -9.5)))
        fb = float(PchipInterpolator(np.r_[-30.0, -22.0, dy], np.r_[1.0, 1.0, dB / 21.64])(min(y, -9.5)))
        add = max(min(ridge, RC), crown) if y < -44 else crown
        add = min(add, ridge) if y < -46.5 else add
        e = float(np.interp(y, [-47.0, -42.0, -26.0, -18.0], [sk.WIN_E, 2.7, 2.7, sk.WIN_E]))   # rounder section at the crown
        arr[i] = (y, a5 * fa + add, b5 * fb + add, e, Z)
    return arr


def loft(sl, inset=0.0, y0=None, y1=None):
    parts = []
    rows = [r for r in sl if (y0 is None or r[0] >= y0 - 1e-6) and (y1 is None or r[0] <= y1 + 1e-6)]
    for a, b in zip(rows[:-1], rows[1:]):
        pa = sup_pts(a[1] - inset, a[2] - inset, a[3], a[4], a[0])
        pb = sup_pts(b[1] - inset, b[2] - inset, b[3], b[4], b[0])
        parts.append(Manifold.hull_points(np.vstack([pa, pb])))
    return Manifold.batch_boolean(parts, OpType.Add)


def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect_y(w, h, r, y0, y1, zc):
    cs = CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, JoinType.Round, circular_segments=48)
    return Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, zc])


def at(sl, y):
    i = int(np.argmin(np.abs(sl[:, 0] - y)))
    return sl[i]


def build():
    sl = fit_slices()
    Y_SPLIT = float(at(sl, -21.0)[0])     # deep cup (face to -21) + lid (the round back)
    # the front follows Ppomo's curved face, exactly as the v5 shell: the v5.1 face plate glues on as before
    body = mm.to_manifold(trimesh.load(mm.BODY_STL))
    outer = loft(sl) ^ body.translate([0, m5.PLATE_T, 0])
    inner = loft(sl, WALL, None, Y_BACK - WALL) ^ body.translate([0, m5.PLATE_T + FRONT_T, 0])
    skull = outer - inner

    y_in_back = float(max(r[0] for r in sl if r[0] <= Y_BACK - WALL + 1e-6))     # inside of the back wall
    # --- back wall: USB window + plug pocket (socket face sits on the pocket floor or sticks out into it)
    pocket_d = (Y_BACK - y_in_back) - SOCK_OVER_MIN
    skull -= rrect_y(WIN_W, WIN_H, WIN_R, y_in_back - 1, Y_BACK + 1, SOCK_ZC)
    skull -= Manifold.hull(rrect_y(POCK_W, POCK_H, POCK_R, Y_BACK - pocket_d + 0.4, Y_BACK + 1, SOCK_ZC) +
                           rrect_y(POCK_W - 0.8, POCK_H - 0.8, POCK_R - 0.4, Y_BACK - pocket_d, Y_BACK - pocket_d + 0.4, SOCK_ZC))
    # breathing holes for the BMP280 (besides the USB window): 4 around the pocket
    for sx in (-1, 1):
        for sz in (-1, 1):
            skull -= Manifold.cylinder(6, 0.9, 0.9, 24).rotate([-90, 0, 0]).translate([sx * 8.6, Y_BACK - 3, SOCK_ZC + sz * 4.0])

    # --- the XIAO and its far edge
    y_far = y_in_back - PCB_L                                     # board's far short edge
    PCB_BOT = PCB_TOP - PCB_T
    # v8: the v5 stop finger (printed and used): at board height, 0.3 mm in front of the far edge.
    # Nothing under or over the board, so solder, wires and the sensor are free there.
    # v11: two short side tabs from the side walls stop the board's far edge (USB plug push).
    # The middle stays free for the sensor and the wires; wires pass over the tabs (under the battery).
    fork = (bx(5.5, 30.0, y_far - 2.3, y_far - 0.3, PCB_BOT + 0.1, PCB_BOT + 1.9) +
            bx(-30.0, -5.5, y_far - 2.3, y_far - 0.3, PCB_BOT + 0.1, PCB_BOT + 1.9)) ^ outer

    # --- split into two halves at the widest point
    front = (skull ^ bx(-40, 40, -70, Y_SPLIT, -20, 60)) + fork
    back = skull ^ bx(-40, 40, Y_SPLIT, 0, -20, 60)
    # --- socket collar: a U around the socket's top and sides, 2.5 mm into the inside (0.1 mm clearance, 1.0 mm walls).
    # Without it only the 0.3 mm rim around the window holds the socket sideways and the board can swing.
    # Open at the bottom: the socket sits on the board there. Sides stay 1.1 mm from the socket (clean area in the photo).
    cw, ch = SOCK_W + 0.6, SOCK_H + 0.6          # v8: 0.3 mm each side
    collar = bx(-cw / 2 - COLLAR_T, cw / 2 + COLLAR_T, y_in_back - COLLAR_L, y_in_back + 0.6, PCB_TOP + 0.05, SOCK_ZC + ch / 2 + COLLAR_T)
    collar -= rrect_y(cw, ch, ch / 2 - 0.01, y_in_back - COLLAR_L - 1, y_in_back + 1, SOCK_ZC)
    collar -= bx(-cw / 2, cw / 2, y_in_back - COLLAR_L - 1, y_in_back + 1, PCB_TOP - 1, SOCK_ZC)
    collar -= rrect_y(WIN_W, WIN_H, WIN_R, y_in_back - 1, Y_BACK + 1, SOCK_ZC)
    back += collar
    # JOINT: a tongue on the front half (the inner half of the wall, 3 mm long) into a rabbet in the back half.
    # The joint itself needs no support (only a 0.8 mm step). Two small detent bumps on the tongue
    # (left, right) click into windows in the back half. They only hold the halves together in the hand: in the
    # silicone nothing pulls them apart (going in, the face pushes the halves together; coming out, the lip
    # squeezes the narrowing back half toward the face).
    half = WALL / 2
    tongue = loft(sl, half + SLEEVE_GAP, Y_SPLIT - 0.5, Y_SPLIT + SLEEVE_L) - loft(sl, WALL, Y_SPLIT - 1.0, Y_SPLIT + SLEEVE_L + 0.5)
    back -= loft(sl, half, Y_SPLIT - 0.5, Y_SPLIT + SLEEVE_L + 0.2) - loft(sl, WALL + 0.5, Y_SPLIT - 1.0, Y_SPLIT + SLEEVE_L + 0.7)
    yb = Y_SPLIT + 2.0                    # bump sits behind a 1.2 mm lip of the back half: it has to flex over it
    r = at(sl, yb)
    x_out = r[1] - half - SLEEVE_GAP                                # tongue's outer face at the bump
    # the back half narrows, so the lip in front of the window is wider than the wall at the bump:
    # measure the lip's inner face at its narrowest and make the bump stick TAB_BUMP past THAT
    A = lambda y: float(np.interp(y, sl[:, 0], sl[:, 1]))
    x_lip = min(A(Y_SPLIT + t) for t in np.linspace(0, 1.2, 7)) - half
    bump = x_lip + TAB_BUMP - x_out
    for sx in (-1, 1):
        pts = [(x_out - 0.3, yb - 0.5), (x_out + bump, yb - 0.3), (x_out + bump, yb + 0.1), (x_out - 0.3, yb + 0.95)]  # back half slides on from +y: long ramp on +y, steep catch toward the face
        cs = CrossSection([pts]) if CrossSection([pts]).area() > 0 else CrossSection([pts[::-1]])
        w = Manifold.extrude(cs, TAB_W).translate([0, 0, r[4] - TAB_W / 2])
        print(f'  detent: bump {bump:.2f} mm tall, catches the lip by {TAB_BUMP} mm') if sx > 0 else None
        tongue += w if sx > 0 else w.mirror([1, 0, 0])
        x0, x1 = sorted((sx * (x_out - 0.3), sx * 40))
        back -= bx(x0, x1, yb - 0.6, yb + 1.1, r[4] - TAB_W / 2 - 0.3, r[4] + TAB_W / 2 + 0.3)
    sleeve = tongue
    front += sleeve
    parts = dict(sl=sl, Y_SPLIT=Y_SPLIT, y_in_back=y_in_back, y_far=y_far, inner=inner)
    return front, back, parts


def xiao_boxes(y_in_back, overhang=0.6):
    pcb = bx(-PCB_W / 2, PCB_W / 2, y_in_back - PCB_L, y_in_back, PCB_TOP - PCB_T, PCB_TOP)
    sock = rrect_y(SOCK_W, SOCK_H, SOCK_H / 2 - 0.01, y_in_back - 7.35 + overhang, y_in_back + overhang, SOCK_ZC)
    can = bx(-PCB_W / 2 + 1.2, PCB_W / 2 - 1.2, y_in_back - PCB_L + 0.6, y_in_back - 8.0, PCB_TOP, PCB_TOP + 2.6)
    return pcb, sock, can


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.array(mesh.vert_properties)[:, :3], np.array(mesh.tri_verts), process=False)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    front, back, P = build()
    sl = P["sl"]
    print(f"split at y = {P['Y_SPLIT']:.1f}; widest {2 * sl[:, 1].max():.1f} x {2 * sl[:, 2].max():.1f} mm; "
          f"lip (v5 cork) {2 * at(sl, Y_V5_END)[1]:.1f} x {2 * at(sl, Y_V5_END)[2]:.1f}")
    for y in (-54, -50, -46, -40, -35, -30, -26, -21, -18, -16, -14, -12, -10, -9.5):
        r = at(sl, y)
        print(f"  y {r[0]:6.1f}: outside {2 * r[1]:5.1f} x {2 * r[2]:5.1f}  e {r[3]:.2f}  z centre {r[4]:.1f}")
    ok = True
    print("front one piece:", len(front.decompose()) == 1, " back one piece:", len(back.decompose()) == 1)
    ok &= len(front.decompose()) == 1 and len(back.decompose()) == 1
    print(f"front {front.volume() * 1.24 / 1000:.1f} g, back {back.volume() * 1.24 / 1000:.1f} g (PLA)")
    print("front vs back overlap", round((front ^ back).volume(), 3))
    ok &= (front ^ back).volume() < 0.05
    pcb, sock, can = xiao_boxes(P["y_in_back"])
    for nm, b in (("PCB", pcb), ("socket", sock), ("can", can)):
        for pn, part in (("front", front), ("back", back)):
            v = (b ^ part).volume()
            print(f"  {nm} vs {pn}: {v:.3f}")
            ok &= v < 0.01
    # room inside: one way the battery and the BMP280 fit (they can go any other way too)
    sl_in = P["inner"]
    battery = bx(*m5.BATTERY)                    # v8: exactly where they sat in v5 (proven in the hand)
    bmp = bx(*m5.SENSOR)
    for nm, part in (("battery", battery), ("BMP280", bmp)):
        out_of = (part - sl_in).volume()
        hit = (part ^ (front + back)).volume() + (part ^ (pcb + sock + can)).volume()
        print(f"  {nm}: outside the inside {out_of:.2f} mm3, hits parts {hit:.2f} mm3")
        ok &= out_of < 0.01 and hit < 0.01
    to_tm(battery + bmp).export(os.path.join(OUT, "_battery-bmp-dummy-body-frame.stl"))
    # the skull vs the cast pocket: how far it pushes into the silicone (only the cork at the face should)
    cast = hm.masks()
    sk_m = front + back
    tm_out = to_tm(loft(sl))
    pts, _ = trimesh.sample.sample_surface_even(tm_out, 20000)
    lo, h = cast["lo"], hm.h
    din = ndimage.distance_transform_edt(~cast["space"]) * h            # outside the pocket: depth into silicone
    d = ndimage.map_coordinates(din, [(pts[:, i] - lo[i]) / h for i in range(3)], order=1)
    for y0_, y1_ in ((-55, -49), (-49, -40), (-40, -29), (-29, -17)):
        sel = (pts[:, 1] >= y0_) & (pts[:, 1] < y1_)
        print(f"  pushes into the silicone, y {y0_}..{y1_}: max {d[sel].max():.2f} mm, 95% {np.percentile(d[sel], 95):.2f} mm")
    # print overhang of the back half (open edge down): steepest outside slope from vertical
    r = sl[sl[:, 0] >= P["Y_SPLIT"]]
    dy = np.diff(r[:, 0])
    ang_a = np.degrees(np.arctan(-np.diff(r[:, 1]) / dy)).max()
    ang_b = np.degrees(np.arctan(-np.diff(r[:, 2]) / dy)).max()
    print(f"  back half printed open edge down: steepest overhang {max(ang_a, ang_b):.0f} deg from vertical")
    v5_in = mm.to_manifold(trimesh.load(os.path.join(HERE, "face-module-v5", "_shell-body-frame.stl")))
    print(f"inside volume {sl_in.volume() / 1000:.1f} cm3")
    plate = mm.to_manifold(trimesh.load(os.path.join(HERE, "face-module-v5", "_plate-v5.1-body-frame.stl")))
    pv = (plate ^ front).volume()
    print(f"  v5.1 face plate vs skull front: overlap {pv:.2f} mm3")
    ok &= pv < 0.5
    # collar vs the dummies and the battery
    pcb2, sock2, can2 = xiao_boxes(P["y_in_back"])
    print(f"  collar area: battery hits back {(battery ^ back).volume():.2f} mm3")
    print("ALL OK" if ok else "CHECK FAILED")
    trimesh_front, trimesh_back = to_tm(front), to_tm(back)
    trimesh_front.export(os.path.join(OUT, "_skull-front-body-frame.stl"))
    trimesh_back.export(os.path.join(OUT, "_skull-back-body-frame.stl"))
    to_tm(pcb + sock + can).export(os.path.join(OUT, "_xiao-dummy-body-frame.stl"))
    # print orientation: front half open edge down (like the v5 shell), back half on its back face.
    # Both need tree supports (build plate only) under their inside ceilings: see the overhang report.
    f = front.rotate([-90, 0, 0])
    f = f.translate([0, 0, -f.bounding_box()[2]])
    b = back.rotate([-90, 0, 0])                 # back face on the bed: the collar grows up
    b = b.translate([0, 0, -b.bounding_box()[2]])
    to_tm(f).export(os.path.join(OUT, "skull-front.stl"))
    to_tm(b).export(os.path.join(OUT, "skull-back.stl"))
