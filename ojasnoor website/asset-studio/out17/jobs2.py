"""17-Dec round 2: 11 options per product + new home showcase banners.
Bottle accuracy first: every job gets the real-bottle reference sheet.
Serum: pale warm beige creamy lotion (client video, reference/video-1217).
Models: Ritu M R holds Timeless Aura, Shilpa A holds Midnight Bloom.
python jobs2.py [prefix ...]   -> gen2/<job>.png
"""
import sys, pathlib, subprocess, time, concurrent.futures as cf

H = pathlib.Path(__file__).resolve().parent
REF = H.parent / 'reference'
OUT = H / 'gen2'; OUT.mkdir(exist_ok=True)
LOG = H / 'logs2'; LOG.mkdir(exist_ok=True)
SERUM_REF = str(REF / 'video-1217' / 'hi-15.png')

P = {
 'aura': dict(
   name='Timeless Aura', colour='soft pearl ivory (a very light, slightly warm off-white with a faint pearlescent sheen, approx #EEE7E1)',
   l1='TIMELESS AURA', l2='Firming Radiance Serum', l3='Aloesin-Peptide', l4='Aloesin-Peptide — Sérum Fermeté & Éclat',
   sheet=str(REF / 'bottle-sheet-aura.jpg'), studio=str(REF / 'bottle-studio-aura.jpg'),
   model=str(REF / 'models' / 'ritu-mr-compcard.png'), mname='Ritu (the woman in the comp card: long dark wavy-curly hair, oval face, defined brows)',
   bg='a seamless warm blush-ivory gradient (#F5EDE6 to #EADBCF)', mood='soft golden morning sunlight',
   ingr=['saffron threads (kumkuma)', 'fresh turmeric root (haridra), one piece cut open', 'fresh centella / mandukaparni leaves', 'a split aloe vera leaf', 'dried shatavari roots'],
   hero_ingr='a small brass spoon of deep red saffron threads',
   set='a sunlit travertine bathroom ledge with soft morning window light and leaf shadows',
   home_bg='deep warm near-black studio with a soft golden rim light from the right, a shallow dark water surface with gentle reflections, fresh centella leaves, aloe and a few saffron threads beside the bottle'),
 'bloom': dict(
   name='Midnight Bloom', colour='matte powder blue (a soft dusty pale blue, approx #AFC6D2)',
   l1='MIDNIGHT BLOOM', l2='Tone Perfecting Serum', l3='Eladi-SpringSnow-TXA', l4='ELadi Sérum Correcteur de Teint au TXA',
   sheet=str(REF / 'bottle-sheet-bloom.jpg'), studio=str(REF / 'bottle-studio-bloom.jpg'),
   model=str(REF / 'models' / 'shilpa-a-compcard.png'), mname='Shilpa (the woman in the comp card: deep brown skin, straight dark shoulder-length hair, high cheekbones)',
   bg='a seamless cool misty-blue gradient (#E4EDF3 to #CBDCE8)', mood='cool blue moonlit evening light',
   ingr=['white edelweiss flowers', 'dried shatavari roots', 'fresh centella leaves', 'holy basil (tulsi) sprigs', 'a split aloe vera leaf'],
   hero_ingr='fresh white edelweiss flowers resting on cool grey stone',
   set='a calm bedside table at night with linen, a small brass bowl and soft moonlight through sheer curtains',
   home_bg='deep midnight-blue studio, a full moon glowing softly in the upper background, a shallow dark water surface with gentle ripples and reflections, white edelweiss and small violet flowers beside the bottle'),
}

