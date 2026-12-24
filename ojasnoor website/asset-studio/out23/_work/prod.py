import sys
from kit import *
WORLD = {
 'aura': dict(wall='#F4EDDE', floor='#E2DAC4', deep='#CFC6AD', paper='#E9E2CF', cap='aura_cap', opn='aura_open', face='aura_capface',
              plinth=('#F1E9D8', '#CFC6AD', '#EDE5D2'), cream='#F8F3EA', gain=1.62),
 'bloom': dict(wall='#E0EDF0', floor='#C6DADF', deep='#AFC7CD', paper='#D3E4E8', cap='bloom_cap', opn='bloom_open', face='bloom_capface',
              plinth=('#DCEAEE', '#AFC7CD', '#D8E7EA'), cream='#F3E7BE', gain=1.62),
}
def bg(w, horizon=0.74):
    c = seamless(w['wall'], w['floor'], horizon=horizon, soft=0.12); c = pool(c, 0.62, 0.40, 0.55, 1.10); c = paper(c, 0.008); return vignette(c, 0.10)
def flat(w, col=None):
    c = canvas(col or w['paper']); c = pool(c, 0.70, 0.25, 0.75, 1.12); c = paper(c, 0.020, seed=11); return vignette(c, 0.14)

def P(p, k):
    w = WORLD[p]; G = w['gain']; cap, opn, face = w['cap'], w['opn'], w['face']
    if k == 1:   # hero float
        c = bg(w); c = floating(c, cap, 800, 930, 1180, -16, floor_y=1740, shadow=0.30, gain=G)
    elif k == 2: # open bottle floating, cap drifting off
        c = bg(w); c = floating(c, opn, 900, 1060, 1120, 11, floor_y=1780, shadow=0.26, gain=G)
        c = floating(c, face, 420, 560, 300, -20, floor_y=None, gain=G)
        c = ellipse_shadow(c, 380, 1790, 150, 14, 30, 0.12)
    elif k == 3: # fallen: lying on its side, cap rolled away
        c = bg(w, 0.70)
        R, A = layer(cap, 700, 1500, 1100, 90, G)
        c = cast(c, A, 1500 + 255, kx=0.4, ky=0.06, opacity=0.35); c = ellipse_shadow(c, 700, 1750, 560, 14, 8, 0.55); c = ellipse_shadow(c, 700, 1752, 620, 30, 26, 0.25)
        c = integrate(c, R, A)
        c = standing(c, face, 1390, 1752, 250, 0, shadow=0.3, contact=0.5, gain=G)
    elif k == 4: # trio in depth (d'you)
        c = bg(w, 0.78)
        c = standing(c, cap, 1240, 1430, 720, 0, shadow=0.35, blur=9, gain=G)
        c = standing(c, cap, 960, 1560, 960, 0, shadow=0.38, blur=3.5, gain=G)
        c = standing(c, cap, 560, 1780, 1250, 0, shadow=0.42, gain=G)
    elif k == 5: # tumble
        c = bg(w, 0.86)
        c = floating(c, opn, 520, 760, 820, 28, gain=G)
        c = floating(c, cap, 1110, 1000, 900, -24, gain=G)
        c = floating(c, face, 640, 1420, 280, 0, gain=G)
        c = ellipse_shadow(c, 860, 1850, 520, 26, 60, 0.18)
    elif k == 6: # lean: open bottle resting against the capped one
        c = bg(w, 0.76)
        c = standing(c, cap, 980, 1720, 1200, 0, shadow=0.42, gain=G)
        c = standing(c, opn, 560, 1720, 1060, 13, shadow=0.38, gain=G, kx=0.5)
    elif k == 7: # top-down flat lay, cap off, beads
        c = flat(w)
        c = lying_td(c, opn, 760, 1020, 1150, 38, gain=G)
        c = lying_td(c, face, 1210, 1580, 330, 0, gain=G, shadow=(20, -20, 16, 0.4))
        for (x, y, r) in [(1180, 520, 34), (1270, 610, 18), (1110, 640, 12), (420, 1640, 26)]: c = drop_bead(c, x, y, r, w['cream'])
    elif k == 8: # balancing: open bottle balanced across the capped one
        c = bg(w, 0.80)
        c = standing(c, cap, 800, 1820, 1000, 0, shadow=0.4, gain=G)
        top = 1820 - 1000
        R, A = layer(opn, 800, top - 205, 940, 92, G)
        c = ellipse_shadow(c, 800, top + 6, 210, 12, 8, 0.45)
        c = integrate(c, R, A)
    elif k == 9: # plinth sculpture
        c = bg(w, 0.82); pl = w['plinth']
        c = cylinder(c, 800, 1380, 420, 80, 560, *pl)
        c = standing(c, cap, 800, 1392, 980, 0, shadow=0.35, contact=0.6, gain=G, kx=0.3, ky=0.05)
    elif k == 10: # two in one frame, crossed (old/new style)
        c = bg(w, 0.86)
        c = floating(c, opn, 560, 980, 1050, 20, gain=G)
        c = floating(c, cap, 1060, 1060, 1050, -18, gain=G)
        c = ellipse_shadow(c, 800, 1840, 600, 28, 60, 0.18)
    elif k == 11: # big crop, bottle bleeding off frame
        c = bg(w, 0.95); c = floating(c, cap, 820, 1240, 1560, -9, gain=G)
    elif k == 12: # light play: hard morning sun (aura) / moon disc (bloom)
        if p == 'aura':
            c = bg(w, 0.72)
            c = standing(c, cap, 1040, 1700, 1100, 0, shadow=0.0, gain=G)
            R, A = layer(cap, 1040, 1700 - 550, 1100, 0, G)
            M = np.float32([[1, 1.25, -1.25 * 1700], [0, 0.42, 1700 * 0.58]]); s = cv2.GaussianBlur(cv2.warpAffine(A, M, (W, H)), (0, 0), 7)
            s[A > 0.02] = 0; c = c * (1 - np.clip(s * 0.55, 0, .9))[..., None]
        else:
            c = seamless('#A9C2CF', '#8EAAB9', 0.76, 0.12); c = vignette(paper(c, 0.008), 0.22)
            c = disc(c, 820, 760, 430, '#E9F0F2', soft=60, alpha=0.85)
            c = standing(c, cap, 800, 1760, 1150, 0, shadow=0.35, gain=1.45)
    return c

if __name__ == '__main__':
    p = sys.argv[1]
    for k in map(int, sys.argv[2:]):
        save(P(p, k), f'../product/{p}-p{k:02d}.jpg'); print('ok', p, k)
