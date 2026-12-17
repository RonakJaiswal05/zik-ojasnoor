"""Place the approved 14-Dec assets into the live theme templates (already pulled).
Run from ojasnoor-theme/:  python -I ../asset-studio/apply_to_theme.py ../manifest-ojn26-1412.json
"""
import json, re, sys, copy

man = json.load(open(sys.argv[1], encoding='utf-8'))
URL = {}
for k, v in man.items():
    URL[v['file'].rsplit('.', 1)[0]] = v['url']           # key: file stem, e.g. ojn26-pb-01-home-wide

def u(stem):
    if stem not in URL: raise SystemExit('missing upload: ' + stem)
    return URL[stem]

def pick(stem):                                            # image_picker value for a Files image
    return 'shopify://shop_images/' + u(stem).split('?')[0].rsplit('/', 1)[1]

def load(p):
    raw = open(p, encoding='utf-8').read()
    m = re.match(r'^(/\*.*?\*/\s*)', raw, re.S); h = m.group(1) if m else ''
    return h, json.loads(raw[len(h):])

def save(p, h, d):
    open(p, 'w', encoding='utf-8').write(h + json.dumps(d, indent=2, ensure_ascii=False))

changed = []
def setv(d, path, val, p):
    cur = d
    for k in path[:-1]:
        cur = cur[k]
    old = cur.get(path[-1])
    cur[path[-1]] = val
    changed.append(f'{p} {"/".join(path)}: {str(old)[:50]} -> {str(val)[:60]}')

def pb(stem_wide, stem_tall):
    return {'image': pick(stem_wide), 'image_mobile': pick(stem_tall)}

PB = {
 'templates/index.json':            {'page_break_1': ('01-home', None)},
 'templates/page.ingredients.json': {'page_break_1': ('04-aura-saffron', '03-ingredients')},
 'templates/page.ritual.json':      {'page_break_1': ('02-ritual', None)},
 'templates/page.shop.json':        {'page_break_1': ('05-aura-texture', None)},
 'templates/page.story.json':       {'page_break_1': ('04-aura-saffron', None), 'page_break_2': ('06-story-courtyard', None)},
 'templates/product.aura.json':     {'page_break_1': ('04-aura-saffron', '05-aura-texture')},
 'templates/product.bloom.json':    {'page_break_1': ('03-ingredients', None)},
}
for p, secs in PB.items():
    h, d = load(p)
    for sec, (a, b) in secs.items():
        s = d['sections'][sec]['settings']
        for k, v in pb(f'ojn26-pb-{a}-wide', f'ojn26-pb-{a}-tall').items(): setv(d, ['sections', sec, 'settings', k], v, p)
        if b:
            setv(d, ['sections', sec, 'settings', 'image_2'], pick(f'ojn26-pb-{b}-wide'), p)
            setv(d, ['sections', sec, 'settings', 'image_2_mobile'], pick(f'ojn26-pb-{b}-tall'), p)
    save(p, h, d)

# ---- home page ----
p = 'templates/index.json'; h, d = load(p); S = d['sections']
for i, prod in ((1, 'aura'), (2, 'bloom')):
    b = S['showcase']['blocks'][f'product-{i}']['settings']
    setv(d, ['sections', 'showcase', 'blocks', f'product-{i}', 'settings', 'image_desktop'], u(f'ojn26-showcase-{prod}-desktop'), p)
    setv(d, ['sections', 'showcase', 'blocks', f'product-{i}', 'settings', 'image_mobile'], u(f'ojn26-showcase-{prod}-mobile'), p)
for sec, prod in (('banner_5', 'aura'), ('banner_6', 'bloom')):
    if sec in S:
        setv(d, ['sections', sec, 'settings', 'image'], u(f'ojn26-showcase-{prod}-desktop'), p)
        setv(d, ['sections', sec, 'settings', 'image_mobile'], u(f'ojn26-showcase-{prod}-mobile'), p)
for item, prod in (('item-1', 'aura'), ('item-2', 'bloom')):
    if item in S.get('ritual', {}).get('blocks', {}):
        setv(d, ['sections', 'ritual', 'blocks', item, 'settings', 'image_url'], u(f'ojn26-card-{prod}-card'), p)
if 'aura' in S.get('results', {}).get('blocks', {}):
    setv(d, ['sections', 'results', 'blocks', 'aura', 'settings', 'image_url'], u('ojn26-card-aura-card'), p)
bs = S.get('banner_split', {}).get('blocks', {}).get('slide_1')
if bs:
    setv(d, ['sections', 'banner_split', 'blocks', 'slide_1', 'settings', 'tile1_url'], u('ojn26-card-aura-card'), p)
    setv(d, ['sections', 'banner_split', 'blocks', 'slide_1', 'settings', 'tile2_url'], u('ojn26-card-bloom-card'), p)
