# split the 5 letters of the logo image into masks (no clouds / stars / heart)
# Written with help from Claude.
import numpy as np, sys
from PIL import Image
from skimage.color import rgb2hsv, rgb2lab
from skimage import morphology, measure, segmentation, filters
from scipy import ndimage as ndi
im = np.asarray(Image.open('src/logo.webp').convert('RGB')).astype(float) / 255
hsv = rgb2hsv(im); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
col = S > 0.18
col = morphology.binary_opening(col, morphology.disk(3))
# keep only the big coloured blob(s) in the letter band (drops stars, heart, clouds)
lab = measure.label(col)
keep = np.zeros_like(col)
for r in measure.regionprops(lab):
    if r.area > 20000: keep |= lab == r.label
mask = morphology.binary_closing(keep, morphology.disk(6))
# fill glare spots (small holes) but keep the P / O counters (big holes)
holes = ndi.binary_fill_holes(mask) & ~mask
hl = measure.label(holes)
for r in measure.regionprops(hl):
    if r.area < 6000: mask[hl == r.label] = True
# markers: hue cores in x ranges
Hd = H * 360
def core(x0, x1, cond):
    m = np.zeros_like(mask); m[:, x0:x1] = True
    return m & mask & cond
cores = [
    core(180, 480, ((Hd > 320) | (Hd < 10)) & (S > 0.45)),   # P pink
    core(500, 800, (Hd > 255) & (Hd < 285) & (S > 0.25)),    # P purple
    core(760, 1120, (Hd > 190) & (Hd < 215) & (S > 0.45)),   # O blue
    core(1060, 1440, (Hd > 300) & (Hd < 330) & (S > 0.35)),  # M pink
    core(1460, 1800, (Hd > 160) & (Hd < 190) & (S > 0.3)),   # O mint
]
markers = np.zeros(mask.shape, int)
for i, c in enumerate(cores):
    c = morphology.binary_erosion(c, morphology.disk(4))
    l = measure.label(c)
    if l.max() == 0: sys.exit(f'no core {i}')
    big = max(measure.regionprops(l), key=lambda r: r.area)
    markers[l == big.label] = i + 1
labc = rgb2lab(im)
grad = sum(filters.sobel(labc[..., k]) for k in range(3))
labels = segmentation.watershed(grad, markers, mask=mask)
np.save('labels.npy', labels)
pal = np.array([[255,255,255],[255,60,140],[160,110,240],[60,150,240],[240,120,210],[90,220,200]], np.uint8)
out = pal[labels]
out[segmentation.find_boundaries(labels)] = 0
Image.fromarray(out).crop((100, 550, 1900, 1350)).save('labels.png')
for i in range(1, 6):
    ys, xs = np.nonzero(labels == i); print(i, (labels == i).sum(), xs.min(), xs.max(), ys.min(), ys.max())
