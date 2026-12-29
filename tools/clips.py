"""Make the animated clips (the Whiteboard site's recorder, for Circuit Lab): the real Circuit Lab app, driven with a real mouse and keyboard, recorded
as it happens. A visible cursor shows where each tap and drag goes (see clips.js). Light and dark
versions, as animated WebP (plays like a GIF everywhere, far smaller and sharper).

  pip install playwright pillow
  python tools/clips.py [APP_URL or folder] [clip names...]      (default: the published app, every clip)

With a folder (the app's own, "../Circuit Lab app"), its files are recorded at the published address: a version not
published yet, with the real links and QR codes. Several of these can run at once, each with its own clip names.

Writes img/shots/<clip>-<light|dark>.webp for the tutorial steps (in place of the stills that
tools/shots.py makes) and img/hero-<light|dark>.webp for the home page. Uses the Chrome (or Edge)
installed on the computer.
Frames come from the browser's own screencast, so no video tools are needed.
"""
import base64
import os
import io
import json
import math
import mimetypes
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
APP = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('http') else 'https://citromoseper.github.io/Circuit-Lab/'
LOCAL = next((Path(a) for a in sys.argv[1:] if not a.startswith('http') and (Path(a) / 'index.html').is_file()), None)   # the app's folder
ONLY = set(a for a in sys.argv[1:] if not a.startswith('http') and not (LOCAL and Path(a) == LOCAL))
THEMES = [t for t in ('light', 'dark') if t in ONLY] or ['light', 'dark']   # "light" or "dark" among the names: only that one
ONLY -= {'light', 'dark'}
OUT = ROOT / 'img' / 'shots'
W, H = 1024, 640                 # the app's window while recording
FPS = 15
OUT_W = 960                      # width of the finished clip
QUALITY = 72


