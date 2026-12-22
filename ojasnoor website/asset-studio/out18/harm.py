"""Codex 'harmonise' pass: comp/<job>.png (real bottle pasted in) -> harm/<job>.png (one seamless photo, product unchanged)."""
import sys, pathlib, subprocess, time, concurrent.futures as cf
H = pathlib.Path(__file__).resolve().parent; REF = H.parent / 'reference'
OUT = H / 'harm'; OUT.mkdir(exist_ok=True); LOG = H / 'logs'; LOG.mkdir(exist_ok=True)
def prompt(job):
    p = job.split('-')[0]
    col = ('soft pearl white (a clean near-white with a faint pink-pearl sheen)' if p == 'aura' else 'matte powder blue')
    return (f"Use your image generation tool to EDIT the first attached image (do not start from scratch). It is a composite: the OjasNoor bottle is a real "
            f"product photo pasted into the scene. Re-render it as ONE seamless, ultra-photorealistic photograph: relight the bottle so it takes the scene's own "
            f"light and colour temperature, give it a correct soft contact shadow and ambient occlusion where it touches the surface, and remove any ghost edge, "
            f"halo or leftover second bottle behind it (fill those areas with the background/props that belong there). The bottle is {col}. Any loose cap lying in the scene is the same colour with a flat top printed with the real emblem: a dark maroon circle enclosing a single leaf (never a lotus or other symbol). If hands or fingers touch the bottle, keep them natural and on top of it, exactly where they are. "
            f"KEEP THE BOTTLE EXACTLY: same position, size, proportions, cap/pump shape, colour and every letter of its label (compare with the second attached "
            f"real product photo). Do not move, resize or restyle anything else; keep the composition and framing identical. No text added, no border. "
            f"Output the same size as the input (portrait 1024x1536). Save the final image into the current directory as {job}.png (copy it from wherever the tool writes it).")
def run(job):
    p = job.split('-')[0]; st = 'open' if any(k in job for k in ['open', 'texture', 'lifestyle', 'callout', 'hand', 'apply']) else 'capped'
    ref = REF / (f'bottle-studio-{p}.jpg' if st == 'capped' else f'bottle-sheet-{p}.jpg')
    args = ['codex', 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write', '-i', str(H / 'comp' / f'{job}.png'), '-i', str(ref)]
    t = time.time()
    with open(LOG / f'{job}.log', 'w', encoding='utf-8') as fh:
        subprocess.run(args, input=prompt(job), text=True, encoding='utf-8', cwd=OUT, stdout=fh, stderr=subprocess.STDOUT)
    return f"{job:<28} {'OK' if (OUT / f'{job}.png').exists() else 'MISSING'} {time.time()-t:4.0f}s"
if __name__ == '__main__':
    todo = [j for j in sys.argv[1:] if not (OUT / f'{j}.png').exists()]
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, todo): print(r, flush=True)
