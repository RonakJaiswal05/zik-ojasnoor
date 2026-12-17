# cutouts/<p>-shadow.png: feathered contact + ambient shadow, same width/scale as the cut-out,
# black with alpha. Align: the shadow PNG is the cut-out's width + 2*pad wide; its row `anchor_y`
# (stored in the PNG text chunk) sits on the bottle's bottom row.
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *
from PIL import PngImagePlugin
for p in ['aura', 'bloom']:
    b = load_cutout(p); bi = base_info(b); w = b.shape[1]
    pad = int(bi['width'] * 0.5); Wd = w + 2 * pad; Hd = int(bi['width'] * 0.5)
    by = int(Hd * 0.45)
    sh = shadow_layers(Hd, Wd, pad + bi['cx'], by, bi['width'], bi['foot'], contact=0.85, ao=0.42, cast=0)
    im = Image.fromarray(np.dstack([np.zeros((Hd, Wd, 3), np.uint8), (sh * 255).astype(np.uint8)]), 'RGBA')
    meta = PngImagePlugin.PngInfo(); meta.add_text('anchor', 'x_offset=-%d (shadow left = cutout left - %d); anchor_y=%d = cutout bottom row %d' % (pad, pad, by, bi['bottom']))
    im.save(ROOT + 'cutouts/%s-shadow.png' % p, pnginfo=meta)
    print(p, im.size, 'pad', pad, 'anchor_y', by, 'cutout bottom', bi['bottom'])
