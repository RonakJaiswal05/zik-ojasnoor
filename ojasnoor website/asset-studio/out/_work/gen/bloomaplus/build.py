# Build + render Bloom A+ modules. usage: python build.py <module> [img1] [img2]
import sys, subprocess, os
from PIL import Image
ROOT = "C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
W = ROOT + "/out/_work/gen/bloomaplus"
CH = os.environ["LOCALAPPDATA"] + "/ms-playwright/chromium-1255/chrome-win64/chrome.exe"
NAMES = {"4b": "bloom-4-howto", "1": "bloom-1-ritual", "2": "bloom-2-why", "3": "bloom-3-ingredients",
         "4": "bloom-4-howto", "5": "bloom-5-texture", "6": "bloom-6-pair"}

HEAD = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Nunito:wght@400;500;600;700&display=block" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0;padding:0}html,body{width:2000px;height:2000px;overflow:hidden;background:#10163A}
body{position:relative;color:#F1EEF8;font-family:Nunito,sans-serif;-webkit-font-smoothing:antialiased}
.bg{position:absolute;left:0;top:0;width:2000px;height:2000px;object-fit:cover}
.a{position:absolute}.c{text-align:center}
.eb{font-family:'Instrument Sans';font-weight:600;font-size:34px;letter-spacing:.2em;text-transform:uppercase;color:#C9BCEB}
.h{font-family:'Instrument Sans';font-weight:600;letter-spacing:-.035em;line-height:.98;color:#F4F1FA;text-wrap:balance}
.b{font-family:Nunito;font-weight:500;line-height:1.4;color:#DCD6EE;text-wrap:pretty}
.lil{color:#C9BCEB}
</style></head><body>"""
END = "</body></html>"
ic = lambda d: f'<svg width="110" height="110" viewBox="0 0 24 24" fill="none" stroke="#C9BCEB" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
MOON = '<path d="M18.8 14.6A7.4 7.4 0 0 1 9.4 5.2a7.4 7.4 0 1 0 9.4 9.4z"/>'
LINES = '<path d="M4 8.5c2.7-1.6 5.3-1.6 8 0s5.3 1.6 8 0"/><path d="M4 12.5c2.7-1.6 5.3-1.6 8 0s5.3 1.6 8 0"/><path d="M4 16.5c2.7-1.6 5.3-1.6 8 0s5.3 1.6 8 0"/>'
DROP = '<path d="M12 3.6c3.1 4 5.4 7.1 5.4 10a5.4 5.4 0 0 1-10.8 0c0-2.9 2.3-6 5.4-10z"/><path d="M9.6 14.2a2.5 2.5 0 0 0 2.2 2.4"/>'
img = lambda p, cls="bg", st="": f'<img class="{cls}" style="{st}" src="file:///{W}/{p}">'
shade = lambda css: f'<div class="a" style="left:0;top:0;width:2000px;height:2000px;background:{css}"></div>'

def m1(i):
    ben = [(MOON, "Deep overnight nourishment"), (LINES, "Softens the appearance of fine expression lines"), (DROP, "Plumps dehydration creases")]
    cols = "".join(f'<div style="width:400px;display:flex;flex-direction:column;align-items:center;gap:26px">{ic(d)}<div class="b c" style="font-size:38px;line-height:1.3;color:#F1EEF8">{t}</div></div>' for d, t in ben)
    return (img(i, "a", "left:0;top:-280px;width:2000px;height:2000px") + shade("linear-gradient(180deg,rgba(12,16,46,.45) 0%,rgba(12,16,46,0) 30%,rgba(12,16,46,0) 66%,rgba(10,13,38,.94) 80%,#0A0D26 100%)") +
        '<div class="a c" style="left:260px;width:1480px;top:150px"><div class="eb">Oja Midnight Bloom &middot; Tone Perfecting Serum</div>'
        '<div class="h" style="font-size:160px;margin-top:36px">Repair while<br>you sleep.</div></div>'
        f'<div class="a" style="left:260px;width:1480px;top:1590px;display:flex;justify-content:space-between">{cols}</div>')

def m2(i1, i2):
    circ = lambda p, t, s: (f'<div style="width:640px;display:flex;flex-direction:column;align-items:center">'
        f'<div style="width:640px;height:640px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px #C9BCEB,0 0 0 22px rgba(201,188,235,.12),0 40px 120px rgba(0,0,0,.45)">{img(p,"",  "width:100%;height:100%;object-fit:cover")}</div>'
        f'<div class="h c" style="font-size:66px;margin-top:70px;line-height:1.05">{t}</div><div class="b c" style="font-size:40px;margin-top:22px;width:600px">{s}</div></div>')
    return (shade("radial-gradient(1400px 1100px at 50% 30%,#2C3477 0%,#1A2056 45%,#0E1236 100%)") +
        '<div class="a c" style="left:260px;width:1480px;top:150px"><div class="eb">Why it&rsquo;s different</div>'
        '<div class="h" style="font-size:132px;margin-top:40px">What the day defends, the night restores.</div></div>'
        '<div class="a" style="left:270px;width:1460px;top:760px;display:flex;justify-content:space-between">'
        + circ(i1, "Cooling herbs", "to settle the day&rsquo;s heat") + circ(i2, "Rejuvenating ones", "to feed the skin&rsquo;s root layers while you sleep") + '</div>'
        '<div class="a c" style="left:260px;width:1480px;top:1780px"><div class="b lil" style="font-size:34px">Night, ruled by the cooling Soma, is when Ayurveda places Prasadana (purification) and Posana&nbsp;(deep&nbsp;nourishment).</div></div>')

def m3(i, pts):
    # pts: list of (name, action, text_x, text_y, align, dot_x, dot_y)
    out = img(i) + shade("linear-gradient(180deg,rgba(12,16,46,.7) 0%,rgba(12,16,46,0) 30%,rgba(12,16,46,0) 70%,rgba(12,16,46,.55) 100%)")
    out += '<div class="a" style="left:260px;width:1480px;top:150px"><div class="eb">Key ingredients</div><div class="h" style="font-size:150px;margin-top:36px">Built on the four pillars.</div></div>'
    svg = '<svg class="a" style="left:0;top:0" width="2000" height="2000">'
    for n, a, tx, ty, al, dx, dy in pts:
        ex = tx + (430 if al == "left" else -30) if al == "left" else tx - 30
        ex = tx + 440 if al == "left" else tx - 20
        ax = (tx - 20) if al == "right" else (tx + 460)
        svg += f'<line x1="{ax}" y1="{ty+40}" x2="{dx}" y2="{dy}" stroke="#E3DAF7" stroke-width="3.5" stroke-dasharray="3 11" stroke-linecap="round"/><circle cx="{dx}" cy="{dy}" r="11" fill="#F1EEF8"/><circle cx="{dx}" cy="{dy}" r="24" fill="none" stroke="#F1EEF8" stroke-width="2" opacity=".6"/>'
        out += f'<div class="a" style="left:{tx}px;top:{ty}px;width:440px;text-align:{"right" if al=="left" else "left"}"><div class="h" style="font-size:58px;line-height:1.05">{n}</div><div class="b lil" style="font-size:36px;margin-top:12px;white-space:nowrap">{a}</div></div>'
    return out + svg + "</svg>"

def m4(i):
    steps = [("Warm", "3&ndash;4 drops between your palms."), ("Press", "onto the face, then massage in slow upward strokes for one minute."), ("Leave", "it on overnight, as the last step at night.")]
    cols = "".join(f'<div style="width:440px"><div class="h lil" style="font-size:120px">0{k+1}</div><div class="b" style="font-size:40px;margin-top:20px;color:#F1EEF8"><b style="font-family:\'Instrument Sans\';font-weight:600">{a}</b> {t}</div></div>' for k, (a, t) in enumerate(steps))
    return (img(i, "a", "left:0;top:0;width:2000px;height:1180px;object-fit:cover") +
        shade("linear-gradient(180deg,rgba(12,16,46,.55) 0%,rgba(12,16,46,0) 25%,rgba(12,16,46,0) 45%,#10163A 59%,#10163A 100%)") +
        '<div class="a" style="left:260px;width:1480px;top:150px"><div class="eb">How to use</div><div class="h" style="font-size:150px;margin-top:36px">The Lunar Ritual.</div></div>'
        f'<div class="a" style="left:260px;width:1480px;top:1290px;display:flex;justify-content:space-between">{cols}</div>')

def m4b(i):
    steps = [("Warm", "3&ndash;4 drops between your palms."), ("Press", "them onto the face, then massage in slow upward strokes for one minute."), ("Leave", "it on overnight.")]
    rows = "".join(f'<div style="display:flex;gap:34px;align-items:flex-start;margin-top:{0 if k==0 else 40}px"><div class="h lil" style="font-size:92px;width:120px;flex:none;line-height:.9">0{k+1}</div><div class="b" style="font-size:38px;color:#F1EEF8;padding-top:4px"><b style="font-family:\'Instrument Sans\';font-weight:600">{a}</b> {t}</div></div>' for k, (a, t) in enumerate(steps))
    return (img(i) + '<div class="a" style="left:0;top:0;width:2000px;height:1260px;background:linear-gradient(90deg,rgba(12,16,46,.8) 0%,rgba(12,16,46,.55) 30%,rgba(12,16,46,0) 44%);-webkit-mask-image:linear-gradient(180deg,#000 80%,transparent 100%)"></div>' +
        '<div class="a" style="left:260px;width:540px;top:170px"><div class="eb">How to use</div><div class="h" style="font-size:124px;margin-top:34px;width:700px">The Lunar<br>Ritual.</div>'
        '<div class="b lil" style="font-size:34px;margin-top:30px">As the last step at night.</div>'
        f'<div style="margin-top:56px">{rows}</div></div>')

def m5(i):
    return (img(i) + shade("linear-gradient(160deg,rgba(12,16,46,.75) 0%,rgba(12,16,46,0) 45%)") +
        '<div class="a" style="left:260px;width:1100px;top:170px"><div class="eb">The texture</div>'
        '<div class="h" style="font-size:150px;margin-top:36px">Rested, not coated.</div>'
        '<div class="b" style="font-size:46px;margin-top:40px;width:860px">Works while you sleep, so you wake to skin that looks rested, not coated.</div></div>')

def m6(i):
    return (img(i) + shade("linear-gradient(180deg,rgba(12,16,46,.6) 0%,rgba(12,16,46,0) 36%,rgba(12,16,46,0) 72%,rgba(10,13,38,.9) 100%)") +
        '<div class="a c" style="left:260px;width:1480px;top:150px"><div class="eb">Complete your ritual</div>'
        '<div class="h" style="font-size:170px;margin-top:40px">By day, Aura.<br>By night, Bloom.</div></div>'
        '<div class="a c" style="left:260px;width:1480px;top:1780px"><div class="b" style="font-size:44px;color:#F1EEF8">Illuminate by day, repair by night.</div></div>')

def render(mod, html, tag=""):
    name = NAMES[mod] + tag
    hp = f"{W}/{name}.html"; pp = f"{W}/{name}.png"
    open(hp, "w", encoding="utf-8").write(HEAD + html + END)
    subprocess.run([CH, "--headless=new", "--hide-scrollbars", "--virtual-time-budget=6000", "--window-size=2000,2000",
                    f"--screenshot={pp}", "file:///" + hp], capture_output=True, timeout=120)
    im = Image.open(pp).convert("RGB")
    out = f"{W}/{name}.jpg"; im.save(out, quality=93, subsampling=0)
    print("rendered", out, im.size)

if __name__ == "__main__":
    import json
    mod = sys.argv[1]; args = sys.argv[2:]
    tag = os.environ.get("TAG", "")
    if mod == "3":
        html = m3(args[0], json.loads(open(f"{W}/pts3.json").read()))
    else:
        html = {"1": m1, "2": m2, "4": m4, "4b": m4b, "5": m5, "6": m6}[mod](*args)
    render(mod, html, tag)
