"""
Ppomo face module v3: three face candidates for the separate FACE PLATE.

The face plate is a 3 mm plate that follows the body's front surface inside the 41 x 23 mm face opening. It is
printed STANDING (its face vertical), so the layer lines run straight across the face, not in contour rings,
and is glued onto the closed front wall of the shell. The seal never depends on the glue.

Every candidate's MOUTH is the pull grip: a groove at least 1.6 mm wide and 2.6 mm deep with an undercut
under its top edge, so a fingernail hooks in and pulls the face out.

  python make_face_candidates.py   ->   face-candidates/<name>-plate.stl + _render/*.json (for the pictures)
Written for the Ppomo project with help from Claude.
"""
import json
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

import make_mold_v1 as v1
from make_hollow_mold import mm, sk, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "face-candidates")
Z0 = sk.WIN_Z
PLATE_T = 3.0
SEAL = 0.5

bt = trimesh.load(mm.BODY_STL)
BODY = mm.to_manifold(bt)


def surf_y(x, z):
    """y of the body's front surface at (x, z)."""
    hit = bt.ray.intersects_location([[x, -90.0, z]], [[0, 1, 0]], multiple_hits=False)[0]
    return float(hit[0][1])


def window(extra=0.0, y0=-90.0, y1=-30.0):
    cs = CrossSection([superellipse(sk.WIN_A + extra, sk.WIN_B + extra, sk.WIN_E, 192).tolist()])
    return Manifold.extrude(cs, y1 - y0).rotate([-90, 0, 0]).mirror([0, 0, 1]).translate([0, y0, Z0])


def ellipsoid(c, r):
    return Manifold.sphere(1.0, 48).scale(list(r)).translate(list(c))


def on_surface(x, z, depth=0.0):
    return np.array([x, surf_y(x, z) + depth, z])


def tube(points, r, ry=None):
    """a chain of spheres (hulled pairwise) through 3D points: a rounded groove cutter or a raised line."""
    ry = ry or r
    out = Manifold()
    balls = [ellipsoid(p, (r, ry, r)) for p in points]
    for a, b in zip(balls[:-1], balls[1:]):
        out += Manifold.batch_hull([a, b])
    return out


def curve(fn, n=24):
    return [fn(t) for t in np.linspace(0, 1, n)]


# ---------- features ----------
def groove(pts2d, width=1.7, depth=2.6, undercut=0.9):
    """mouth groove along a 2D (x, z) line, cut normal to the face (y), with an undercut under its top edge."""
    cut = tube([on_surface(x, z, 0.0) for x, z in pts2d], width / 2, depth)
    # undercut: the same line, shifted up and set deeper, so the top lip hangs over the groove
    cut += tube([on_surface(x, z + undercut, 0.0) + [0, 1.7, 0] for x, z in pts2d], width / 2, 1.0)
    return cut


def paint_disc(x, z, rx, rz, depth=0.8):
    """a shallow recess (to fill with paint) and the paint itself (for the picture)."""
    p = on_surface(x, z)
    rec = ellipsoid(p, (rx, depth, rz))
    return rec, rec ^ window(0.0)


