import sys
from kit import *
VW = {
 'aura':  dict(top='#FBF2E0', bottom='#F3DDB4', floor='#EFD3A2', cap='aura_cap', opn='aura_open', face='aura_capface', gain=1.62, ink='#6B3A1E'),
 'bloom': dict(top='#DFF0F5', bottom='#A9D1DF', floor='#9CC8D8', cap='bloom_cap', opn='bloom_open', face='bloom_capface', gain=1.62, ink='#1F4E7A'),
}
def world(w, horizon=0.66): return paper(studio(w['top'], w['bottom'], w['floor'], horizon), 0.006)
def V(p, k):
    w = VW[p]; G = w['gain']; cap, opn, face = w['cap'], w['opn'], w['face']
    o = VW['bloom' if p == 'aura' else 'aura']
    if k == 1:   # hero on glossy floor
        c = world(w, 0.70); c = stand_gloss(c, cap, 800, 1460, 1180, gain=G)
    elif k == 2: # stacked: open bottle balanced across the capped one
        c = world(w, 0.74); base = 1560
        c = stand_gloss(c, cap, 820, base, 980, gain=G)
        top = base - 980
        R, A = layer(opn, 800, top - 203, 930, 96, G)
        c = ellipse_shadow(c, 820, top + 8, 200, 10, 8, 0.5); c = integrate(c, R, A)
    elif k == 3: # lean pair
        c = world(w, 0.72); c = stand_gloss(c, cap, 960, 1520, 1150, gain=G)
        c = stand_gloss(c, opn, 560, 1520, 1020, 14, gain=G)
    elif k == 4: # tumbling trio
        c = world(w, 0.92)
        c = floating(c, cap, 470, 640, 760, 34, gain=G, blur=4)
        c = floating(c, opn, 1150, 900, 900, -28, gain=G)
        c = floating(c, cap, 700, 1420, 980, 12, gain=G)
    elif k == 5: # trio in depth, glossy
        c = world(w, 0.70)
        c = stand_gloss(c, cap, 1250, 1330, 700, gain=G, blur=8)
        c = stand_gloss(c, cap, 960, 1420, 900, gain=G, blur=3)
        c = stand_gloss(c, cap, 590, 1560, 1150, gain=G)
    elif k == 6: # AM/PM duo crossing, split gradient
        a = world(VW['aura'], 0.95); b = world(VW['bloom'], 0.95)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip((xx + 0.35 * (yy - H / 2) - W / 2) / 260 + 0.5, 0, 1)[..., None]
        c = a * (1 - t) + b * t
        first, second = (('aura_cap', 'bloom_cap') if p == 'aura' else ('bloom_cap', 'aura_cap'))
        c = floating(c, second, 1020, 1060, 1050, -16, gain=1.62)
        c = floating(c, first, 600, 980, 1100, 16, gain=1.62)
    elif k == 7: # duo stack: other product lying on top of this one
        c = world(w, 0.74); base = 1580
        c = stand_gloss(c, cap, 800, base, 1000, gain=G)
        R, A = layer(o['cap'], 760, base - 1000 - 207, 960, 84, 1.62)
        c = ellipse_shadow(c, 800, base - 1000 + 8, 200, 10, 8, 0.5); c = integrate(c, R, A)
    elif k == 8: # cap popped off mid-air, pump bead
        c = world(w, 0.80); c = floating(c, opn, 820, 1180, 1150, -10, gain=G)
        c = floating(c, face, 420, 420, 330, 18, gain=G)
        c = ellipse_shadow(c, 820, 1830, 380, 20, 40, 0.20)
    elif k == 9:  # dropped on the table: overhead, hard sun, parallel shadows (Sunday Riley recipe)
        c = canvas(w['floor']); c = pool(c, 0.3, 0.2, 0.9, 1.10); c = paper(c, 0.012, 5); c = vignette(c, 0.10)
        items = [(cap, 560, 760, 860, 28), (opn, 1130, 980, 820, -38), (cap, 760, 1500, 860, 96), (face, 1390, 1740, 250, 0), (opn, 380, 1320, 760, -8)]
        for b, x, y, h, a in items:
            R, A = layer(b, x, y, h, a, G); c = drop(c, A, -70, 70, 6, 0.42, tight=(3, 0.35)); c = integrate(c, R, A, wrap=0.05, amb=0.05)
        c = drop_bead(c, 1000, 1240, 30, '#F8F3EA' if p == 'aura' else '#F3E7BE')
    elif k == 10:  # hard-sun float with crisp shadow on a near wall
        c = canvas(w['bottom']); c = pool(c, 0.35, 0.3, 0.8, 1.12); c = paper(c, 0.010, 9); c = vignette(c, 0.10)
        R, A = layer(cap, 840, 980, 1180, -28, G)
        c = drop(c, A, -120, 110, 9, 0.38); c = integrate(c, R, A, wrap=0.05, amb=0.05)
    return c
if __name__ == '__main__':
    p = sys.argv[1]
    for k in map(int, sys.argv[2:]): save(V(p, k), f'../vivid/{p}-v{k:02d}.jpg'); print('ok', p, k)