class Clip:
    """Drives the page in real time: everything happens at the speed a person would do it."""

    def __init__(self, page):
        self.page = page
        self.x, self.y = W * 0.62, H * 0.55

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def js(self, code):
        return self.page.evaluate(f'async () => {{ {code} }}')

    def pos(self, t, dx=0, dy=0, edge=None):
        """A point: (x, y) as given, or the centre of the element a selector names (or a point on its
        edge: 'left', 'top', ..., just inside it, where there is no button)."""
        if isinstance(t, (list, tuple)):
            return t[0] + dx, t[1] + dy
        return tuple(self.page.evaluate('''([t, dx, dy, edge]) => {
          const r = document.querySelector(t).getBoundingClientRect();
          const x = edge === 'left' ? r.left + 5 : edge === 'right' ? r.right - 5 : r.left + r.width / 2;
          const y = edge === 'top' ? r.top + 5 : edge === 'bottom' ? r.bottom - 5 : r.top + r.height / 2;
          return [x + dx, y + dy]; }''', [t, dx, dy, edge]))

    def el(self, expr, dx=0, dy=0):
        """The centre of the element a JavaScript expression gives."""
        return tuple(self.page.evaluate(f'() => CLIP.at({expr}, {dx}, {dy})'))

    def tool(self, name):
        self.tap(f'.tool[data-tool="{name}"]', 450, after=250)

    def part(self, ref, dx=0, dy=0):
        """The middle of a part on the screen (by name, or as type:n)."""
        return tuple(self.page.evaluate(f'() => CLIP.partAt({ref!r}, {dx}, {dy})'))

    def term(self, ref, k):
        """A part's terminal k on the screen."""
        return tuple(self.page.evaluate(f'() => CLIP.term({ref!r}, {k})'))

    def text(self, sel, text, dx=0, dy=0):
        """The middle of the element matching sel whose text is (or starts with) text."""
        return self.el(f'CLIP.text({sel!r}, {text!r})', dx, dy)

    def dbl(self, t, ms=450, dx=0, dy=0, after=500):
        self.move(t, ms, dx, dy)
        self.page.mouse.dblclick(self.x, self.y)
        self.wait(after)

    def menu(self, act=None):
        self.tap('#btn-menu', 450, after=350)
        if act:
            self.tap(f'[data-act="{act}"]', 500, after=600)

    def wheel(self, dx, dy):
        self.page.mouse.wheel(dx, dy)

    def _glide(self, x, y, ms):
        # Timed by the clock, not by steps, so a move takes `ms` however slow each step is.
        x0, y0, t0 = self.x, self.y, time.monotonic()
        while True:
            k = min(1, (time.monotonic() - t0) * 1000 / max(1, ms))
            e = k * k * (3 - 2 * k)                  # ease in and out
            self.page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e)
            if k >= 1:
                break
            self.page.wait_for_timeout(12)
        self.x, self.y = x, y

    def move(self, t, ms=500, dx=0, dy=0):
        self._glide(*self.pos(t, dx, dy), ms)

    def tap(self, t, ms=450, dx=0, dy=0, after=350):
        self.move(t, ms, dx, dy)
        self.page.mouse.down()
        self.wait(90)
        self.page.mouse.up()
        self.wait(after)

    def draw(self, pts, ms=900, hold=0, after=300):
        """Press at the first point, follow the line at an even speed, hold still for `hold` ms, lift."""
        self.move(pts[0], 380)
        self.page.mouse.down()
        lens = [0.0]
        for a, b in zip(pts, pts[1:]):
            lens.append(lens[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        total, j, t0 = lens[-1] or 1, 0, time.monotonic()
        while True:
            f = min(1, (time.monotonic() - t0) * 1000 / max(1, ms))
            d = total * f
            while j < len(pts) - 2 and lens[j + 1] < d:
                j += 1
            seg = (lens[j + 1] - lens[j]) or 1
            k = min(1, (d - lens[j]) / seg)
            x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * k
            y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * k
            self.page.mouse.move(x, y)
            if f >= 1:
                break
            self.page.wait_for_timeout(12)
        self.x, self.y = pts[-1]
        if hold:
            self.wait(hold)
        self.page.mouse.up()
        self.wait(after)

    def hover(self, pts, ms=1000):
        """Move along a path without pressing (a laser pointer, a hover)."""
        self.move(pts[0], 350)
        per = ms / max(1, len(pts) - 1)
        for q in pts[1:]:
            self._glide(q[0], q[1], per)

    def drag(self, a, b, ms=900, after=400):
        self.move(a, 450)
        self.page.mouse.down()
        self.wait(120)
        self._glide(*self.pos(b), ms)
        self.wait(120)
        self.page.mouse.up()
        self.wait(after)

    def type(self, text, delay=85):
        self.page.keyboard.type(text, delay=delay)

    def key(self, k):
        self.page.keyboard.press(k)


def wobbly_circle(cx, cy, r, turns=1.08, wob=0.06, seed=1.7):
    pts, n = [], 64
    for i in range(int(n * turns) + 1):
        a = -1.9 + i / n * math.tau
        k = 1 + wob * math.sin(a * 3 + seed) + 0.03 * math.sin(a * 7)
        pts.append((cx + math.cos(a) * r * k, cy + math.sin(a) * r * 0.92 * k))
    return pts


def wobbly_poly(corners, close=True, wob=4.0):
    pts, cs = [], corners + ([corners[0]] if close else [])
    for (x0, y0), (x1, y1) in zip(cs, cs[1:]):
        for i in range(12):
            k = i / 12
            pts.append((x0 + (x1 - x0) * k + math.sin(i * 1.3) * wob * 0.5, y0 + (y1 - y0) * k + math.cos(i * 1.7) * wob * 0.5))
    pts.append(cs[-1])
    return pts




# ---- The clips: in clip_scenes.py (the home page's too) ----------------------------------------
from clip_scenes import CLIPS


def from_folder(route):
    """Answer a request to the published app with the file in the app's folder."""
    path = unquote(urlsplit(route.request.url).path)[len(urlsplit(APP).path):] or 'index.html'
    f = (LOCAL / path).resolve()
    if not f.is_file() or LOCAL.resolve() not in f.parents:
        route.fulfill(status=404, body='')
        return
    kind = {'.js': 'text/javascript', '.wasm': 'application/wasm', '.webmanifest': 'application/manifest+json'}.get(f.suffix) or mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
    route.fulfill(body=f.read_bytes(), content_type='application/octet-stream' if f.suffix == '.gz' else kind)


def frames_to_webp(frames, path, tail_ms, quality=QUALITY, fps=FPS):
    """Screencast frames (timestamp, jpeg) -> an animated WebP at fps, the last frame held a little."""
    t0, t1 = frames[0][0], frames[-1][0]
    picks, j = [], 0
    for k in range(int((t1 - t0) * fps) + 1):
        t = t0 + k / fps
        while j + 1 < len(frames) and frames[j + 1][0] <= t:
            j += 1
        picks.append(j)
    imgs, durs, last = [], [], None
    for j in picks:                          # identical frames in a row become one longer frame
        if j == last:
            durs[-1] += 1000 // fps
            continue
        im = Image.open(io.BytesIO(base64.b64decode(frames[j][1]))).convert('RGB')
        if im.width != OUT_W:
            im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
        imgs.append(im); durs.append(1000 // fps); last = j
    durs[-1] += tail_ms
    imgs[0].save(path, 'WEBP', save_all=True, append_images=imgs[1:], duration=durs, loop=0, quality=quality, method=4)
    return len(imgs), path.stat().st_size


def strip(webp, dest, n=8):
    """n frames of a clip, evenly spaced, side by side (to look at it without playing it)."""
    im = Image.open(webp); k = im.n_frames; w, h = 480, 300
    out = Image.new('RGB', (w * 4, h * ((n + 3) // 4)), 'white')
    for i in range(n):
        im.seek(min(k - 1, round(i * (k - 1) / (n - 1)))); out.paste(im.convert('RGB').resize((w, h)), ((i % 4) * w, (i // 4) * h))
    dest.parent.mkdir(parents=True, exist_ok=True); out.save(dest)


def finish(frames, out, name, theme, quality, fps):
    n, size = frames_to_webp(frames, out, 300 if name == 'hero' else 900, quality, fps)
    if os.environ.get('SHEET'):
        strip(out, Path(os.environ['SHEET']) / f'{name}-{theme}.png')
    print(f'made {name} {theme}: {n} frames, {size // 1024} KB', flush=True)


def main():
    pool = ProcessPoolExecutor(int(os.environ.get('ENCODERS', 3)))
    OUT.mkdir(parents=True, exist_ok=True)
    helpers = (ROOT / 'tools' / 'shots.js').read_text(encoding='utf-8') + '\n' + (ROOT / 'tools' / 'clips.js').read_text(encoding='utf-8')
    with sync_playwright() as p:
        browser = None
        for ch in ('chrome', 'msedge', None):
            try:
                browser = p.chromium.launch(channel=ch) if ch else p.chromium.launch()
                break
            except Exception:
                pass
        for theme in THEMES:
            for name, act in CLIPS.items():
                if ONLY and name not in ONLY:
                    continue
                ctx = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1, color_scheme=theme, service_workers='block')
                settings = {'theme': theme, 'lang': 'en', 'gridStyle': 'dots', 'canvas': 'theme', 'scope': False, 'asked': True}
                ctx.add_init_script(f"try {{ localStorage.setItem('circuitlab.settings', {json.dumps(json.dumps(settings))}); }} catch (e) {{}}")
                if LOCAL:
                    ctx.route(APP + '**', from_folder)
                page = ctx.new_page()
                for attempt in range(3):                # (a local server sometimes stalls a load: try again)
                    try:
                        page.goto(APP)
                        page.wait_for_function('window.app && window.app.editor', timeout=20000)
                        break
                    except Exception:
                        if attempt == 2: raise
                page.wait_for_timeout(1500)
                page.add_script_tag(content=helpers)
                c = Clip(page)
                setup = getattr(act, 'setup', None)
                try:
                    if setup:
                        c.js(setup)
                        page.wait_for_timeout(500)
                except Exception as e:
                    print('SETUP FAILED', name, theme, str(e).splitlines()[0]); ctx.close(); continue
                c.x, c.y = act.start or (c.x, c.y)
                page.mouse.move(c.x, c.y)
                frames, cdp = [], ctx.new_cdp_session(page)

                def on_frame(f, cdp=cdp, frames=frames):
                    frames.append((f['metadata']['timestamp'], f['data']))
                    try:
                        cdp.send('Page.screencastFrameAck', {'sessionId': f['sessionId']})
                    except Exception:
                        pass                            # (the page closed with a frame on its way)
                cdp.on('Page.screencastFrame', on_frame)
                cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'everyNthFrame': 1})
                page.wait_for_timeout(200)
                try:
                    act(c)
                except Exception as e:
                    print('FAILED', name, theme, str(e).splitlines()[0]); cdp.send('Page.stopScreencast'); ctx.close(); continue
                page.wait_for_timeout(150)
                cdp.send('Page.stopScreencast')
                out = (ROOT / 'img' / f'hero-{theme}.webp') if name == 'hero' else OUT / f'{name}-{theme}.webp'
                ctx.close()
                pool.submit(finish, list(frames), out, name, theme, act.quality or QUALITY, act.fps or FPS)       # (written by another process, while the next clip is recorded)
        browser.close()
    pool.shutdown()


if __name__ == '__main__':
    main()