def candidates(pink=True):
    c = {}

    # A: big round eyes (black paint) with a white highlight, small U smile, blush
    feats = dict(cut=Manifold(), add=Manifold(), black=Manifold(), pink=Manifold(), white=Manifold())
    for s in (-1, 1):
        rec, paint = paint_disc(s * 10.0, 18.6, 3.1, 3.5, 1.0)
        feats["cut"] += rec; feats["black"] += paint
        hl = ellipsoid(on_surface(s * 10.0 + 1.1, 19.9, -0.55), (0.95, 0.6, 0.95))
        feats["white"] += hl
        rec, paint = paint_disc(s * 15.2, 14.0, 2.6, 1.7, 0.5)
        feats["cut"] += rec; feats["pink"] += paint
    u = curve(lambda t: (-2.8 + 5.6 * t, 14.6 - 1.9 * np.sin(np.pi * t)))
    feats["cut"] += groove(u)
    c["A-big-round-eyes"] = (feats, "A  큰 동그란 눈 + 작은 U 미소")

    # B: happy closed eyes (raised arcs) + wide w mouth, blush
    feats = dict(cut=Manifold(), add=Manifold(), black=Manifold(), pink=Manifold(), white=Manifold())
    for s in (-1, 1):
        arc = curve(lambda t: (s * 10.5 + 3.2 * np.cos(np.pi * t), 18.0 + 2.2 * np.sin(np.pi * t)))
        feats["add"] += tube([on_surface(x, z, -0.2) for x, z in arc], 0.75, 0.9)
        rec, paint = paint_disc(s * 15.4, 14.2, 2.6, 1.7, 0.5)
        feats["cut"] += rec; feats["pink"] += paint
    w = curve(lambda t: (-4.6 + 4.6 * t, 14.8 - 2.0 * np.sin(np.pi * t))) + \
        curve(lambda t: (4.6 * t, 14.8 - 2.0 * np.sin(np.pi * t)))[1:]
    feats["cut"] += groove(w)
    c["B-happy-eyes"] = (feats, "B  웃는 눈 ^^ + 큰 ω 입")

    # C: tall oval eyes (raised domes, black) + open D smile (a pocket you can hook easily), tongue, blush
    feats = dict(cut=Manifold(), add=Manifold(), black=Manifold(), pink=Manifold(), white=Manifold())
    for s in (-1, 1):
        dome = ellipsoid(on_surface(s * 9.6, 18.8, 0.3), (2.6, 1.3, 3.4))
        feats["black"] += dome - BODY.translate([0, 0.0, 0])
        hl = ellipsoid(on_surface(s * 9.6 + 0.9, 20.2, -0.95), (0.8, 0.5, 0.8))
        feats["white"] += hl
        if pink:
            rec, paint = paint_disc(s * 15.0, 14.0, 2.4, 1.6, 0.5)
            feats["cut"] += rec; feats["pink"] += paint
    # open smile: flat top, round bottom; 8 x 3.6 mm, 2.8 mm deep, undercut under the top edge
    pts = [(x, 15.2) for x in np.linspace(-3.6, 3.6, 9)]
    bowl = curve(lambda t: (-3.6 + 7.2 * t, 15.2 - 3.0 * np.sin(np.pi * t)), 20)
    mouth = Manifold.batch_hull([ellipsoid(on_surface(x, z, 0.0), (0.6, 2.8, 0.6)) for x, z in pts + bowl])
    under = Manifold.batch_hull([ellipsoid(on_surface(x, z + 0.9, 1.9), (0.6, 0.9, 0.6)) for x, z in pts[1:-1]])
    feats["cut"] += mouth + under
    tongue = ellipsoid(on_surface(0.0, 12.8, 2.6), (2.2, 0.5, 1.2))
    if pink:
        feats["pink"] += tongue
    c["C-open-smile"] = (feats, "C  큰 타원 눈 + 활짝 벌린 입")
    return c


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "_render"), exist_ok=True)
    plate0 = window(SEAL) ^ (BODY - BODY.translate([0, PLATE_T, 0]))
    # the plate also fills the gap between the body surface and the opening edge (flush look)
    def dump(m, path):
        t = mm.to_trimesh(m)
        json.dump({"v": np.round(t.vertices, 3).ravel().tolist(), "f": t.faces.ravel().tolist()}, open(path, "w"))

    dump(BODY - window(SEAL, -90.0, -40.0), os.path.join(OUT, "_render", "body.json"))
    for name, (f, label) in candidates().items():
        plate = (plate0 + (f["add"] ^ window(SEAL))) - f["cut"]
        print(name, "one piece:", len(plate.decompose()) == 1, f"volume {plate.volume():.0f} mm3")
        dump(plate, os.path.join(OUT, "_render", f"{name}-plate.json"))
        for k in ("black", "pink", "white"):
            if not f[k].is_empty():
                dump(f[k], os.path.join(OUT, "_render", f"{name}-{k}.json"))
        t = mm.to_trimesh(plate)
        t.apply_translation(-t.bounds[0])
        v1.save_clean(t, os.path.join(OUT, f"{name}-plate.stl"))
    json.dump({n: l for n, (_, l) in candidates().items()}, open(os.path.join(OUT, "_render", "labels.json"), "w"),
              ensure_ascii=False)
