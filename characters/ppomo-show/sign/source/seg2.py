# letters from the flat logo (dark outlines): each letter = a colour area closed by the dark outline
# Written with help from Claude.
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
from skimage.color import rgb2hsv
UP = 6
im = Image.open('src/logo2.png').convert('RGBA')
W, H = im.size
big = im.resize((W * UP, H * UP), Image.BICUBIC)
a = np.asarray(big).astype(float) / 255
rgb, al = a[..., :3], a[..., 3]
hsv = rgb2hsv(rgb)
dark = (rgb.max(-1) < 0.42) & (al > 0.5)
dark = morphology.closing(dark, morphology.disk(2))
free = ~dark & (al > 0.5)
lab = measure.label(free, connectivity=1)
cands = []
for r in measure.regionprops(lab, intensity_image=hsv[..., 1]):
    if r.area > 150000 * UP * UP / 36 and r.intensity_mean > 0.2:
        cands.append((r.centroid[1], r.label, r.area, r.intensity_mean))
cands.sort()
print(len(cands), [(round(c[0] / UP), c[2], round(c[3], 2)) for c in cands])
letters = np.zeros(lab.shape, int)
for i, (cx, l, area, s) in enumerate(cands, 1):
    m = ndi.binary_fill_holes(lab == l)      # glossy highlights inside the colour (no outline around them)
    # counters (P / O holes) are white areas closed by the outline: they are separate areas, so they stay holes
    letters[m & (letters == 0)] = i
# give each letter the outline around it: dark pixels go to the nearest letter, up to the outline's width
dist, idx = ndi.distance_transform_edt(letters == 0, return_indices=True)
near = letters[idx[0], idx[1]]
grow = (letters == 0) & dark & (dist <= 4.5 * UP / 2)
full = letters.copy(); full[grow] = near[grow]
np.save('letters2.npy', full); np.save('dark2.npy', dark)
pal = np.array([[255,255,255],[255,60,140],[160,110,240],[60,150,240],[240,120,210],[90,220,200]], np.uint8)
out = pal[np.clip(full, 0, 5)]
Image.fromarray(out).resize((W * 2, H * 2)).save('letters2.png')
