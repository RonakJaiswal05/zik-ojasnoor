"""benefit + ingredient tiles on the vivid Codex scenes (real bottle composited)."""
import sys, os
import scenes
from kit import *
from tiles import COPY, INK, SUB, page, T, esc, bold, render_all
HERE = os.path.dirname(os.path.abspath(__file__))
def plate(name, ov, path):
    S0 = dict(scenes.S); kind, q = S0[name]; scenes.S[name] = (kind, dict(q, **ov))
    tag = name.replace('v-a-', 'aura-s-').replace('v-b-', 'bloom-s-')
    scenes.run(name); os.replace(f'../scenes/{tag}.jpg', path); scenes.S[name] = (kind, q)
    # restore the gallery version
    scenes.run(name)
def ul(items, size=44): return f'<ul class=b style="font-size:0">' + ''.join(f'<li style="font-size:{size}px">{bold(x)}</li>' for x in items) + '</ul>'
def jobs(p):
    C = COPY[p]; a = p == 'aura'; s = 'v-a-' if a else 'v-b-'
    J = []
    # ---- benefits on scenes
    J.append(('sb01', (s + 'sun') if a else (s + 'giant'), dict(cx=1150, base=1760, h=880) if a else dict(cx=1220, base=1800, h=800),
              [T(110, 120, 1380, 'k', esc(C['kind'])), T(104, 180, 1100, 'h', esc(C['hero']), 'font-size:150px;color:#fff;text-shadow:0 2px 30px rgba(0,0,0,.12)' if False else 'font-size:150px'),
               T(110 if a else 110, 560, 640, '', ul(C['ben']))] if a else
              [T(110, 120, 1380, 'k', esc(C['kind'])), T(104, 180, 1100, 'h', esc(C['hero']), 'font-size:150px'), T(110, 1180, 560, '', ul(C['ben'], 40))]))
    J.append(('sb02', s + 'water', dict(h=860, base=1700), [T(110, 140, 1380, '', f'<div class=h style="font-size:128px;text-align:center">{esc(C["ben_plain"][0])}</div><div class=p style="margin-top:30px;text-align:center">{esc(C["tag2"])}</div>')]))
    J.append(('sb03', s + 'pedestal', dict(h=900), [T(110, 140, 1380, '', f'<div class=h style="font-size:128px">{esc(C["ben_plain"][1])}</div><div class=p style="margin-top:30px">{esc(C["name"])}</div>')]))
    J.append(('sb04', s + 'splash', dict(h=860, cy=1180), [T(110, 140, 1380, '', f'<div class=h style="font-size:128px;text-align:center">{esc(C["ben_plain"][2])}</div>')]))
    J.append(('sb05', s + 'silk', dict(h=900, base=1800), [T(110, 140, 1380, '', f'<div class=h style="font-size:128px;text-align:center">{esc(C["ben_plain"][3])}</div><div class=p style="margin-top:30px;text-align:center">{esc(C["tag"])}</div>')]))
    # ---- ingredients on scenes
    hero_nm, hero_tx, _ = C['tiles'][0]
    J.append(('si01', (s + 'balance') if a else (s + 'giant'), dict(cx=470, base=1780, h=800) if a else dict(cx=1230, base=1820, h=760), [T(110, 120, 1380, '', f'<div class=h style="font-size:{112 if len(hero_nm) > 20 else 150}px">{esc(hero_nm)}</div><div class=p style="margin-top:26px;max-width:900px">{bold("**" + hero_tx.split(". ")[0] + ".** " + ". ".join(hero_tx.split(". ")[1:])) if a else esc(hero_tx)}</div>')]))
    names = [x.strip() for x in C['inci'].split('·')]
    J.append(('si02', s + 'pile', dict(cx=520, base=1760, h=820), [T(110, 120, 1380, 'h', 'Key ingredients', 'font-size:140px'), T(110, 360, 700, '', ul(['**' + n + '**' for n in names], 36))]))
    J.append(('si03', s + 'flying', dict(h=860, cy=1220, ang=0 if a else 8), [T(110, 140, 1380, 'h', 'Inside every drop.', 'font-size:132px;text-align:center')]))
    J.append(('si04', s + 'drops', dict(), [T(110, 1560 if a else 1500, 1380, '', f'<div class=h style="font-size:104px">{esc(C["tag"] if a else C["tag"])}</div><div class=p style="margin-top:24px;max-width:1100px">{esc(C["short"])}</div>')]))
    J.append(('si05', s + 'ribbon', dict(h=820, cy=1180), [T(160, 150, 1280, 'q', esc(C['quote']), 'font-size:72px;text-align:center')]))
    return J
if __name__ == '__main__':
    p = sys.argv[1]; only = sys.argv[2:]
    pd = os.path.join(HERE, 'plates'); os.makedirs(pd, exist_ok=True)
    out = []
    for key, sc, ov, B in jobs(p):
        if only and key not in only: continue
        name = f'{p}-{key}'; pl = os.path.join(pd, name + '.jpg'); plate(sc, ov, pl)
        hf = os.path.join(pd, name + '.html'); open(hf, 'w', encoding='utf8').write(page(pl, INK[p], SUB[p], ''.join(B)))
        fold = os.path.join(HERE, '..', 'benefits' if key.startswith('sb') else 'ingredients')
        out.append((hf, os.path.join(fold, name + '.jpg')))
    render_all(out)
