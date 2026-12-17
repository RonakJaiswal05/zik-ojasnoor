import sys, os, glob
from PIL import Image
d, outdir, s, start, log, pf = sys.argv[1:7]
files = sorted(glob.glob(os.path.join(d, "*.png")), key=os.path.getmtime)
v = int(start)
if not files:
    print("NO IMAGES in", d)
for f in files:
    im = Image.open(f).convert("RGB")
    while os.path.exists(os.path.join(outdir, f"{s}-v{v}.jpg")): v += 1
    p = os.path.join(outdir, f"{s}-v{v}.jpg")
    im.save(p, quality=94)
    rel = f"out/sets/{s}-v{v}.jpg"
    with open(log, "a", encoding="utf-8") as L:
        L.write(f"READY {rel} | codex in-scene gen ({im.size[0]}x{im.size[1]}) | set refs + shoot photos | prompt {pf}; NOT yet label-checked\n")
    print("saved", p, im.size)
    v += 1