def bottle(p, state):
    d = P[p]
    s = (f"THE PRODUCT MUST BE AN EXACT REPLICA of the real OjasNoor {d['name']} bottle in the attached reference sheet - same proportions, "
         f"finish, colours and label. Bottle facts: a {d['colour']} plastic bottle about 10.5 cm tall and 4.5 cm wide; a straight-sided "
         f"cylinder with a deep, softly rounded 'pill' base (no shoulder, no neck). The BODY IS SHORT AND WIDE - body height only about 1.3x its "
         f"width - NEVER a tall slim cylinder or a tall pump bottle. Match the attached approved render exactly (same proportions, same label layout). ")
    if state == 'capped':
        s += ("CLOSED: a tall flat-topped cylindrical cap of exactly the same colour and the same diameter as the body sits flush on top, "
              "making up about 44% of the total height, with only a thin seam line between cap and body. ")
    else:
        s += ("OPEN (cap removed): the body ends in a short flat top from which rises the same-colour airless pump exactly as in the "
              "reference: a wide round collar, then a narrower round pump head with a small square nozzle pointing sideways. The removed "
              "cap (same colour, flat top printed with a dark maroon circular leaf emblem) stands or lies beside the bottle. ")
    s += (f"LABEL, printed directly on the body in dark maroon (#4A1C22), centred, in this exact order and nothing else: "
          f"(1) ON ONE SINGLE LINE: a small 'oja' mark immediately followed by '{d['l1']}' in bold upright serif capitals (never stacked on two lines); (2) '{d['l2']}' in a bold upright sans-serif, smaller (never italic); "
          f"(3) generous space, then the large thin elegant 'OjasNoor' wordmark; (4) the Devanagari 'ओजस · नूर' under it; "
          f"(5) small '{d['l3']}'; (6) a very faint light-ink line '{d['l4']}'. Spell every word exactly; keep the label flat and "
          f"undistorted, following the bottle's curve. The bottle keeps its true size relative to hands, faces and props.")
    return s

SERUM = ("The serum is an opaque, smooth, creamy lotion in a PALE WARM BEIGE colour - like café au lait or a light nude foundation "
         "(approx #EAD5B4), matching the attached serum photo - thick enough to hold a soft rounded drop, with a satin sheen. "
         "Never pure white, never golden-yellow, never clear or gel-like.")
RULES = ("Ultra-photorealistic premium skincare campaign photography (medium-format camera, 100 mm lens, soft diffused key light, "
         "realistic contact shadows, crisp focus on the label), quality of d'you, Mauli and Ranavat campaigns. No added text, logos or "
         "watermarks. No border, no frame, no neon, no glowing outline. Do not add water droplets on the bottle.")

def size(kind):
    return {'p': "Output one portrait image, 2:3 (1024x1536).", 'l': "Output one LANDSCAPE image, 3:2 (1536x1024)."}[kind]

def J(p, key, comp, refs, kind='p', serum=True):
    pr = ["Use your image generation tool to create one new image.", comp, SERUM if serum else '', RULES, size(kind),
          f"Save the final image into the current directory as {p}-{key}.png (copy it from wherever the tool writes it)."]
    return dict(job=f'{p}-{key}', refs=refs, prompt=' '.join(x for x in pr if x))

