"""
Ppomo: XIAO clip TEST PIECE (before the v7 cap).

The v7 cap will hold the XIAO nRF52840 Plus so its USB-C socket sits right at the cap's back face, like
AirPods. The board's underside (sensor and battery wires) and its long edges (solder blobs) are kept
free; the board is held only by clean surfaces:
  * BACK WALL with a window the socket passes through. The board's end rests on the inside of the wall:
    pulling the cable out cannot pull the board out.
    On the outside a shallow pocket (12.8 x 7.0) lets the plug's overmold sink in, so the socket face may
    sit a little below the surface and the plug still goes all the way in.
  * ROOF over the board (above the shield can) with a HOOK at its end. The hook catches the middle of the
    board's far short edge (no pads there): pushing the cable in cannot push the board in. A small jaw
    under the hook stops the far end from dropping.
  To put the board in: socket into the window, lift the roof's tab a little, lower the far end, let go.

How far the socket sticks out past the board's end is not measured yet, so there are THREE pieces, one
notch / two / three on the bottom edge of the wall:
    1 notch: socket sticks out 0.3 mm     2 notches: 0.7 mm     3 notches: 1.1 mm
Pick the one where the board's end touches the inside of the wall AND the socket face is about level
with the floor of the outer pocket. Also check: does the hook drop behind the board with a click, is
there play front-to-back or up-and-down?

Print: as exported (roof flat on the bed, wall and hook standing up), no supports, 0.12-0.16 mm layers.
About 1.5 g each.

Design frame: y along the board (0 = the outer face of the wall, the board goes toward +y), z up,
PCB top at z = 0.
Written for the Ppomo project with help from Claude.
"""
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-module-v7")

# XIAO nRF52840 Plus (datasheet sizes; PCB thickness and socket overhang NOT measured yet)
PCB_L, PCB_W, PCB_T_MAX = 21.0, 17.8, 1.2
SOCK_W, SOCK_H = 8.94, 3.26                 # USB-C receptacle shell, on top of the PCB
CAN_H = 3.3                                 # tallest part on top (socket 3.26); the roof clears it

WALL_T = 1.6
WIN_W, WIN_H, WIN_R = SOCK_W + 0.4, SOCK_H + 0.35, 1.3          # window the socket passes through
POCK_W, POCK_H, POCK_R = 12.8, 7.0, 3.0                          # plug overmold relief (spec: <= 12.35 x 6.5)
PLATE_X, PLATE_Z0 = 12.0, -4.0
ROOF_Z0 = CAN_H + 0.4                       # 3.7: underside of the roof
ROOF_T, ROOF_HALF_W = 1.6, 7.0
PLAY = 0.1                                  # board length play
HOOK_T, HOOK_HALF_W = 1.6, 2.0
JAW_D, JAW_T = 0.8, 0.6
TAB_L = 3.0
PLATE_Z1 = ROOF_Z0 + ROOF_T                 # wall top = roof top: both sit flat on the bed


def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect_y(w, h, r, y0, y1, zc):
    cs = CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, JoinType.Round, circular_segments=48)
    # extrude along +z, then turn so the extrusion runs along +y
    return Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, zc])


def build(overhang, notches):
    sock_zc = SOCK_H / 2
    plate = bx(-PLATE_X, PLATE_X, 0, WALL_T, PLATE_Z0, PLATE_Z1)
    plate -= rrect_y(WIN_W, WIN_H, WIN_R, -1, WALL_T + 1, sock_zc)
    pocket_d = WALL_T - overhang                                   # socket face sits on the pocket floor
    pocket = Manifold.hull(rrect_y(POCK_W, POCK_H, POCK_R, -1, pocket_d - 0.4, sock_zc) +
                           rrect_y(POCK_W - 0.8, POCK_H - 0.8, POCK_R - 0.4, pocket_d - 0.4, pocket_d, sock_zc))
    plate -= pocket
    # mouth chamfer 0.4 mm
    plate -= Manifold.hull(rrect_y(POCK_W + 0.8, POCK_H + 0.8, POCK_R + 0.4, -0.5, 0.0, sock_zc) +
                           rrect_y(POCK_W, POCK_H, POCK_R, 0.4, 0.41, sock_zc))
    for i in range(notches):                                       # id notches on the bottom edge
        x = -6 + i * 3
        plate -= bx(x - 0.6, x + 0.6, -1, WALL_T + 1, PLATE_Z0 - 1, PLATE_Z0 + 1.0)

    y_end = WALL_T + PCB_L + PLAY                                  # board's far edge (catch face)
    roof = bx(-ROOF_HALF_W, ROOF_HALF_W, WALL_T - 0.01, y_end + HOOK_T + TAB_L, ROOF_Z0, ROOF_Z0 + ROOF_T)
    hook = bx(-HOOK_HALF_W, HOOK_HALF_W, y_end, y_end + HOOK_T, -PCB_T_MAX - 0.15 - JAW_T, ROOF_Z0 + 0.01)
    jaw = bx(-HOOK_HALF_W, HOOK_HALF_W, y_end - JAW_D, y_end + 0.01, -PCB_T_MAX - 0.15 - JAW_T, -PCB_T_MAX - 0.15)
    piece = plate + roof + hook + jaw
    return piece


def board(overhang):
    pcb = bx(-PCB_W / 2, PCB_W / 2, WALL_T, WALL_T + PCB_L, -PCB_T_MAX, 0)
    sock = rrect_y(SOCK_W, SOCK_H, SOCK_H / 2 - 0.01, WALL_T - overhang, WALL_T - overhang + 7.35, SOCK_H / 2)
    can = bx(-PCB_W / 2 + 1.2, PCB_W / 2 - 1.2, WALL_T + 8.2, WALL_T + PCB_L - 0.4, 0, 2.6)
    return pcb, sock, can


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.array(mesh.vert_properties)[:, :3], np.array(mesh.tri_verts), process=False)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ok = True
    for overhang, n in ((0.3, 1), (0.7, 2), (1.1, 3)):
        p = build(overhang, n)
        pcb, sock, can = board(overhang)
        hit = [(nm, (p ^ b).volume()) for nm, b in (("PCB", pcb), ("socket", sock), ("can", can))]
        one = len(p.decompose()) == 1
        print(f"overhang {overhang}: one piece {one}, volume {p.volume():.0f} mm3 (~{p.volume() * 1.24 / 1000:.2f} g PLA)",
              ", ".join(f"{nm} overlap {v:.3f}" for nm, v in hit))
        ok &= one and all(v < 1e-3 for _, v in hit)
        # print orientation: roof top on the bed (flip z), sitting at z = 0
        q = p.mirror([0, 0, 1])
        q = q.translate([0, 0, -q.bounding_box()[2]])
        to_tm(q).export(os.path.join(OUT, f"xiao-clip-test-{n}-notch.stl"))
        if n == 2:
            to_tm(p).export(os.path.join(OUT, "_xiao-clip-test-design-frame.stl"))
            to_tm(pcb + sock + can).export(os.path.join(OUT, "_xiao-board-dummy.stl"))
    print("ALL OK" if ok else "CHECK FAILED")
