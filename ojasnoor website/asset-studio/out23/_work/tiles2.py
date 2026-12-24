"""Creative benefit/ingredient tiles: exact bottle placed -> Codex builds the scene around it (with a clean text zone)
-> harm2 reinserts the exact bottle -> brand type on top."""
import sys, os
from kit import *
from vivid import VW, world
from cre import TEX, COL, lie, G
from tiles import COPY, INK, SUB, page, T, esc, bold, render_all
HERE = os.path.dirname(os.path.abspath(__file__))
ZONE = {'top': 'the top 30% of the frame', 'left': 'the left 45% of the frame', 'topleft': 'the top-left area (left 55%, top 32% of the frame)'}
def spec(p):
    a = p == 'aura'; w = VW[p]; cap, opn = w['cap'], w['opn']; other = 'bloom_cap' if a else 'aura_cap'
    t, col = TEX[p], COL[p]; C = COPY[p]
    F = lambda b, x, y, h, an=0: ('float', b, x, y, h, an)
    S = {}
    # ---------------- benefits
    S['tb1'] = ([F(cap, 1090, 1300, 1000)], 'left', f"The bottle stands with its lower third sunk into a giant glossy soft-serve-like swirl mound of {t}. Seamless {col} set.",
                [T(110, 150, 900, 'k', esc(C['kind'])), T(104, 210, 820, 'h', esc(C['hero']), 'font-size:150px'), T(110, 600, 560, '', '<ul class=b>' + ''.join(f'<li>{bold(x)}</li>' for x in C['ben']) + '</ul>')])
    S['tb2'] = ([('td', cap, 800, 1360, 900, -28)], 'top', f"Top-down: the bottle lies in a wide glossy smooth pool of {t} spreading around it on a flat {col} surface, a few small beads nearby.",
                [T(110, 150, 1380, 'h', esc(C['ben_plain'][0]), 'font-size:124px;text-align:center')])
    S['tb3'] = ([F(opn, 1080, 1010, 900, 28)], 'topleft', f"The open pump bottle hangs tilted; a single glossy drop of {t} falls from the nozzle toward a big thick glossy swatch of the same serum on the flat {col} floor at the lower left, frozen mid-air.",
                [T(110, 150, 760, 'h', esc(C['ben_plain'][1]), 'font-size:112px')])
    S['tb4'] = ([F(cap, 800, 1320, 1000, -14)], 'top', ("The bottle floats against a real bright morning sky with a warm golden-peach sunrise glow and soft sunlit clouds near the bottom." if a else
                "The bottle floats against a real dreamy dusk sky in powder blue, soft pale clouds near the bottom, a thin crescent moon glowing at the upper right."),
                [T(110, 150, 1380, 'h', esc(C['ben_plain'][2]), 'font-size:124px;text-align:center' + (';color:#5E3219' if a else ';color:#1B4757'))])
    S['tb5'] = ([('lie', cap, 800, 1580, 800), ('lie', cap, 790, 1150, 800)], 'top', f"Eye level: the two bottles lie horizontally stacked; between them a thick swirled glossy layer of {t} is squeezed out like a macaron filling, one slow drip. Seamless {col} set, soft shadow.",
                [T(110, 150, 1380, 'h', esc(C['ben_plain'][3]), 'font-size:124px;text-align:center')])
    S['tb6'] = ([F(cap, 600, 1330, 950, -5), F(other, 1030, 1340, 950, 5)], 'top', f"The two bottles stand side by side leaning slightly toward each other, each with a small glossy puddle of its own serum at its base. Half of the set warm butter-cream, half powder blue, meeting softly behind them.",
                [T(110, 150, 1380, 'h', esc(C['pair']), 'font-size:124px;text-align:center')])
    S['tb7'] = ([F(opn, 1120, 1250, 1150, -10)], 'left', f"Close crop: a glossy bead of {t} sits on the pump nozzle, a few drops on the floor. Seamless {col} set.",
                [T(110, 170, 600, 'h', esc(C['how_h']), 'font-size:118px')] + [T(110, 560 + i * 330, 560, '', f'<div class=h style="font-size:60px;margin-bottom:12px">0{i + 1}</div><div class=p>{esc(s)}</div>') for i, s in enumerate(C['how'])])
    S['tb8'] = ([F(cap, 800, 1350, 1000)], 'top', (f"The bottle is half-submerged upright in a smooth bath of {t}, a crisp surface line across the bottle, gentle concentric ripples, glossy reflection." if a else
                "The bottle is half-submerged upright in crystal-clear water with a crisp waterline across it, the underwater half slightly refracted, light caustics on the bottle and the pale blue floor, a few bubbles."),
                [T(110, 150, 1380, '', f'<div class=h style="font-size:108px;text-align:center">{esc(C["tag2"])}</div>')])
    S['tb9'] = (([F(cap, 800, 1230, 950, -10)], 'top', f"The bottle balances on one giant glossy pearl-like dome of {t} on a seamless {col} floor, the dome slightly dented under it.") if a else
                ([('lie', cap, 800, 1400, 950)], 'top', "The bottle lies resting on a plump powder-blue silk satin pillow with soft folds, cool moonlit bedtime light.")) + ([T(110, 150, 1380, '', f'<div class=h style="font-size:124px;text-align:center">{esc(C["tag"])}</div><div class=p style="margin-top:30px;text-align:center">{esc(C["short"])}</div>')],)
    # ---------------- ingredients
    nm = lambda i: C['tiles'][i]
    def ing(i, size=118): n, d, _ = nm(i); return [T(110, 150, 900, '', f'<div class=h style="font-size:{size}px">{esc(n)}</div><div class=p style="margin-top:26px;max-width:860px">{esc(d)}</div>')]
    S['ti1'] = ([F(cap, 520, 1330, 950)], 'topleft', ("A giant cluster of fresh turmeric roots (true colour, earthy skin, one cut open showing vivid orange flesh) arches up behind the bottle from the right, one root curling in front of the bottle's base. Seamless butter-cream set." if a else
                "A giant, botanically accurate woolly white edelweiss flower with silver-green leaves rises behind the bottle on the right, one leaf curling in front of the bottle's base. Seamless powder-blue set."), ing(0, 104 if a else 130))
    S['ti2'] = ([F(cap, 720, 1330, 950)], 'topleft', f"A fresh aloe vera leaf split open lengthwise reaches in from the upper right and clear aloe gel drips from it onto the bottle's cap and down one side. Seamless {col} set.", ing(2 if a else 3))
    S['ti3'] = ([F(cap, 800, 1330, 950)], 'top', f"The bottle stands in a lush bed of fresh round centella asiatica (gotu kola) leaves with dew drops, leaves spilling to both sides{', tiny clear liquid spheres floating around' if not a else ''}. Seamless {col} set.", ing(3 if a else 2))
    S['ti4'] = ([F(cap, 800, 1330, 950)], 'top', ("The bottle stands on a generous pile of dark red-brown khadira heartwood chips and deep red asana heartwood shavings, a few pieces scattered on the floor. Seamless butter-cream set." if a else
                "The bottle is surrounded by floating, perfectly clear glossy gel spheres of many sizes, some touching its edges, refracting the light. Seamless powder-blue set."), ing(1))
    names = [x.strip() for x in C['inci'].split('·')]
    S['ti5'] = ([F(cap, 1060, 1260, 950)], 'left', ("A crescent of real raw ingredients curves along the bottom and right around the bottle's base: fresh turmeric roots and slices, a split aloe leaf, centella leaves, dark heartwood chips, a little pale powder." if a else
                "A crescent of real raw ingredients curves along the bottom and right around the bottle's base: white edelweiss flowers, centella leaves, a split aloe leaf, a fresh turmeric root, a few clear gel spheres.") + f" Seamless {col} set.",
                [T(110, 150, 700, 'h', 'Key ingredients', 'font-size:120px'), T(110, 470, 600, '', '<ul class=b style="font-size:0">' + ''.join(f'<li style="font-size:{38 if a else 44}px;padding-bottom:{18 if a else 26}px"><b>{esc(n)}</b></li>' for n in names) + '</ul>')])
    S['ti6'] = ([F(cap, 800, 1260, 950, -8)], 'top', ("Fresh turmeric slices, aloe pieces and centella leaves fly around the bottle frozen in mid-air, sharp, some slightly motion-blurred." if a else
                "White edelweiss flowers, centella leaves and aloe pieces fly around the bottle frozen in mid-air, sharp, some slightly motion-blurred.") + f" Seamless {col} set.",
                [T(110, 150, 1380, 'h', 'Inside every drop.', 'font-size:132px;text-align:center')])
    S['ti7'] = ([F(cap, 800, 1300, 950, 8)], 'top', f"A glossy ribbon of {t} sweeps in an S-curve around the floating bottle, with a few droplets. Seamless {col} set.",
                [T(160, 150, 1280, 'q', esc(C['quote']), 'font-size:78px;text-align:center')])
    S['ti8'] = ([('td', cap, 800, 1380, 900, -35)], 'top', ("Top-down flat lay: fresh turmeric roots and slices, aloe pieces, centella leaves and dark heartwood chips arranged around the lower edges of a flat butter-cream surface, around the bottle." if a else
                "Top-down flat lay: white edelweiss flowers, centella leaves and aloe pieces arranged around the lower edges of a flat powder-blue surface, around the bottle."),
                [T(110, 150, 1380, '', f'<div class=h style="font-size:120px;text-align:center">{esc(C["story_h"])}</div><div class=p style="margin-top:28px;text-align:center">{esc(C["story"])}</div>')])
    return S
