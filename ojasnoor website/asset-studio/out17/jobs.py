"""17-Dec generation batch: close-up gallery + A+ plates for both serums.
python jobs.py [job-prefix ...]   -> runs matching jobs through Codex, 6 at a time.
Outputs: gen/<job>.png  logs: logs/<job>.log
Spec: ../reference/gallery-study/GALLERY-SPEC.md, ../SPEC.md
"""
import sys, subprocess, pathlib, concurrent.futures as cf, shutil, time

HERE = pathlib.Path(__file__).resolve().parent
REF = HERE.parent / 'reference'
OC = REF / 'opencap'
GEN = HERE / 'gen'; GEN.mkdir(exist_ok=True)
LOG = HERE / 'logs'; LOG.mkdir(exist_ok=True)

P = {
 'aura': dict(
   name='Timeless Aura', hexb='#EFE6DA', colour='warm ivory / soft cream',
   label="small 'oja' mark followed by 'TIMELESS AURA' in serif capitals; below it 'Firming Radiance Serum'; then the large 'OjasNoor' wordmark with the Devanagari 'ओजस · नूर' under it; at the bottom small 'Aloesin-Peptide'",
   bg='a seamless warm gradient from #F4ECE4 to #EBDDD2 (soft ivory-blush)',
   capped=['oc-7440.jpg'], opened=['oc-7434.jpg', 'oc-7431.jpg', 'oc-7436.jpg'],
   model='shilpa-a-compcard.png', model_name='Shilpa',
   ingr=['saffron threads (kumkuma)', 'fresh turmeric root (haridra)', 'fresh centella / mandukaparni leaves', 'a split aloe vera leaf'],
   mood='warm golden morning sunlight'),
 'bloom': dict(
   name='Midnight Bloom', hexb='#BFD3DE', colour='powder blue / pale misty blue',
   label="small 'oja' mark followed by 'MIDNIGHT BLOOM' in serif capitals; below it 'Tone Perfecting Serum'; then the large 'OjasNoor' wordmark with the Devanagari 'ओजस · नूर' under it; at the bottom small 'Eladi-SpringSnow-TXA'",
   bg='a seamless cool gradient from #E3EDF4 to #CCDDEA (pale misty blue)',
   capped=['oc-7421.jpg'], opened=['oc-7425.jpg', 'oc-7422.jpg', 'oc-7427.jpg'],
   model='ritu-mr-compcard.png', model_name='Ritu',
   ingr=['white edelweiss flowers', 'dried shatavari roots', 'fresh centella leaves', 'holy basil (tulsi) sprigs'],
   mood='cool blue moonlit evening light'),
}

def bottle(p, state):
    d = P[p]
    base = (f"the OjasNoor {d['name']} serum bottle, copied exactly from the attached reference photos: a matte soft-touch "
            f"{d['colour']} ({d['hexb']}) bottle, about 10.5 cm tall and 4.5 cm wide, straight sides with a softly rounded base. "
            f"The label is printed straight onto the bottle in dark brown-maroon ink: {d['label']}. Reproduce the label text and "
            f"layout exactly as in the reference photos; never invent or misspell words.")
    if state == 'capped':
        return base + (" It is CLOSED with its tall matte cylindrical cap of the same colour (the cap is roughly 45% of the total height).")
    return base + (" The cap is OFF: show the same-colour pump exactly as in the reference photos - a round collar and a short "
                   "pump head with a small rectangular nozzle pointing sideways. The removed cap (same colour, its flat top carries "
                   "a dark brown circular leaf emblem) rests next to the bottle.")

SERUM = ("The serum itself is an opaque, creamy, milk-white lotion with a soft glossy sheen, like thick milk or light cream. "
         "It is never golden, yellow, clear, translucent or gel-like.")
RULES = ("Photorealistic premium skincare product photography (shot on a medium-format camera, 100 mm macro, f/8, soft diffused "
         "key light, gentle realistic contact shadow, crisp focus on the label). True physical scale. No added text, no logos other "
         "than the bottle's own label, no watermark. No border, no frame, no neon, no glowing lines or light outlines, no vignette box.")
SIZE = "Output a single portrait image, 2:3 aspect (1024x1536)."

def J(p, key, comp, refs, extra=''):
    return dict(job=f'{p}-{key}', refs=refs, prompt=' '.join([
        f"Use your image generation tool to create one new image.", comp, extra, SERUM, RULES, SIZE,
        f"Save the final image into the current directory as {p}-{key}.png (copy it from wherever the tool writes it)."]))

