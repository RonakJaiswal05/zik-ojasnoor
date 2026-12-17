# build.py <module> <photo> [photo2]  -> renders out/aplus/aura-<n>-<name>.jpg via headless Chromium
import sys, os, subprocess, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
CHROME = os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\chromium-1255\chrome-win64\chrome.exe")
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Nunito:wght@400;500;600;700&display=block" rel="stylesheet">'

INK = "#57311F"
BASE = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:2000px;height:2000px;overflow:hidden}
body{position:relative;font-family:'Nunito',sans-serif;color:%s;-webkit-font-smoothing:antialiased}
.bg{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.h{font-family:'Instrument Sans',sans-serif;font-weight:600;letter-spacing:-0.035em;line-height:.98}
.eb{font-family:'Instrument Sans',sans-serif;font-weight:600;font-size:30px;letter-spacing:.22em;text-transform:uppercase}
.safe{position:absolute;left:220px;right:220px}
svg.i{width:84px;height:84px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
""" % INK

ICON = {
 "sun": '<svg class="i" viewBox="0 0 48 48"><circle cx="24" cy="24" r="8"/><path d="M24 6v5M24 37v5M6 24h5M37 24h5M11.3 11.3l3.5 3.5M33.2 33.2l3.5 3.5M11.3 36.7l3.5-3.5M33.2 14.8l3.5-3.5"/></svg>',
 "spark": '<svg class="i" viewBox="0 0 48 48"><path d="M24 7c1.6 9.2 7.8 15.4 17 17-9.2 1.6-15.4 7.8-17 17-1.6-9.2-7.8-15.4-17-17 9.2-1.6 15.4-7.8 17-17z"/></svg>',
 "drop": '<svg class="i" viewBox="0 0 48 48"><path d="M24 6c6 8.5 12 15 12 22a12 12 0 0 1-24 0c0-7 6-13.5 12-22z"/></svg>',
 "leaf": '<svg class="i" viewBox="0 0 48 48"><path d="M10 38C10 20 22 10 40 9c0 18-10 29-27 29"/><path d="M10 38c6-8 12-13 20-18"/></svg>',
}

def img(p):
    return pathlib.Path(p).resolve().as_uri()

def page(css, body):
    return f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}<style>{BASE}{css}</style></head><body>{body}</body></html>"

def m1(ph, ph2=None):
    css = """
    .top{top:140px;text-align:center}
    .top .h{font-size:132px;margin-top:26px}
    .ben{bottom:170px;display:flex;justify-content:space-between;gap:40px;text-align:center}
    .ben div{flex:1;display:flex;flex-direction:column;align-items:center;gap:22px;font-size:40px;font-weight:600;line-height:1.2}
    .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(251,240,226,.25) 0%,rgba(251,240,226,0) 28%)}
    """
    b = f"""<img class=bg src="{img(ph)}"><div class=shade></div>
    <div class="safe top"><div class=eb>Brightening serum · Morning</div>
    <div class=h>The glow of an oil,<br>the lightness of water.</div></div>
    <div class="safe ben">
      <div>{ICON['sun']}<span>Restores even-toned<br>radiance</span></div>
      <div>{ICON['spark']}<span>Brightens dull-<br>looking skin</span></div>
      <div>{ICON['drop']}<span>Weightless,<br>non-greasy</span></div>
    </div>"""
    return page(css, b)

def m2(ph, ph2):
    css = """
    body{background:linear-gradient(160deg,#E7B98A 0%,#E9C4B2 55%,#EBD8C3 100%)}
    .top{top:250px;text-align:center}
    .top .h{font-size:140px;margin-top:30px}
    .circ{position:absolute;top:700px;width:700px;height:700px;border-radius:50%;overflow:hidden;box-shadow:0 30px 80px rgba(87,49,31,.22)}
    .circ img{width:100%;height:100%;object-fit:cover}
    .c1{left:230px}.c2{right:230px}.c2 img{transform:scale(1.45);transform-origin:20% 95%}
    .lab{position:absolute;top:1440px;width:700px;text-align:center}
    .lab b{display:block;font-family:'Instrument Sans';font-weight:600;font-size:50px;letter-spacing:-.02em;margin-bottom:14px}
    .lab span{font-size:33px;line-height:1.35;display:block;padding:0 30px}
    .l1{left:230px}.l2{right:230px}
    .arrow{position:absolute;top:1020px;left:950px;width:100px;height:60px}
    .badges{bottom:230px;display:flex;justify-content:center;gap:28px}
    .badges div{display:flex;align-items:center;gap:16px;border:2px solid rgba(87,49,31,.45);border-radius:999px;padding:16px 34px 16px 24px;font-size:31px;font-weight:600}
    .badges svg.i{width:46px;height:46px}
    """
    b = f"""<div class="safe top"><div class=eb>Botanicals + clinical actives</div><div class=h>Heritage, measured.</div></div>
    <div class="circ c1"><img src="{img(ph)}"></div><div class="circ c2"><img src="{img(ph2)}"></div>
    <svg class=arrow viewBox="0 0 100 60" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"><path d="M10 30h78M70 12l18 18-18 18"/></svg>
    <div class="lab l1"><b>Haridra (Turmeric)</b><span>Varnya (complexion-promoting)</span></div>
    <div class="lab l2"><b>Tetrahydrocurcumin</b><span>A colourless, non-staining form of turmeric that helps restore clarity</span></div>
    <div class="safe badges"><div>{ICON['sun']}Morning</div><div>{ICON['leaf']}Barrier-kind botanicals</div><div>{ICON['drop']}Weightless, non-greasy</div></div>"""
    return page(css, b)

def m3(ph, ph2=None):
    css = """
    .top{top:150px;text-align:center}
    .top .h{font-size:136px;margin-top:26px}
    .co{position:absolute;width:520px;font-size:31px;line-height:1.35;font-weight:600}
    .co b{display:block;font-family:'Instrument Sans';font-weight:600;font-size:46px;letter-spacing:-.02em;margin-bottom:8px}
    .co.r{text-align:right}
    svg.ln{position:absolute;inset:0;width:2000px;height:2000px}
    .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(245,228,210,0) 78%,rgba(245,228,210,.88) 90%)}
    """
    b = f"""<img class=bg src="{img(ph)}"><div class=shade></div>
    <div class="safe top"><div class=eb>Key ingredients</div><div class=h>What goes inside.</div></div>
    <svg class=ln viewBox="0 0 2000 2000" fill="none" stroke="{INK}" stroke-width="2.5">
      <path d="M330 850 V950"/><circle cx="330" cy="955" r="8" fill="{INK}"/>
      <path d="M1640 790 V870"/><circle cx="1640" cy="875" r="8" fill="{INK}"/>
      <path d="M330 1755 V1580"/><circle cx="330" cy="1575" r="8" fill="{INK}"/>
      <path d="M1660 1755 V1580"/><circle cx="1660" cy="1575" r="8" fill="{INK}"/>
    </svg>
    <div class="co" style="left:230px;top:600px"><b>Kumkuma (Saffron)</b>Classical Varnya herb for clarity and an even-looking tone</div>
    <div class="co r" style="right:230px;top:540px"><b>Haridra (Turmeric)</b>Calms the look of redness and brightens dull-looking skin</div>
    <div class="co" style="left:230px;top:1770px"><b>Mandukaparni</b>Supports firmness and helps smooth the look of fine lines</div>
    <div class="co r" style="right:230px;top:1770px"><b>Aloesin</b>Targets the look of uneven tone and dark spots</div>"""
    return page(css, b)

def m4(ph, ph2=None):
    css = """
    body{background:#EAD7C2}
    .ph{position:absolute;left:0;top:0;width:2000px;height:1320px;object-fit:cover;object-position:50% 36%}
    .top{position:absolute;left:220px;top:150px;width:900px}
    .top .h{font-size:100px;margin-top:22px}
    
    .steps{top:1410px;display:flex;gap:56px}
    .steps div{flex:1}
    .steps .n{font-family:'Instrument Sans';font-weight:600;font-size:120px;letter-spacing:-.04em;line-height:1;color:#B5793A}
    .steps p{font-size:37px;line-height:1.3;font-weight:600;margin-top:18px}
    .note{bottom:110px;font-size:30px;letter-spacing:.04em;opacity:.8}
    """
    b = f"""<img class=ph src="{img(ph)}">
    <div class=top><div class=eb>The ritual · Morning</div><div class=h>How &amp; when<br>to use me</div></div>
    <div class="safe steps">
      <div><div class=n>01</div><p>Press 2–3 pumps into clean, slightly damp skin.</p></div>
      <div><div class=n>02</div><p>Gently sweep outward from the centre of the face.</p></div>
      <div><div class=n>03</div><p>Always follow with sunscreen.</p></div>
    </div>
    <div class="safe note">On first use, patch-test on the inner elbow for 24 hours.</div>"""
    return page(css, b)

def m5(ph, ph2=None):
    css = """
    body{background:linear-gradient(170deg,#E9BF96 0%,#E8C3B3 60%,#EBD6C2 100%)}
    .top{top:130px;text-align:center}
    .top .h{font-size:128px;margin-top:24px}
    .top p{font-size:40px;margin-top:22px;font-weight:600}
    .panel{position:absolute;left:220px;top:560px;width:1560px;height:1330px;border-radius:36px;overflow:hidden;box-shadow:0 30px 80px rgba(87,49,31,.18)}
    .panel img{width:100%;height:100%;object-fit:cover;object-position:50% 70%}
    """
    b = f"""<div class="safe top"><div class=eb>Texture</div><div class=h>Weightless, non-greasy.</div><p>Ayurveda, without the oiliness.</p></div>
    <div class=panel><img src="{img(ph)}"></div>"""
    return page(css, b)

def m6(ph, ph2=None):
    css = """
    .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,20,30,.35) 0%,rgba(30,20,30,0) 32%)}
    .top{top:120px;text-align:center;color:#FBF8F4}
    .top .h{font-size:132px;margin-top:24px}
    .top p{font-size:38px;margin-top:22px;font-weight:600}
    """
    b = f"""<img class=bg src="{img(ph)}"><div class=shade></div>
    <div class="safe top"><div class=eb>Complete your ritual</div><div class=h>By day, Aura.<br>By night, Bloom.</div><p>Illuminate by day, repair by night.</p></div>"""
    return page(css, b)

MODS = {"1": ("ritual", m1), "2": ("why", m2), "3": ("ingredients", m3), "4": ("howto", m4), "5": ("texture", m5), "6": ("pair", m6)}

if __name__ == "__main__":
    k, ph = sys.argv[1], sys.argv[2]
    ph2 = sys.argv[3] if len(sys.argv) > 3 else None
    name, fn = MODS[k]
    tag = sys.argv[4] if len(sys.argv) > 4 else ""
    html = HERE / f"m{k}{tag}.html"
    html.write_text(fn(ph, ph2), encoding="utf-8")
    png = HERE / f"m{k}{tag}.png"
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=2000,2000", "--virtual-time-budget=8000", f"--screenshot={png}", html.as_uri()],
                   capture_output=True, timeout=120)
    im = Image.open(png).convert("RGB")
    assert im.size == (2000, 2000), im.size
    dest = OUT / f"aura-{k}-{name}.jpg" if not tag else HERE / f"aura-{k}-{name}{tag}.jpg"
    im.save(dest, "JPEG", quality=92, subsampling=0)
    print("saved", dest)
