"""Golden test: the app wrapper must give bit-identical output to running fix_cutout.py itself."""
import os, subprocess, sys, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import fix_cutout as F, cutout_fix as C

W, H = 1200, 1600
rng = np.random.default_rng(1)
noise = cv2.GaussianBlur(rng.integers(0, 255, (H, W, 3)).astype(np.float32), (0, 0), 2.5)
photo = np.clip((noise - noise.mean()) * 6 + 170, 0, 255).astype(np.uint8)          # textured wall (SIFT needs texture)
pi = Image.fromarray(photo); d = ImageDraw.Draw(pi)
d.ellipse((320, 200, 780, 700), fill=(40, 30, 25)); d.rectangle((60, 760, 1140, 1600), fill=(60, 100, 210))
photo = np.array(pi)
m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
dm.ellipse((345, 225, 755, 680), fill=255); dm.rectangle((90, 800, 1100, 1600), fill=255)
cut = np.dstack([photo, np.array(m)])
BLUE = (0, 60, 255)
def circles(im, boxes):
    dd = ImageDraw.Draw(im)
    for b in boxes: dd.ellipse(b, outline=BLUE, width=8)
    return im
c1 = circles(Image.fromarray(cut, 'RGBA'), [(280, 150, 800, 420), (870, 820, 1110, 1060)])          # stage 1: head + right shoulder
c2 = [(15, 760, 260, 1010), (200, 150, 430, 420), (560, 150, 830, 400)]                           # stage 2: sh, left, tr
shot = circles(Image.fromarray(photo), c2)
with tempfile.TemporaryDirectory() as t:
    p = lambda n: os.path.join(t, n)
    c1.save(p('cut.png')); Image.fromarray(photo).save(p('orig.png')); shot.save(p('shot.png'))
    subprocess.run([sys.executable, os.path.join(here, 'fix_cutout.py'), '--cutout', p('cut.png'), '--original', p('orig.png'),
                    '--screenshot', p('shot.png'), '--out', p('cli.png')], check=True)
    cli = np.array(Image.open(p('cli.png')))
    bw = F.register_blue(p('shot.png'), p('orig.png'), H, W)
    Image.fromarray((bw * 255).astype(np.uint8)).save(p('mask.png'))
    out = np.array(Image.open(__import__('io').BytesIO(C.fix(open(p('cut.png'), 'rb').read(), open(p('orig.png'), 'rb').read(), open(p('mask.png'), 'rb').read()))))
assert cli.shape == out.shape, (cli.shape, out.shape)
assert (cli == out).all(), 'wrapper output differs from fix_cutout.py: %d px' % int((cli != out).any(-1).sum())
print('IDENTICAL to fix_cutout.py (%dx%d, %d edited px)' % (W, H, int((cli[..., 3] != cut[..., 3]).sum())))
