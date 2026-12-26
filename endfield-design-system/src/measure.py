"""Compare rendered slides with ranges measured on 50 source screens.
usage: python3 src/measure.py dir/of/pngs [ui|program|skin]
ui: working screens, yellow is a mark. program: yellow is a field, so only a second hue is limited.
skin: news slides carry their own hues, so only crowding is checked."""
import sys, glob, os
import numpy as np
from PIL import Image
mode = sys.argv[2] if len(sys.argv) > 2 else 'ui'; bad = 0
if mode not in ('ui', 'program', 'skin'): sys.exit('mode must be ui, program or skin')
print('slide  calm%  yellow%  colour%  hues  ground')
for f in sorted(q for q in glob.glob(sys.argv[1] + '/*.png') if os.path.basename(q)[:-4].replace('s-', '').isdigit()):
    n = str(int(os.path.basename(f)[:-4].replace('s-', '')))
    a = np.asarray(Image.open(f).convert('RGB').resize((960, 540), 3)).astype(int)
    g = a.mean(2); e = np.abs(np.diff(g, axis=1))[:539, :959] + np.abs(np.diff(g, axis=0))[:539, :959]
    cells = (e > 24)[:520, :940].reshape(26, 20, 47, 20).mean((1, 3)); calm = (cells < .02).mean() * 100
    hsv = np.asarray(Image.fromarray(a.astype('uint8')).convert('HSV')).astype(int)
    sat = (hsv[..., 1] > 115) & (hsv[..., 2] > 90); h = hsv[..., 0] * 360 / 255
    yel = (sat & (h > 38) & (h < 64)).mean() * 100
    share = [(sat & (h >= lo) & (h < hi)).mean() * 100 for lo, hi in ((0, 15), (15, 38), (38, 64), (64, 170), (170, 255), (255, 345))]
    hues = sum(s > .3 for s in share); w = []
    if calm < 35: w.append('crowded: remove or group parts')
    if mode == 'ui' and yel > 4: w.append('yellow is a field, not a mark')
    if mode == 'ui' and hues > 3: w.append('too many hues')
    if mode == 'program' and sum(share) - yel > 6: w.append('second hue is too large')
    bad += bool(w)
    print(f"{n:>5}  {calm:5.0f}  {yel:7.2f}  {sum(share):7.2f}  {hues:4}  {'dark' if np.median(g) < 90 else 'light'}  {'; '.join(w)}")
sys.exit(1 if bad else 0)
