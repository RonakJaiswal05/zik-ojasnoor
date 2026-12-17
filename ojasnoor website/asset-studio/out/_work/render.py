# Render an HTML file to PNG with headless Chrome (exact pixel size, DPR 1). Fonts come from the
# site's Google Fonts link; virtual-time budget lets them load before capture.
import subprocess, sys, os
CHROME = r'C:/Program Files/Google/Chrome/Application/chrome.exe'
def render(html_path, png_path, w, h, budget=15000):
    url = 'file:///' + os.path.abspath(html_path).replace('\\', '/')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
           '--default-background-color=00000000', '--allow-file-access-from-files',
           '--window-size=%d,%d' % (w, h), '--virtual-time-budget=%d' % budget,
           '--screenshot=' + os.path.abspath(png_path), url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not os.path.exists(png_path): raise RuntimeError(r.stderr[-2000:])
    return png_path
if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
