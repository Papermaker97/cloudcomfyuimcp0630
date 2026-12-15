# make a lite stacked variant: python variant.py SRC_DIR SCALE OUT.stl   (Written with help from Claude.)
import manifold3d as mf, trimesh, numpy as np, sys
src, sc, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; G = 1.5
z = 0; parts = []
for n in ['4_M_pink','5_O_mint','3_O_blue','1_P_pink','2_P_purple']:
    m = trimesh.load(f'{src}/ppomo-letter-{n}.stl'); m.merge_vertices(); m.apply_scale(sc)
    s = mf.Manifold(mf.Mesh(vert_properties=m.vertices.astype(np.float32), tri_verts=m.faces.astype(np.uint32))).simplify(0.04).to_mesh()
    t = trimesh.Trimesh(np.asarray(s.vert_properties)[:, :3], np.asarray(s.tri_verts), process=False)
    b = t.bounds; t.apply_translation([-(b[0,0]+b[1,0])/2, -(b[0,1]+b[1,1])/2, z-b[0,2]]); z += t.extents[2] + G; parts.append(t)
P = trimesh.util.concatenate(parts); P.apply_translation([128,128,0]); P.export(out)
print(out, 'faces', len(P.faces), 'watertight', P.is_watertight, 'size', (P.bounds[1]-P.bounds[0]).round(1).tolist(), 'shell cm3', round(P.volume/1000,1))
