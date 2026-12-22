"""Round-2 finals -> final2/
 - 11 options per product at 4:5 (1600x2000): 7 photos + 4 with type (p05, p09, p10, p11)
 - home showcase: desktop 16:9 (1920x1080) and mobile 3:4 (1086x1448)
Copy comes from the live product pages only. Fonts: Instrument Sans + Nunito.
python build2.py   (needs Python Playwright; run without -I)
"""
import pathlib, json
from PIL import Image
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'out17'))
from build17 import pad_to, crop_to, finish, page, render, ICON

H = pathlib.Path(__file__).resolve().parent
GEN, FIN, TMP = H / 'gen3', H / 'final3', H / '_tmp3'
FIN.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)

def load(n): return Image.open(GEN / f'{n}.png').convert('RGB')
def uri(im, name):
    p = TMP / f'{name}.png'; im.save(p); return p.as_uri()

C = {
 'aura': dict(ink='#57311F', soft='#8A5B45', bg='#F3EAE2',
   g5h='What goes inside.', g5b=['Saffron · Prabha-Vardhaka', 'Turmeric · Varnya', 'Centella · Vayahsthapana'],
   ebc='Botanicals + clinical actives', hc='Heritage, measured.',
   call=[('Saffron (Kumkuma)', 'Prabha-Vardhaka · radiance-enhancing'), ('Turmeric, as tetrahydrocurcumin', 'Varnya · complexion-promoting'),
         ('Centella (Mandukaparni)', 'Vayahsthapana'), ('Aloesin', 'Rakta-Prasadana, Vyanga-Hara')],
   ebh='The ritual · Morning', hh='How &amp; when to use me.',
   steps=['Press 2–3 pumps into clean, slightly damp skin.', 'Gently sweep outward from the centre of the face.', 'Always follow with sunscreen.'],
   ebf='Ten complexion herbs', hf='Ayurveda, without the oiliness.',
   fl=['Saffron', 'Turmeric', 'Centella', 'Aloe', 'Shatavari']),
 'bloom': dict(ink='#22304E', soft='#4E5E7E', bg='#E3ECF3',
   g5h='Built on the<br>four pillars.', g5b=['Edelweiss · Raksana', 'Shatavari · Rasayana', 'Centella · Vrana-Ropana'],
   ebc='Four classical pillars of skin', hc='Built on the four pillars.',
   call=[('Edelweiss', 'Raksana · protective'), ('Shatavari', 'Rasayana · rejuvenating'),
         ('Liposomal centella', 'Vrana-Ropana · restorative'), ('Tulasi', 'Raktashodhana · purifying')],
   ebh='The Lunar Ritual · Night', hh='How &amp; when to use me.',
   steps=['As the last step at night, warm 3–4 drops between your palms.', 'Press them onto the face, then massage in slow upward strokes for a minute.', 'Leave it on overnight.'],
   ebf='Rātri Caryā', hf='What the day defends,<br>the night restores.',
   fl=['Edelweiss', 'Shatavari', 'Centella', 'Tulasi', 'Aloe']),
}
# callout label anchors (fraction of the 4:5 frame): x, y, align — tuned per plate after review
ANCH = json.loads((H / 'anchors2.json').read_text()) if (H / 'anchors2.json').exists() else {}
PHOTO = ['p01-hero', 'p02-open', 'p03-model', 'p04-model-apply', 'p06-hero-ingredient', 'p07-texture', 'p08-lifestyle']

def g45(p, key, yc=0.5):
    im = load(f'{p}-{key}')
    return pad_to(im, 0.8) if key == 'p01-hero' else crop_to(im, 0.8, yc)  # 2:3 -> 4:5 by trimming top/bottom (no edge smear)

