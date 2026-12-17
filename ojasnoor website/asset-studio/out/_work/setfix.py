# Label-repair set-concept variants and save to out/sets/<set>-vN.jpg; logs locate stats per bottle.
import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labelfix as L
from comp import *
from PIL import Image
PROD = {'rajasthan-palace': ['aura'], 'riad-merrakesh': ['aura'], 'village-kitchen': ['aura'], 'casa-di-amore': ['aura', 'bloom'],
        'boho-pergola': ['aura', 'bloom'], 'bricks-wall': ['aura'], 'flames': ['aura'], 'santorini': ['bloom'], 'crater-lake': ['bloom'],
        'shiv-temple': ['bloom'], 'roman-palace': ['bloom'], 'turkish-carpet': ['aura', 'bloom']}
os.makedirs('lf/sets', exist_ok=True)
ROI = {('boho-pergola', '2', 'aura'): (700, 300, 940, 680)}   # hand-set search boxes for the template fallback
for arg in sys.argv[1:]:
    s, v = arg.rsplit('-v', 1); tag = ''
    if s.startswith('t-'): s = s[2:]; tag = 't-'
    src = 'gen/%s%s-v%s.png' % (tag, s, v); cur = src; ok = True
    for k, p in enumerate(PROD[s]):
        dst = 'lf/sets/%s-v%s-%d.png' % (s, v, k)
        cut = load_cutout(p).astype(np.float32); gen = np.asarray(Image.open(cur).convert('RGB')).astype(np.float32) / 255
        M, ng, ni = L.locate(cut, gen)
        sc = np.hypot(M[0, 0], M[0, 1]) if M is not None else 0
        print('%s v%s %-5s matches %4d inliers %3d scale %.3f' % (s, v, p, ng, ni, sc), end='')
        if M is None or ni < 15:
            L._CUR[0] = p; M, sc_ = L.locate_tm(cut, gen, roi=ROI.get((s, v, p)))
            print('  -> SIFT weak; template fallback NCC %.3f scale %.3f' % (sc_, np.hypot(M[0, 0], M[0, 1])), end='')
            if sc_ < 0.70: print('  -> NOT LOCATED'); ok = False; continue
        try:
            L.fix(p, cur, dst, 'lf/sets/dbg-%s-v%s-%s.png' % (s, v, p), M=M, max_dab=30.0 if ni >= 40 else 14.0); cur = dst; print('  -> repaired')
        except ValueError as e: print('  -> SKIPPED:', e); ok = False
    if not ok:
        print('   WITHHELD (a label could not be repaired safely)'); continue
    im = np.asarray(Image.open(cur).convert('RGB')).astype(np.float32) / 255
    print('   saved', save_jpg(im, ROOT + 'out/sets/%s-v%s.jpg' % (s, v)), im.shape[1], 'x', im.shape[0])