def base(p, items):
    c = world(VW[p])
    for it in items:
        if it[0] == 'float': c = floating(c, it[1], it[2], it[3], it[4], it[5], gain=G)
        elif it[0] == 'td': c = lying_td(c, it[1], it[2], it[3], it[4], it[5], gain=G)
        elif it[0] == 'lie': c = lie(c, it[1], it[2], it[3], it[4])
    return c
def prompt(scene, zone):
    return ("EDIT this image into the scene described. The bottle(s) already in the image are the real product photo: keep each bottle EXACTLY where it is with the same position, size, angle, silhouette, cap/pump and label text; "
            "you may relight it with the scene's light and colour and let scene elements touch, wrap, drip on or overlap its edges where described. SCENE: " + scene +
            f" IMPORTANT: keep {ZONE[zone]} completely clean, plain, uncluttered background (text will be added there later). "
            "STYLE: a d'you skincare campaign photograph: clean saturated colour world, soft premium studio light with crisp contact shadows, real macro photography, rich texture detail. No text, no logos, no extra bottles, no people, no hands.")
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'bases':
        L = []
        for p in ('aura', 'bloom'):
            for k, (items, zone, scene, _) in spec(p).items():
                n = f'{p}-{k}'; save(base(p, items), f'../_base/{n}.jpg'); L.append(f'{n}\t{prompt(scene, zone)}\t../_base/{n}.jpg\n')
        open('jobs6.tsv', 'w', encoding='utf8').writelines(L); print(len(L))
    elif cmd == 'type':  # after harm2: ../final/<p>-<key>.jpg -> benefits2/ingredients2
        pd = os.path.join(HERE, 'plates'); os.makedirs(pd, exist_ok=True); jobs = []
        for p in ('aura', 'bloom'):
            for k, (_, _, _, B) in spec(p).items():
                src = f'../final/{p}-{k}.jpg'
                if not os.path.exists(src): continue
                pl = os.path.join(pd, f'{p}-{k}.jpg'); Image.open(src).save(pl, quality=95)
                hf = os.path.join(pd, f'{p}-{k}.html'); open(hf, 'w', encoding='utf8').write(page(pl, INK[p], SUB[p], ''.join(B)))
                fold = os.path.join(HERE, '..', 'benefits2' if k.startswith('tb') else 'ingredients2'); os.makedirs(fold, exist_ok=True)
                jobs.append((hf, os.path.join(fold, f'{p}-{k}.jpg')))
        render_all(jobs)
