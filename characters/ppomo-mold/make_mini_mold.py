"""Mini Ppomo mold (Winter Show give-aways). Written with help from Claude (Anthropic).

Mini = the plain v6 body (no face: too small to read), scaled to 0.30 (about 22 x 33 x 16 mm, ~6.8 cm3 of silicone each).
The body is round top AND bottom (widest about 1/3 up), so the mold is two parts split at the widest height.
The mini lies upside down: head/ears in the BASE, belly in the LID. Pour through the hole in the lid
(it lands on the belly, where the mark hides). 8 cavities per mold, 4 x 2.

  mini-mold-base.stl : print cavities up
  mini-mold-lid.stl  : already flipped, print cavities up
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mini-mold")
S = 0.30
COLS, ROWS, WALL = 4, 2, 6.0
FLOOR, LID_T = 3.0, 4.0
SPRUE_R, VENT_R = 2.2, 0.8
PIN_R, PIN_H, CLEAR = 2.5, 3.0, 0.2


def M(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def T(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def main():
    os.makedirs(OUT, exist_ok=True)
    body = trimesh.load(os.path.join(HERE, "ppomo-v6-body-110mm.stl"))
    # widest height of the full body (for the split)
    zs = np.arange(1, 50, 0.5)
    areas = []
    for z in zs:
        sec = body.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        areas.append(0 if sec is None else sec.to_2D()[0].area)
    z_wide = float(zs[int(np.argmax(areas))])
    mini = body.copy()
    mini.apply_scale(S)
    mini.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))   # upside down: belly at z = 0
    lo, hi = mini.bounds
    mini.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -hi[2]])
    lo, hi = mini.bounds
    split = -z_wide * S
    w, l = hi[0] - lo[0], hi[1] - lo[1]
    print(f"mini {w:.1f} x {l:.1f} x {hi[2]-lo[2]:.1f} mm, {mini.volume/1000:.2f} cm3 (~{mini.volume/1000*1.07:.1f} g); split {split:.2f}")
    cx, cy = w + WALL, l + WALL
    X, Y = COLS * cx + WALL, ROWS * cy + WALL
    m0 = M(mini)
    base = box(0, X, 0, Y, lo[2] - FLOOR, split)
    lid = box(0, X, 0, Y, split, LID_T)
    for i in range(COLS):
        for j in range(ROWS):
            px, py = WALL + cx * i + w / 2, WALL + cy * j + l / 2
            c = m0.translate([px, py, 0])
            base -= c
            lid -= c
            lid -= Manifold.cylinder(LID_T + 1, SPRUE_R, SPRUE_R * 1.6, 32).translate([px, py, -0.5])   # funnel to the belly
            for sy in (-1, 1):   # vents at both ends of the belly
                lid -= Manifold.cylinder(LID_T + 4, VENT_R, VENT_R, 16).translate([px, py + sy * l * 0.28, -3.0])
    for (x, y) in ((WALL / 2, WALL / 2), (X - WALL / 2, WALL / 2), (WALL / 2, Y - WALL / 2), (X - WALL / 2, Y - WALL / 2)):
        base += Manifold.cylinder(PIN_H, PIN_R, PIN_R * 0.8, 32).translate([x, y, split])
        lid -= Manifold.cylinder(PIN_H + 0.4, PIN_R + CLEAR, PIN_R * 0.8 + CLEAR, 32).translate([x, y, split - 0.01])
    parts = sorted(lid.decompose(), key=lambda m: -m.volume())
    print('lid islands dropped:', [round(m.volume(), 2) for m in parts[1:]])
    lid = parts[0]
    tb, tl = T(base), T(lid)
    tl_print = tl.copy()
    tl_print.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    for t in (tb, tl_print):
        t.merge_vertices()
        t.apply_translation(-t.bounds[0])
    tb.export(os.path.join(OUT, "mini-mold-base.stl"))
    tl_print.export(os.path.join(OUT, "mini-mold-lid.stl"))
    print(f"mold {X:.0f} x {Y:.0f} mm; base {tb.extents[2]:.1f} mm tall, lid {tl_print.extents[2]:.1f} mm; "
          f"watertight {tb.is_watertight} {tl_print.is_watertight}; PLA {tb.volume/1000*1.24:.0f} g + {tl_print.volume/1000*1.24:.0f} g")
    print(f"silicone per pour: {COLS*ROWS*mini.volume/1000*1.07:.0f} g for {COLS*ROWS} minis")


if __name__ == "__main__":
    main()
