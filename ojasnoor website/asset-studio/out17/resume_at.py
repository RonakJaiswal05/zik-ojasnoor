"""Waits until 22:28 local time (after the Codex usage reset), then runs jobs2.py for every missing image.
Log: logs2/_resume.log.  Stop with: Stop-Process -Id <pid in logs2/_resume.pid>"""
import datetime, time, subprocess, pathlib, os, sys
H = pathlib.Path(__file__).resolve().parent
(H / 'logs2' / '_resume.pid').write_text(str(os.getpid()))
target = datetime.datetime.now().replace(hour=22, minute=28, second=0, microsecond=0)
log = open(H / 'logs2' / '_resume.log', 'a', encoding='utf-8')
log.write(f'{datetime.datetime.now():%H:%M} waiting until {target:%H:%M}\n'); log.flush()
while datetime.datetime.now() < target:
    time.sleep(30)
for attempt in range(3):
    log.write(f'{datetime.datetime.now():%H:%M} run {attempt+1}\n'); log.flush()
    subprocess.run([sys.executable, str(H / 'jobs2.py')], cwd=H, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    missing = [j for j in __import__('jobs2').jobs() if not (H / 'gen2' / f"{j['job']}.png").exists()]
    log.write(f'{datetime.datetime.now():%H:%M} missing after run: {len(missing)}\n'); log.flush()
    if not missing: break
    time.sleep(600)
log.write('done\n'); log.close()
