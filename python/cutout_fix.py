"""
App entry point for the EXACT fix_cutout.py.

fix_cutout.py (next to this file) is the original script, unchanged - this wrapper only feeds it bytes and
returns bytes, so the result is identical to running the script on the same inputs.

fix(cutout_png, original_img, stage2_mask_png=b'') -> PNG bytes
  cutout_png        the cutout PNG WITH the blue stage-1 circles drawn on it (same as the script's --cutout)
  original_img      the original photo (same as --original)
  stage2_mask_png   optional: white-on-black PNG, same size as the photo, with the stage-2 circles
                    (what the script gets from the screenshot via SIFT). Empty = stage 1 only.
Needs: numpy, scipy, pillow, opencv (cv2).
"""
import io

import numpy as np
from PIL import Image

import fix_cutout as F


def fix(cutout_png, original_img, stage2_mask_png=b''):
    base, O = F.stage1(io.BytesIO(bytes(cutout_png)), io.BytesIO(bytes(original_img)))
    out = base
    if stage2_mask_png and len(stage2_mask_png):
        bw = np.asarray(Image.open(io.BytesIO(bytes(stage2_mask_png))).convert('L')) > 127
        out = F.stage2(base, O, bw)
    buf = io.BytesIO()
    Image.fromarray(out, 'RGBA').save(buf, 'PNG')
    return buf.getvalue()
