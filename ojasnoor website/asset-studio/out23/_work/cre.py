"""layout bases (exact bottles placed) + Codex scene-edit prompts for d'you-level concepts."""
import sys, os
from kit import *
from vivid import VW, world
G = 1.62
TEX = {'aura': 'a light, milky ivory-white lotion-serum (soft sheen, slightly translucent at the edges)',
       'bloom': 'a pale buttery-yellow, slightly runny, glossy translucent serum'}
COL = {'aura': 'butter-cream and soft apricot, one clean warm colour world (like #F6E3BE to #EFC98E)',
       'bloom': 'powder blue to clear sky blue, one clean cool colour world (like #CFE6F0 to #8DC0D8)'}
def lie(c, b, cx, cy, h, ang=90):
    R, A = layer(b, cx, cy, h, ang, G); return integrate(c, R, A, wrap=0.05, amb=0.05)
def base(p, k):
    w = VW[p]; cap, opn = w['cap'], w['opn']; other = 'bloom_cap' if p == 'aura' else 'aura_cap'
    c = world(w)
    if k == 1:  c = floating(c, opn, 820, 1180, 1750, -12, gain=G)
    elif k == 2: c = canvas(w['floor']); c = lying_td(c, cap, 800, 980, 1150, -32, gain=G)
    elif k == 3: c = lie(c, cap, 800, 1420, 900); c = lie(c, cap, 790, 940, 900)
    elif k == 4: c = floating(c, cap, 800, 1050, 1150, 0, gain=G)
    elif k == 5: c = vgrad(w['top'], w['bottom']); c = floating(c, cap, 820, 1060, 1250, -18, gain=G)
    elif k == 6: c = floating(c, cap, 640, 1150, 1100, 0, gain=G)
    elif k == 7: c = floating(c, opn, 620, 760, 1050, 32, gain=G)
    elif k == 8: c = floating(c, cap, 800, 880, 1000, -14, gain=G)
    elif k == 9: c = floating(c, cap, 800, 1250, 1050, 0, gain=G)
    elif k == 10: c = floating(c, cap, 560, 1150, 1050, -6, gain=G); c = floating(c, other, 1040, 1160, 1050, 6, gain=G)
    elif k == 11: c = floating(c, cap, 800, 1000, 1150, -8, gain=G)
    elif k == 12: c = canvas(w['floor']); c = lying_td(c, cap, 1060, 1280, 950, 38, gain=G)
    return c
def prompt(p, k):
    t, col = TEX[p], COL[p]
    a = p == 'aura'
    S = {
    1: f"Extreme close-up crop: the huge open pump bottle fills the frame. A thick glossy drop of {t} oozes out of the pump nozzle and slides down over the bottle's shoulder, catching the light. Background: a seamless {col} colour sweep.",
    2: f"Top-down: the bottle lies in a wide, glossy, perfectly smooth pool of {t} that spreads around it on a flat {col} surface; the serum gently wets the bottle's lower edge, with soft reflections and a few small beads around the pool.",
    3: f"Eye level: the two bottles lie horizontally, one stacked on top of the other. Between them a thick, swirled, glossy layer of {t} is squeezed out like a macaron filling, bulging softly at the sides and one slow drip running down. Seamless {col} background and floor, soft shadow under the stack.",
    4: f"The bottle stands with its lower third sunk into a giant, glossy, soft-serve-like swirl mound of {t} that rises around it; ripples and folds in the texture, a seamless {col} set.",
    5: ("The bottle floats against a real bright morning sky: warm golden-peach sunrise glow, soft sunlit clouds near the bottom, a gentle lens flare from the upper right." if a else
        "The bottle floats against a real dreamy dusk sky in powder blue, soft pale clouds near the bottom, a thin crescent moon glowing at the upper right."),
    6: ("A giant cluster of fresh turmeric roots (true colour, earthy skin, one cut open showing vivid orange flesh) arches behind the bottle from the right, one root curling in front of the bottle's base. Seamless butter-cream set." if a else
        "A giant, botanically accurate woolly white edelweiss flower with silver-green leaves rises behind the bottle on the right, one leaf curling in front of the bottle's base. Seamless powder-blue set."),
    7: f"The open pump bottle hangs tilted at the upper left; a single perfect glossy drop of {t} falls from the nozzle toward a big, thick, glossy swatch of the same serum on the flat {col} floor at the lower right, frozen mid-air.",
    8: (f"The bottle balances on top of one giant, perfect, glossy pearl-like dome of {t} sitting on a seamless {col} floor, the dome slightly dented under the bottle, soft reflection." if a else
        f"The bottle balances on top of one giant, perfectly clear water droplet sitting on a seamless {col} floor, the droplet refracting the light, slightly flattened under the bottle."),
    9: ("A fresh aloe vera leaf, split open lengthwise, reaches in from the top of the frame and clear aloe gel drips from it onto the bottle's cap and down one side. Seamless butter-cream set and floor." if a else
        "The bottle stands in a bed of crushed clear ice with a light frosty cold mist around its base, tiny ice crystals, cool rim light. Seamless powder-blue set."),
    10: f"The two bottles stand leaning toward each other so their caps just touch, forming an A shape; at each base a small glossy puddle of its own serum. Seamless {col} set, soft long shadows. The left bottle's world is this page's colour.",
    11: (f"The bottle is half-submerged upright in a smooth bath of {t} with a crisp surface line across the bottle and gentle concentric ripples, glossy reflection." if a else
         "The bottle is half-submerged upright in crystal-clear water with a crisp waterline across the bottle, the underwater half slightly refracted, light caustics dancing on the bottle and the pale blue floor, a few bubbles."),
    12: f"Top-down: one big, confident, glossy brush-stroke swatch of {t} sweeps diagonally across a flat {col} surface from the upper left, and the bottle lies at its lower-right end; a few small beads of serum around it.",
    }
    return ("EDIT this image into the scene described. The bottle(s) already in the image are the real product photo: keep each bottle EXACTLY where it is with the same position, size, angle, silhouette, cap/pump and label text; "
            "you may relight it with the scene's light and colour and let scene elements touch, wrap, drip on or overlap its edges where described. "
            "SCENE: " + S[k] + " STYLE: a d'you skincare campaign photograph: clean saturated colour world, soft premium studio light with crisp contact shadows, real macro photography, rich texture detail. "
            "No text, no logos, no extra bottles, no people, no hands.")
if __name__ == '__main__':
    os.makedirs('../_base', exist_ok=True)
    with open('jobs4.tsv', 'w', encoding='utf8') as f:
        for p in ('aura', 'bloom'):
            for k in range(1, 13):
                n = f'{p}-c{k:02d}'; save(base(p, k), f'../_base/{n}.jpg')
                f.write(n + '\t' + prompt(p, k) + '\n')
    print('bases done')
