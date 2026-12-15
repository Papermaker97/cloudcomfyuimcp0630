# Stack the 5 hollow letters vertically for one overnight job (supports between layers). Written with help from Claude.
import trimesh, numpy as np, sys
S='/home/user/cloudcomfyuimcp0630/characters/ppomo-show/sign/stl'
ORDER=['4_M_pink','5_O_mint','3_O_blue','1_P_pink','2_P_purple']; G=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
z=0; parts=[]
for n in ORDER:
    m=trimesh.load(f'{S}/ppomo-letter-{n}.stl'); b=m.bounds
    m.apply_translation([-(b[0,0]+b[1,0])/2, -(b[0,1]+b[1,1])/2, z-b[0,2]])
    print(n,'z from',round(z,1),'to',round(z+m.extents[2],1)); z+=m.extents[2]+G; parts.append(m)
P=trimesh.util.concatenate(parts); P.apply_translation([128,128,0]); P.export('ppomo-sign-stack5.stl')
print('stack bounds', P.bounds.round(1).tolist(), 'footprint', (P.bounds[1]-P.bounds[0])[:2].round(1))
