# greedy raster nesting of the 5 letter footprints on a bed (1 mm grid). Written with help from Claude.
import trimesh, numpy as np, sys, json
from scipy import ndimage as ndi
from shapely.geometry import Polygon
from shapely import affinity
from rasterio import features as rf
S='/home/user/cloudcomfyuimcp0630/characters/ppomo-show/sign/stl'
import os
N=os.environ.get('LET','4_M_pink,5_O_mint,3_O_blue,1_P_pink,2_P_purple').split(',')
BX,BY=map(int,sys.argv[1].split('x')); GAP=float(sys.argv[2]) if len(sys.argv)>2 else 4; M=3
meshes={n:trimesh.load(f'{S}/ppomo-letter-{n}.stl') for n in N}
def foot(m):
    sec=m.section([0,0,1],[0,0,0.1]); pl,T=sec.to_planar(); pts=[p for p in pl.polygons_full]
    from shapely.ops import unary_union
    g=unary_union(pts); g=affinity.affine_transform(g,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]])
    return Polygon(g.exterior) if g.geom_type=='Polygon' else unary_union([Polygon(x.exterior) for x in g.geoms])
occ=np.zeros((BY,BX),bool); occ[:M,:]=occ[-M:,:]=occ[:,:M]=occ[:,-M:]=True
place={}
for n in N:
    f0=foot(meshes[n]); best=None
    for ang in range(0,360,5):
        f=affinity.rotate(f0,ang,origin=(0,0)); x0,y0,x1,y1=f.bounds; f=affinity.translate(f,-x0,-y0)
        w,h=int(np.ceil(x1-x0))+1,int(np.ceil(y1-y0))+1
        if w>BX or h>BY: continue
        mk=rf.rasterize([f],out_shape=(h,w),all_touched=True).astype(bool)
        mkd=ndi.binary_dilation(mk,iterations=int(GAP))
        # positions where the dilated mask doesn't hit occupied: correlate
        from scipy.signal import fftconvolve
        hit=fftconvolve(occ.astype(float),mk[::-1,::-1].astype(float),mode='valid')>0.5
        # also need the shape within bed: valid mode ensures
        ys,xs=np.nonzero(~hit)
        if len(ys)==0: continue
        k=np.lexsort((xs,ys))[0]; cand=(ys[k],xs[k],ang,f,mkd,mk)
        if best is None or (cand[0],cand[1])<(best[0],best[1]): best=cand
    if best is None: print(sys.argv[1],'FAIL at',n,'placed',list(place)); sys.exit(1)
    y,x,ang,f,mkd,mk=best
    Y0,X0=max(0,y-int(GAP)),max(0,x-int(GAP))
    sl=occ[y:y+mkd.shape[0],x:x+mkd.shape[1]]; occ[y:y+mk.shape[0],x:x+mk.shape[1]]|=ndi.binary_dilation(np.pad(mk,int(GAP)),iterations=int(GAP))[int(GAP):int(GAP)+mk.shape[0],int(GAP):int(GAP)+mk.shape[1]]
    # crude: also mark the dilation outside the mask box
    big=np.zeros_like(occ); big[y:y+mk.shape[0],x:x+mk.shape[1]]=mk; occ|=ndi.binary_dilation(big,iterations=int(GAP))
    place[n]=(int(x),int(y),ang)
print(sys.argv[1],'OK',place)
scene=[]
for n,(x,y,ang) in place.items():
    m=meshes[n].copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang),[0,0,1]))
    b=m.bounds; m.apply_translation([x-b[0,0],y-b[0,1],0]); scene.append(m)
P=trimesh.util.concatenate(scene); print('bounds',P.bounds.round(1).tolist()); P.export(f'plate_{sys.argv[1]}.stl')
json.dump(place,open(f'plate_{sys.argv[1]}.json','w'))
