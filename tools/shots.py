"""Make the site's pictures: the real Circuit Lab app, each scene set up with its own circuits and
windows, with red circles and arrows drawn over what to tap. Light and dark versions.

  pip install playwright pillow
  python tools/shots.py [APP_URL] [scene ...]      (default: the published app, every scene)

Writes img/shots/<scene>-<light|dark>.webp, and img/hero-<light|dark>.webp for the home page.
Uses the Chrome (or Edge) installed on the computer. Nothing is sent anywhere: Nova's scenes show
its panel without asking it anything, so no AI key is needed.
"""
import io
import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
APP = sys.argv[1] if len(sys.argv) > 1 else 'https://citromoseper.github.io/Circuit-Lab/'
OUT = ROOT / 'img' / 'shots'
W, H, SCALE = 1024, 640, 1.5
import os
THEMES = tuple(t for t in os.environ.get('SHOTS_THEMES', '').split(',') if t)   # (only some themes: SHOTS_THEMES=dark)

SCENES = {
    # ---- The home page
    'hero': r'''
  await H.example('Astable multivibrator', { scope: true });
  H.A().settings.inspector = false; H.A().settings.scopeH = 200; H.A().applyPanels(); await H.sleep(2600);
  H.A().editor.fit(false); H.zoom(1.62); { const ed = H.A().editor; ed.animateTo(ed.scale, ed.ox, ed.oy + 14, false); } await H.sleep(500);
''',
    # ---- Getting started
    'start-examples': r'''
  await H.menu('examples'); await H.sleep(500);
  const t = H.byText('#ex-grid .g-name', 'Voltage divider').parentElement;
  H.ring(t, 6, 1);
  const r = H.rect(t);
  H.arrow([r.x + r.w + 150, r.y + r.h + 60], t, -0.25);
''',
    'start-parts': r'''
  await H.example('Voltage divider');
  H.ring('#parts', 8, 2);
  const r = H.rect('#parts');
  H.arrow([r.x + 120, r.y - 170], '#parts', 0.25);
''',
    'start-wire': r'''
  await H.example('Voltage divider');
  H.$('.tool[data-tool="wire"]').click(); await H.sleep(200);
  H.ring('.tool[data-tool="wire"]', 9, 3);
  const p = H.centre('.tool[data-tool="wire"]');
  H.arrow([p[0] + 120, p[1] - 170], '.tool[data-tool="wire"]', -0.22);
''',
    'start-run': r'''
  await H.example('RC charge & discharge');
  H.ring('#btn-run', 9, 4);
  const p = H.centre('#btn-run');
  H.arrow([p[0] - 180, p[1] + 150], '#btn-run', -0.25);
''',
    # ---- Values and readouts
    'val-edit': r'''
  await H.example('Voltage divider');
  await H.select('resistor:2');
  H.ring('#inspector', 10, 5);
  const r = H.rect('#inspector');
  H.arrow([r.x + r.w + 200, r.y + r.h + 40], '#inspector', 0.25);
''',
    'val-bar': r'''
  await H.example('Astable multivibrator');
  await H.select('npn:1');
  H.ring('#sel-bar', 8, 6);
  const r = H.rect('#sel-bar');
  H.arrow([r.x + r.w / 2 + 40, r.y + r.h + 170], '#sel-bar', 0.25);
''',
    # ---- The oscilloscope and analyses
    'sc-open': r'''
  await H.example('Astable multivibrator', { scope: true });
  await H.sleep(2200);
  H.ring('#btn-scope', 9, 7);
  const p = H.centre('#btn-scope');
  H.arrow([p[0] + 150, p[1] + 170], '#btn-scope', 0.25);
''',
    'sc-probe': r'''
  await H.example('Voltage divider', { scope: true });
  await H.select('resistor:2'); await H.sleep(300);
  const b = [...document.querySelectorAll('#inspector .sel-btn')].find((x) => /Scope V/.test(x.title + x.getAttribute('aria-label') + x.textContent));
  H.ring(b, 8, 8);
  const r = H.rect(b);
  H.arrow([r.x + r.w + 200, r.y - 60], b, -0.25);
''',
    'sc-mode': r'''
  await H.example('Inverting amplifier');
  H.$('#btn-mode').click(); await H.sleep(400);
  H.ring('#mode-menu', 8, 9);
  const r = H.rect('#mode-menu');
  H.arrow([r.x + r.w + 170, r.y + r.h + 50], '#mode-menu', 0.25);
''',
    # ---- Your own parts
    'pt-more': r'''
  await H.example('Half adder');
  const d = H.$('#parts'); d.scrollLeft = d.scrollWidth; await H.sleep(300);
  const m = H.$('#parts .part.more');
  H.ring(m, 9, 10);
  const p = H.centre(m);
  H.arrow([p[0] - 200, p[1] - 160], m, 0.25);
''',
    'pt-browser': r'''
  await H.example('Half adder');
  H.A().openPartsBrowser(); await H.sleep(900);
  const keep = H.byText('#gallery button', 'Keep it in this browser'); if (keep) { keep.click(); await H.sleep(1200); }
''',
    'pt-editor': r'''
  await H.example('Half adder');
  H.A().newPart(); await H.sleep(900);
  H.ring('#pe-ai', 8, 11);
  const p = H.centre('#pe-ai');
  H.arrow([p[0] - 60, p[1] + 170], '#pe-ai', 0.25);
''',
    'pt-try': r'''
  await H.example('Half adder');
  H.A().newPart(); H.A().segs.peright('try'); await H.sleep(2500);
''',
    # ---- Nova
    'nv-key': r'''
  await H.example('Astable multivibrator');
  H.A().openSettings(); await H.sleep(500);
  H.$('#ai-group').scrollIntoView({ block: 'center' }); await H.sleep(400);
  H.ring('#ai-group', 8, 12);
''',
    'nv-open': r'''
  await H.example('Astable multivibrator');
  H.A().openNova(); await H.sleep(700); H.A().editor.fit(false); await H.sleep(400);
  H.ring('#nova', 6, 13);
''',
    'nv-ask': r'''
  await H.example('Astable multivibrator');
  await H.select('capacitor:1');
  H.ring('#sel-ai', 9, 1);
  const p = H.centre('#sel-ai');
  H.arrow([p[0] + 60, p[1] + 190], '#sel-ai', -0.25);
''',
    # ---- Saving and sharing
    'sv-menu': r'''
  await H.example('Astable multivibrator');
  await H.menu();
  H.ring('#mi-save-gallery', 6, 2);
  const r = H.rect('#mi-save-gallery');
  H.arrow([r.x + r.w + 190, r.y + 60], '#mi-save-gallery', 0.22);
''',
    'sv-export': r'''
  await H.example('Astable multivibrator');
  H.A().openExport(); await H.sleep(700);
  H.ring('#btn-export', 6, 3);
''',
    'sv-share': r'''
  await H.example('Astable multivibrator');
  await H.menu('share'); await H.sleep(900);
  const l = H.$('#share-link'); l.value = l.value.replace(/^https?:\/\/[^/]+\//, 'https://citromoseper.github.io/Circuit-Lab/');
  H.ring('#share-copy', 6, 4);
''',
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    helpers = (ROOT / 'tools' / 'shots.js').read_text(encoding='utf-8')
    only = set(sys.argv[2:])
    with sync_playwright() as p:
        browser = None
        for ch in ('chrome', 'msedge', None):
            try:
                browser = p.chromium.launch(channel=ch) if ch else p.chromium.launch()
                break
            except Exception:
                pass
        for theme in (THEMES or ('light', 'dark')):
            for name, body in SCENES.items():
                if only and name not in only:
                    continue
                ctx = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=SCALE, color_scheme=theme, service_workers='block')
                settings = {'theme': theme, 'lang': 'en', 'gridStyle': 'dots', 'canvas': 'theme', 'scope': False, 'asked': True}
                ctx.add_init_script(f"try {{ localStorage.setItem('circuitlab.settings', {json.dumps(json.dumps(settings))}); }} catch (e) {{}}")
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
                page.evaluate(f'async () => {{ {body} }}')
                page.wait_for_timeout(400)
                png = page.screenshot()
                dest = (ROOT / 'img' / f'hero-{theme}.webp') if name == 'hero' else (OUT / f'{name}-{theme}.webp')
                Image.open(io.BytesIO(png)).convert('RGB').save(dest, 'WEBP', quality=82, method=6)
                print('made', name, theme)
                ctx.close()
        browser.close()


if __name__ == '__main__':
    main()
