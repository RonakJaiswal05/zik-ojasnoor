import json, sys, re
# usage: patch.py file mapping.json  (mapping: {old_substring_filename: new_url})
f, mp = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
txt = open(f, encoding='utf-8').read()
m = re.match(r'\s*/\*.*?\*/\s*', txt, re.S); head = m.group(0) if m else ''
data = json.loads(txt[len(head):]); n = 0
def walk(o):
    global n
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list): return [walk(v) for v in o]
    if isinstance(o, str):
        for k, v in mp.items():
            pat = re.compile(r'https://cdn\.shopify\.com/[^"\s\'<>]*?' + re.escape(k) + r'(\?v=\d+)?')
            o, c = pat.subn(v, o); n += c
    return o
data = walk(data)
open(f, 'w', encoding='utf-8', newline='\n').write(head + json.dumps(data, indent=2, ensure_ascii=False) + '\n')
print(f, 'replaced', n)