def jobs():
    out = []
    for p, d in P.items():
        base = [d['sheet'], d['studio'], str(OUT / f'{p}-p01-hero.png')]
        ser = base + [SERUM_REF]
        mdl = [d['model']] + base
        I = d['ingr']
        out += [
         J(p, 'p01-hero', f"Hero packshot: {bottle(p,'capped')} One bottle, centred, front-facing, camera at eye level. LARGE and close: it fills 76% of the image height (cap top 13% from the top edge). Background: {d['bg']}, nothing else in frame.", base, serum=False),
         J(p, 'p02-open', f"'In action' shot: {bottle(p,'open')} The bottle fills 70% of the image height, slightly left of centre, camera 8 degrees above. One soft bead of the serum sits on the pump nozzle. The cap stands beside the bottle base with its emblem towards camera. Background: {d['bg']}.", ser),
         J(p, 'p03-model', f"Close beauty portrait of {d['mname']} from the first attached image - keep her real face, features, hair texture and natural skin tone exactly (no skin lightening, no face change). No makeup at all: bare natural skin with real texture and a soft healthy glow. Her face fills 62% of the image height, three-quarter view, gentle expression. She holds {bottle(p,'capped')} up beside her cheek with relaxed fingers, label facing camera; true scale: the bottle is about half the height of her face. Plain studio background in {d['bg']}, {d['mood']}.", mdl, serum=False),
         J(p, 'p04-model-apply', f"Beauty close-up of {d['mname']} from the first attached image - keep her real face, features, hair and natural skin tone exactly; no makeup, bare natural skin. Eyes softly closed, she gently presses a small dab of the serum onto her cheekbone with two fingertips. In the lower right foreground {bottle(p,'open')} stands on a surface, in sharp focus, about 32% of the image height. Background {d['bg']}, {d['mood']}.", mdl + [SERUM_REF]),
         J(p, 'p05-ingredients', f"Ingredient story still-life for a headline: {bottle(p,'capped')} The bottle stands in the RIGHT half, 58% of the image height. Real {I[0]}, {I[1]} and {I[2]} are arranged as crisp macro still-life around and overlapping its base, with one small swirl of the serum. The upper-left 45% x 35% is calm empty background. Background: {d['bg']}.", ser),
         J(p, 'p06-hero-ingredient', f"Editorial macro: {bottle(p,'capped')} standing just right of centre, 62% of the image height, on a textured natural surface, with {d['hero_ingr']} in the foreground, shallow depth of field, rich tactile detail. Background: {d['bg']}, {d['mood']}.", base, serum=False),
         J(p, 'p07-texture', f"Texture macro: {bottle(p,'open')} stands on the right, 55% of the image height. In the left foreground a generous swirl and a rounded drop of the serum show its thick creamy body and satin sheen, in crisp macro focus. Background: {d['bg']}.", ser),
         J(p, 'p08-lifestyle', f"Lifestyle set photograph: {bottle(p,'open')} is the clear hero, standing left of centre and filling 60% of the image height, on {d['set']}. Beside it a small brass bowl holding the serum and {I[0]}. Natural soft shadows, calm and luxurious.", ser),
         J(p, 'p09-callout', f"Clean centred hero for a labelled ingredient diagram: {bottle(p,'open')} stands in the exact centre, 56% of the image height. Four small real ingredients sit at the four corners with lots of clear space between them and the bottle for text labels: top-left {I[0]}, top-right {I[1]}, bottom-left {I[2]}, bottom-right {I[3]}. Background: {d['bg']}.", base, serum=False),
         J(p, 'p10-hand', f"How-to-use close-up: a woman's hand with natural Indian skin tone and short bare nails presses the pump of {bottle(p,'open')} dispensing a bead of the serum onto the fingertips of her other hand. The bottle fills 55% of the image height and is true scale to the hand (about palm length). Background: {d['bg']}, {d['mood']}.", ser),
         J(p, 'p11-flatlay', f"Top-down flat lay: {bottle(p,'capped')} lies diagonally in the centre, 55% of the frame length, label readable. Around it, neatly spaced, the five real ingredients: {', '.join(I)}, plus one small swirl of the serum. Smooth surface in the colour of {d['bg']}. Even soft daylight.", ser),
         # home page showcase (copy sits on the right / bottom, over dark space)
         J(p, 'home-desk', f"Wide luxury campaign banner: {bottle(p,'capped')} stands in the LEFT third of the frame, LARGE: it fills 70% of the image height, colour soft pearl ivory like the approved render (NOT champagne or gold), the cap exactly 44% of the bottle height as in the reference, centred at about 24% of the width. Setting: {d['home_bg']}. The right 55% of the image is calm, dark, softly lit empty space for text. No frame, no rectangle, no outline, no light box.", base, 'l', serum=False),
         J(p, 'home-mob', f"Tall luxury campaign banner: {bottle(p,'capped')} stands centred in the UPPER part of the frame, filling 48% of the image height, its base at 62% from the top. Setting: {d['home_bg']}. The bottom 32% of the image is calm dark empty space for text. No frame, no rectangle, no outline, no light box.", base, serum=False),
        ]
    return out

def run(j):
    log = LOG / f"{j['job']}.log"; t = time.time()
    args = ['codex', 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write']
    for r in j['refs']:
        args += ['-i', r]
    with open(log, 'w', encoding='utf-8') as fh:
        subprocess.run(args, input=j['prompt'], text=True, encoding='utf-8', cwd=OUT, stdout=fh, stderr=subprocess.STDOUT)
    ok = (OUT / f"{j['job']}.png").exists()
    return f"{j['job']:<26} {'OK' if ok else 'MISSING'} {time.time()-t:5.0f}s"

if __name__ == '__main__':
    pick = sys.argv[1:]
    todo = [j for j in jobs() if (not pick or any(j['job'].startswith(x) for x in pick)) and not (OUT / f"{j['job']}.png").exists()]
    print(len(todo), 'jobs', flush=True)
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, todo):
            print(r, flush=True)