for sl, prod in (('slide_1', 'aura'), ('slide_2', 'bloom')):
    if sl in S.get('banner_product', {}).get('blocks', {}):
        setv(d, ['sections', 'banner_product', 'blocks', sl, 'settings', 'image'], u(f'ojn26-card-{prod}-card-stage'), p)
# copy: new label descriptors, no "gel"
def rep(sec, blk, key, old, new):
    st = S[sec]['blocks'][blk]['settings']
    if isinstance(st.get(key), str) and old in st[key]:
        setv(d, ['sections', sec, 'blocks', blk, 'settings', key], st[key].replace(old, new), p)
for blk in S['showcase']['blocks']:
    for key, val in list(S['showcase']['blocks'][blk]['settings'].items()):
        if isinstance(val, str):
            rep('showcase', blk, key, 'The brightening serum', 'The firming radiance serum')
            rep('showcase', blk, key, 'The overnight repair gel', 'The tone perfecting serum')
            rep('showcase', blk, key, 'A cooling night gel', 'A cooling night serum')
save(p, h, d)

# ---- product pages: gallery, A+, pairs, copy ----
GAL = ['1-front', '2-dark', '3-props', '4-texture']
AP = {'aura': ['aura-1-ritual', 'aura-2-why', 'aura-3-ingredients', 'aura-4-howto', 'aura-5-texture', 'combo-day-warm'],
      'bloom': ['bloom-1-ritual', 'bloom-2-why', 'bloom-3-ingredients', 'bloom-4-howto', 'bloom-5-texture', 'combo-night']}
DESC = {'aura': ('Brightening serum', 'Firming Radiance Serum'), 'bloom': ('Night repair', 'Tone Perfecting Serum')}
for prod, other in (('aura', 'bloom'), ('bloom', 'aura')):
    for p in (f'templates/product.{prod}.json', f'templates/page.pdp-{prod}.json'):
        h, d = load(p); S = d['sections']; M = S['main']
        img_ids = [b for b in M['block_order'] if M['blocks'][b]['type'] == 'image']
        while len(img_ids) < 4:                                   # add a 4th gallery slot after the last image
            nid = f'img-{len(img_ids)+1}'
            M['blocks'][nid] = {'type': 'image', 'settings': {}}
            M['block_order'].insert(M['block_order'].index(img_ids[-1]) + 1, nid); img_ids.append(nid)
        for bid, g in zip(img_ids, GAL):
            setv(d, ['sections', 'main', 'blocks', bid, 'settings', 'image_url'], u(f'ojn26-gallery-{prod}-{g}'), p)
            M['blocks'][bid]['settings']['image_asset'] = ''
        # eyebrow descriptor on the buy column
        for key, val in M.get('settings', {}).items():
            if isinstance(val, str) and val.strip() == DESC[prod][0]:
                setv(d, ['sections', 'main', 'settings', key], DESC[prod][1], p)
        # A+ section, right after the how-to clips
        blocks = {f'm{i+1}': {'type': 'module', 'settings': {'image_url': u(f'ojn26-aplus-{n}'), 'alt': ''}} for i, n in enumerate(AP[prod])}
        S['aplus'] = {'type': 'pdp-aplus', 'blocks': blocks, 'block_order': list(blocks),
                      'settings': {'eyebrow': 'The what, why & how', 'heading': 'Inside every <em>drop</em>.',
                                   'background': 'var(--ivory, #fbf8f4)'}}
        if 'aplus' not in d['order']:
            at = d['order'].index('howto') + 1 if 'howto' in d['order'] else 1
            d['order'].insert(at, 'aplus')
        changed.append(f'{p} aplus: {len(blocks)} modules')
        # pair card -> new card of the other product
        if 'pairs' in S and 'item-1' in S['pairs']['blocks']:
            setv(d, ['sections', 'pairs', 'blocks', 'item-1', 'settings', 'image_url'], u(f'ojn26-card-{other}-card'), p)
        # "gel" -> serum in the heritage note
        for sec in S.values():
            for blk in list(sec.get('blocks', {}).values()) + [sec]:
                for key, val in blk.get('settings', {}).items():
                    if isinstance(val, str) and 'A gel rather than a balm' in val:
                        blk['settings'][key] = val.replace('A gel rather than a balm', 'A serum rather than a balm')
                        changed.append(f'{p} gel->serum in {key}')
        assert len(d['order']) <= 25, p
        save(p, h, d)

print('\n'.join(changed)); print(len(changed), 'changes')
