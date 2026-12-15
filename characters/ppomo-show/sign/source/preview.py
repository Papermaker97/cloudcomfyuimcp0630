import numpy as np, trimesh, fast_simplification, glob
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def shade(ax, mesh, color, view):
    v, f = fast_simplification.simplify(mesh.vertices.astype(np.float32), mesh.faces.astype(np.int32), target_reduction=0.9)
    m = trimesh.Trimesh(v, f)
    n = m.face_normals; L = np.array([-0.4, 0.5, 0.9]); L /= np.linalg.norm(L)
    k = np.clip(n @ L, 0, 1) * 0.75 + 0.25
    cols = np.array(color)[None, :] * k[:, None]
    pc = Poly3DCollection(m.vertices[m.faces], facecolors=np.clip(cols, 0, 1), linewidths=0)
    ax.add_collection3d(pc)
    b = m.bounds; c = b.mean(0); r = (b[1] - b[0]).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(*view); ax.set_axis_off()
fig = plt.figure(figsize=(14, 9))
ax = fig.add_subplot(2, 1, 1, projection='3d')
shade(ax, trimesh.load('out/ppomo-sign-letters-assembled.stl'), (0.95, 0.93, 0.95), (55, -90))
ax.set_title('assembled, 450 mm wide (white = print colour)')
for i, f in enumerate(sorted(glob.glob('out/ppomo-letter-*.stl'))):
    ax = fig.add_subplot(2, 5, 6 + i, projection='3d')
    shade(ax, trimesh.load(f), (0.95, 0.93, 0.95), (25, -60))
    ax.set_title(f.split('letter-')[1][:-4], fontsize=9)
plt.tight_layout(); plt.savefig('out/preview.png', dpi=110)