def jobs():
    out = []
    for p, d in P.items():
        cap = [str(OC / f) for f in d['capped']] + [str(OC / d['opened'][0])]
        opn = [str(OC / f) for f in d['opened']]
        mdl = [str(REF / 'models' / d['model'])] + opn[:1]
        out += [
         J(p, 'g1-hero', f"Gallery hero packshot of {bottle(p,'capped')} Single bottle, centred, front-facing, camera at eye level "
           f"tilted 4 degrees down. The bottle is LARGE and close to camera: it fills 76% of the image height, top of the cap at 13% "
           f"from the top edge, base at 11% from the bottom edge. Background: {d['bg']}, studio seamless, nothing else in frame.", cap),
         J(p, 'g2-open', f"'In action' gallery shot of {bottle(p,'open')} The bottle fills 70% of the image height, centred slightly "
           f"left, camera 10 degrees above. A single small bead of the milk-white serum sits on the pump nozzle with one drip running "
           f"down the collar. The cap leans against the bottle base, logo emblem facing camera. Background: {d['bg']}.", opn),
         J(p, 'g3-duo', f"Close premium duo shot: two identical copies of {bottle(p,'capped')} The front bottle is very close to camera "
           f"and fills 80% of the image height, standing slightly left of centre; the second bottle stands behind and to the right, "
           f"partly cropped by the right edge, softly out of focus. They stand on a glossy reflective surface with a soft mirror "
           f"reflection. Background: {d['bg']}. Shallow depth of field.", cap),
         J(p, 'g4-model', f"Beauty portrait of {d['model_name']}, the woman in the first attached comp card - keep her real face, "
           f"features, hair and natural skin tone exactly (no skin lightening, no retouching into someone else). She wears NO makeup, "
           f"bare natural skin with real texture, softly glowing. Tight crop: her face fills 65% of the image height, eyes in the upper "
           f"third, head turned three-quarters. She holds {bottle(p,'capped')} up beside her cheek and jaw, the bottle filling about 30% "
           f"of the image height with the label facing camera, held naturally in her fingers at true scale (about palm length). "
           f"Plain studio background matching {d['bg']}. {d['mood']}.", mdl + cap[:1]),
         J(p, 'g5-ingredients', f"Ingredient story shot for text overlay. {bottle(p,'capped')} The bottle stands in the RIGHT half, "
           f"filling 60% of the image height, its base in the lower 15% of the frame. Real {', '.join(d['ingr'][:3])} are arranged "
           f"around and overlapping the base of the bottle as crisp macro still-life. The upper-left 45% x 35% of the image is calm "
           f"empty background for a headline. Background: {d['bg']}.", cap),
         J(p, 'g6-ooze', f"Dynamic texture shot: {bottle(p,'open')} The bottle lies tilted on a 40-degree diagonal, nozzle pointing "
           f"down-left, filling 62% of the image height; a ribbon of thick milk-white serum flows from the nozzle down to the bottom "
           f"edge of the frame and pools glossily. The cap rests nearby. Background: {d['bg']}.", opn),
         J(p, 'g7-swatch', f"Top-down texture swatch photograph: four generous swipes and swirls of the milk-white serum spread "
           f"across a smooth surface coloured {d['hexb']}, the swatches filling 85% of the frame, showing rich creamy texture, soft "
           f"peaks and a light glossy sheen. No bottle in frame. Even soft daylight from the top left.", opn[:1]),
         # --- A+ plates (type is added afterwards in HTML) ---
         J(p, 'a1-macro', f"Extreme close-up macro of {bottle(p,'capped')} seen from slightly above, so the cap top with its dark "
           f"brown circular leaf emblem and the upper label are visible. The bottle fills over 85% of the frame, cropped at the bottom "
           f"edge. Background: {d['bg']}. Luxurious, tactile, matte soft-touch surface detail.", cap),
         J(p, 'a2-callout', f"Clean centred hero for a labelled ingredient diagram: {bottle(p,'open')} The open bottle stands in "
           f"the exact centre, filling 58% of the image height. Four small real ingredients float or rest at the four corners around "
           f"it with clear space between: {', '.join(d['ingr'])}. Lots of calm empty background between the bottle and each "
           f"ingredient for text labels. Background: {d['bg']}.", opn),
         J(p, 'a3-hand', f"How-to-use shot: a woman's hand with natural Indian skin tone and short bare nails presses the pump of "
           f"{bottle(p,'open')} dispensing a pearl of milk-white serum onto the fingertips of her other hand. Tight crop on the hands "
           f"and bottle: the bottle fills 55% of the image height and is at true scale to the hand (about the length of the palm). "
           f"Background: {d['bg']}, {d['mood']}.", opn),
         J(p, 'a4-ritual', f"Lifestyle ritual still-life on a stone ledge in {d['mood']}: {bottle(p,'open')} The bottle is large, "
           f"filling 62% of the image height, standing left of centre; beside it a small brass bowl holding a pool of the milk-white "
           f"serum, a folded linen cloth and {d['ingr'][0]}. Soft natural shadows. Calm empty wall in the top 30% for a headline.", opn),
        ]
    # combo: both serums together, close
    both = [str(OC / 'oc-7434.jpg'), str(OC / 'oc-7425.jpg'), str(OC / 'oc-7440.jpg'), str(OC / 'oc-7421.jpg')]
    out.append(dict(job='combo-a5', refs=both, prompt=' '.join([
        "Use your image generation tool to create one new image.",
        f"Close premium pair shot of two different serum bottles side by side, copied exactly from the attached reference photos. "
        f"LEFT: {bottle('aura','open')} RIGHT: {bottle('bloom','capped')} Both bottles stand close to camera on a glossy stone "
        f"ledge, together filling 74% of the image height; the left bottle a little forward. Background split softly from warm "
        f"morning ivory light on the left to cool blue twilight on the right. Calm empty space in the top 22% for a headline.",
        SERUM, RULES, SIZE, "Save the final image into the current directory as combo-a5.png (copy it from wherever the tool writes it)."])))
    return out

def run(j):
    log = LOG / f"{j['job']}.log"
    args = ['codex', 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write']
    for r in j['refs']:
        args += ['-i', r]
    t = time.time()
    with open(log, 'w', encoding='utf-8') as fh:
        subprocess.run(args, input=j['prompt'], text=True, encoding='utf-8', cwd=GEN, stdout=fh, stderr=subprocess.STDOUT)
    ok = (GEN / f"{j['job']}.png").exists()
    return f"{j['job']:<22} {'OK' if ok else 'MISSING'} {time.time()-t:5.0f}s"

if __name__ == '__main__':
    pick = sys.argv[1:]
    todo = [j for j in jobs() if not pick or any(j['job'].startswith(x) for x in pick)]
    print(len(todo), 'jobs', flush=True)
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, todo):
            print(r, flush=True)
