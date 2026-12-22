"""Showcase banners: paste the real bottle over the AI bottle using out18/comp.py's method."""
import sys, pathlib
from PIL import Image
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / 'out18'))
sys.path.insert(0, str(H)); import comp_lib as C
SRC = H.parent / 'out17' / 'final'
C.H = H.parent / 'out18'; C.GEN = H / 'gen'; C.OUT = H / 'comp'
SIZE = {'desktop': (1920, 1080), 'mobile': (1086, 1448)}
C.JOBS = {
 'aura-desktop': ('capped', (0.147, 0.229, 0.263, 0.735)),
 'bloom-desktop': ('capped', (0.139, 0.335, 0.245, 0.795)),
 'aura-mobile': ('capped', (0.355, 0.128, 0.643, 0.639)),
 'bloom-mobile': ('capped', (0.376, 0.195, 0.626, 0.644)),
}
C.EXTRA = {}
C.FORCE_Y1 = {"aura-mobile": 922}
for j in (sys.argv[1:] or C.JOBS):
    im = Image.open(SRC / f'ojn27-showcase-{j}.jpg').convert('RGB').resize(SIZE[j.split('-')[1]], Image.LANCZOS)
    im.save(C.GEN / f'{j}.png')
    print(C.comp(j), flush=True)
