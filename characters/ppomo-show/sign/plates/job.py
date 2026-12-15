# plate of given letters side by side, no supports needed (v8 lite). Written with help from Claude.
import trimesh, numpy as np, sys
names=sys.argv[2].split(','); out=sys.argv[1]; x=0; parts=[]
for n in names:
    m=trimesh.load(f'lite8s/ppomo-letter-{n}.stl'); b=m.bounds; m.apply_translation([x-b[0,0],-b[0,1],-b[0,2]]); x+=m.extents[0]+8; parts.append(m)
P=trimesh.util.concatenate(parts); c=(P.bounds[0]+P.bounds[1])/2; P.apply_translation([128-c[0],128-c[1],0]); P.export(out)
print(out,'bounds',P.bounds.round(1).tolist(),'fits256',bool((P.bounds[0][:2]>=2).all() and (P.bounds[1][:2]<=254).all()),'faces',len(P.faces))
