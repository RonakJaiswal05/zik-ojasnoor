import sys
from kit import *
def grade_ab(c, a_t, b_t, amt):
    s = (l2s(c) / 255).astype(np.float32); lab = cv2.cvtColor(s, cv2.COLOR_RGB2Lab)
    lab[..., 1] = lab[..., 1] * (1 - amt) + a_t * amt; lab[..., 2] = lab[..., 2] * (1 - amt * 0.6) + b_t * amt * 0.6
    return s2l(np.clip(cv2.cvtColor(lab, cv2.COLOR_Lab2RGB), 0, 1) * 255)
G = 1.62
S = {
 # name: (kind, params)   kinds: float, stand, lie_top (lying on a platform), td (top-down)
 'v-a-drops':   ('td',    dict(b='aura_open', cx=540, cy=720, h=860, ang=-48)),
 'v-a-flying':  ('float', dict(b='aura_cap', cx=800, cy=1000, h=1120, ang=-12)),
 'v-a-giant':   ('stand', dict(b='aura_cap', cx=600, base=1720, h=1020)),
 'v-a-pedestal':('lie',   dict(b='aura_cap', cx=800, top=1336, h=1000)),
 'v-a-pile':    ('stand', dict(b='aura_open', cx=600, base=1690, h=1080)),
 'v-a-ribbon':  ('float', dict(b='aura_cap', cx=800, cy=1020, h=1080, ang=10)),
 'v-a-silk':    ('stand', dict(b='aura_cap', cx=800, base=1770, h=1120)),
 'v-a-splash':  ('float', dict(b='aura_cap', cx=820, cy=1060, h=1080, ang=-22)),
 'v-a-water':   ('stand', dict(b='aura_cap', cx=800, base=1610, h=1100, refl=0.42)),
 'v-b-drops':   ('td',    dict(b='bloom_open', cx=1130, cy=560, h=820, ang=40)),
 'v-b-flying':  ('float', dict(b='bloom_cap', cx=800, cy=1000, h=1120, ang=12)),
 'v-b-giant':   ('stand', dict(b='bloom_cap', cx=520, base=1760, h=980)),
 'v-b-pedestal':('lie',   dict(b='bloom_cap', cx=800, top=1405, h=1000)),
 'v-b-pile':    ('stand', dict(b='bloom_open', cx=600, base=1720, h=1080)),
 'v-b-ribbon':  ('float', dict(b='bloom_cap', cx=800, cy=1020, h=1080, ang=-10)),
 'v-b-silk':    ('stand', dict(b='bloom_cap', cx=800, base=1720, h=1100)),
 'v-b-splash':  ('float', dict(b='bloom_cap', cx=780, cy=1080, h=1080, ang=20)),
 'v-b-water':   ('stand', dict(b='bloom_cap', cx=800, base=1640, h=1100, refl=0.42)),
 'v-a-sun':     ('stand', dict(b='aura_cap', cx=800, base=1700, h=1120)),
 'v-a-balance': ('stand', dict(b='aura_open', cx=560, base=1700, h=1080)),
 'v-a-slices':  ('td',    dict(b='aura_cap', cx=800, cy=1000, h=1050, ang=-40)),
 'v-a-drip':    ('float', dict(b='aura_cap', cx=800, cy=1060, h=1100, ang=-8)),
 'v-a-steps':   ('stand', dict(b='aura_cap', cx=800, base=1300, h=900)),
 'v-b-moon':    ('float', dict(b='bloom_cap', cx=760, cy=1060, h=1100, ang=-12)),
 'v-b-edelflat':('td',    dict(b='bloom_open', cx=800, cy=1000, h=1050, ang=-40)),
 'v-b-pillow':  ('lie',   dict(b='bloom_cap', cx=800, top=1440, h=980)),
 'v-b-glass':   ('td',    dict(b='bloom_cap', cx=800, cy=1000, h=1050, ang=-40)),
 'v-b-stones':  ('stand', dict(b='bloom_open', cx=560, base=1700, h=1080, refl=0.38)),
}
def run(name, ov=None):
    kind, q = S[name]; q = dict(q, **(ov or {}))
    c = load_bg(f'../_sets/{name}.png')
    if name.startswith('v-b'): c = grade_ab(c, -8.0, -14.0, 0.30)
    b = q['b']
    if kind == 'float':
        c = floating(c, b, q['cx'], q['cy'], q['h'], q['ang'], gain=G)
    elif kind == 'stand':
        c = stand_gloss(c, b, q['cx'], q['base'], q['h'], gain=G, refl=q.get('refl', 0.26))
    elif kind == 'lie':
        R, A = layer(b, q['cx'], q['top'] - 205 * q['h'] / 1000, q['h'], 90, G)
        c = ellipse_shadow(c, q['cx'], q['top'] + 2, q['h'] * 0.46, 12, 7, 0.55)
        c = ellipse_shadow(c, q['cx'] - 20, q['top'] + 8, q['h'] * 0.52, 30, 24, 0.25)
        c = integrate(c, R, A, wrap=0.08, amb=0.07)
    elif kind == 'td':
        c = lying_td(c, b, q['cx'], q['cy'], q['h'], q['ang'], gain=G)
    tag = name.replace('v-a-', 'aura-s-').replace('v-b-', 'bloom-s-')
    save(c, f'../scenes/{tag}.jpg'); print('ok', tag)
if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