def build(pw):
    for p, c in C.items():
        for k in PHOTO:
            if (GEN / f'{p}-{k}.png').exists():
                finish(g45(p, k), (1600, 2000), FIN / f'{p}-{k}.jpg')
        W, Hh = 1600, 2000
        # T1: ingredients headline + bullets (top-left calm zone)
        if (GEN / f'{p}-p05-ingredients.png').exists():
            bl = ''.join(f'<li>{b}</li>' for b in c['g5b'])
            render(pw, page(W, Hh, c, """
              .t{left:110px;top:130px;width:760px} .t .h{font-size:112px;margin-top:22px} .eb{font-size:32px}
              ul{list-style:none;margin-top:48px;display:grid;gap:22px;font-size:46px;font-weight:600}
              li{display:flex;gap:16px;align-items:center} li:before{content:'';width:12px;height:12px;border-radius:50%;background:currentColor;opacity:.55}""",
              f"<img class='cv abs' style='inset:0' src='{uri(g45(p,'p05-ingredients').resize((W,Hh)), p+'t1')}'><div class='abs t'><div class=eb>Inside the bottle</div><div class=h>{c['g5h']}</div><ul>{bl}</ul></div>"),
              W, Hh, FIN / f'{p}-t1-ingredients.jpg')
        # T2: headline band + photo card + 2x2 ingredient grid (no type over the product)
        if (GEN / f'{p}-p09-callout.png').exists():
            cells = ''.join(f"<div class=cell><b>{nm}</b><span>{role}</span></div>" for nm, role in c['call'])
            render(pw, page(W, Hh, c, """
              .top{left:0;right:0;top:96px;text-align:center} .top .h{font-size:92px;margin-top:20px} .eb{font-size:32px}
              .card{left:90px;top:330px;width:900px;height:1580px;border-radius:32px;overflow:hidden}
              .grid{left:1050px;right:90px;top:330px;height:1580px;display:flex;flex-direction:column;justify-content:space-between}
              .cell{display:flex;flex-direction:column;gap:10px;border-top:2px solid rgba(0,0,0,.14);padding-top:22px;flex:1}
              .cell b{font-family:'Instrument Sans';font-size:46px;font-weight:600;line-height:1.08;letter-spacing:-.01em}
              .cell span{font-size:34px;line-height:1.25;opacity:.82}""",
              f"<div class='abs top'><div class=eb>{c['ebc']}</div><div class=h>{c['hc']}</div></div>"
              f"<div class='abs card'><img class=cv src='{uri(load(f'{p}-p09-callout'), p+'t2')}' style='object-position:50% 50%'></div>"
              f"<div class='abs grid'>{cells}</div>"), W, Hh, FIN / f'{p}-t2-callout.jpg')
        # T3: how to use — photo card on top, steps below
        if (GEN / f'{p}-p10-hand.png').exists():
            st = ''.join(f"<div class=st><b>0{i+1}</b><span>{s}</span></div>" for i, s in enumerate(c['steps']))
            render(pw, page(W, Hh, c, """
              .card{left:90px;right:90px;top:90px;height:1000px;border-radius:32px;overflow:hidden}
              .t{left:110px;right:110px;top:1150px} .t .h{font-size:88px;margin:16px 0 30px} .eb{font-size:32px}
              .st{display:grid;grid-template-columns:100px 1fr;padding:22px 0;border-top:2px solid rgba(0,0,0,.12);font-size:42px;line-height:1.28;font-weight:500}
              .st b{font-family:'Instrument Sans';font-weight:600;font-size:48px;line-height:1}""",
              f"<div class='abs card'><img class=cv src='{uri(load(f'{p}-p10-hand'), p+'t3')}' style='object-position:50% 35%'></div>"
              f"<div class='abs t'><div class=eb>{c['ebh']}</div><div class=h>{c['hh']}</div>{st}</div>"), W, Hh, FIN / f'{p}-t3-howto.jpg')
        # T4: flat lay with headline band and ingredient row
        if (GEN / f'{p}-p11-flatlay.png').exists():
            row = ''.join(f'<span>{n}</span>' for n in c['fl'])
            render(pw, page(W, Hh, c, """
              .top{left:100px;right:100px;top:96px;text-align:center} .top .h{font-size:96px;margin-top:20px} .eb{font-size:32px}
              .card{left:90px;right:90px;top:400px;bottom:250px;border-radius:32px;overflow:hidden}
              .row{left:90px;right:90px;bottom:120px;display:flex;justify-content:space-between;font-family:'Instrument Sans';font-weight:600;font-size:44px;letter-spacing:.01em}""",
              f"<div class='abs top'><div class=eb>{c['ebf']}</div><div class=h>{c['hf']}</div></div>"
              f"<div class='abs card'><img class=cv src='{uri(load(f'{p}-p11-flatlay'), p+'t4')}'></div><div class='abs row'>{row}</div>"),
              W, Hh, FIN / f'{p}-t4-flatlay.jpg')
        # home showcase
        if (GEN / f'{p}-home-desk.png').exists():
            finish(crop_to(load(f'{p}-home-desk'), 16 / 9, 0.5), (1920, 1080), FIN / f'{p}-home-desktop.jpg')
        if (GEN / f'{p}-home-mob.png').exists():
            finish(crop_to(load(f'{p}-home-mob'), 3 / 4, 0.45), (1086, 1448), FIN / f'{p}-home-mobile.jpg')

if __name__ == '__main__':
    with sync_playwright() as s:
        b = s.chromium.launch(); build(b); b.close()
