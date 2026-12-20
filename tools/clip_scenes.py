"""The clips (imported by clips.py): the home page's, and each tutorial step done in the real app with a
visible cursor instead of red circles and arrows. A clip is a setup (JavaScript run in the app first,
with the helpers of shots.js as H, not recorded) and the actions (recorded), using clips.Clip as c.

Coordinates are those of a 1024 × 640 window. Parts are found by name (R1) or as type:n
('resistor:2', the second resistor), terminals by their number (c.term('resistor:1', 0))."""

CLIPS = {}


def clip(name, setup=''):
    def add(fn):
        fn.setup = setup
        CLIPS[name] = fn
        return fn
    return add


PART = '#parts .part[data-type="{}"]'                          # a part's button in the dock

# ---- Circuits the scenes start from (the examples' builder, js/examples.js) -------------------------
BLANK = "await H.custom('Untitled', () => {});\n"
# A lamp on a battery, its two top wires still missing (for wiring).
LAMP_OPEN = """await H.custom('Lamp', (b) => {
  b.c('dc', 0, 0, { v: 9 }); b.c('resistor', 4, -4, { r: 10 }); b.c('lamp', 8, 0, {}, 1); b.c('ground', 0, 4);
  b.w(0, 2, 0, 4); b.w(8, 2, 8, 4, 0, 4);
});
"""
LAMP_HALF = """await H.custom('Lamp', (b) => {
  b.c('dc', 0, 0, { v: 9 }); b.c('resistor', 4, -4, { r: 10 }); b.c('lamp', 8, 0, {}, 1); b.c('ground', 0, 4);
  b.w(0, 2, 0, 4); b.w(8, 2, 8, 4, 0, 4); b.w(0, -2, 0, -4, 2, -4);
});
"""
LAMP = """await H.custom('Lamp', (b) => {
  b.c('dc', 0, 0, { v: 9 }); b.c('resistor', 4, -4, { r: 10 }); b.c('lamp', 8, 0, {}, 1); b.c('ground', 0, 4);
  b.w(0, 2, 0, 4); b.w(8, 2, 8, 4, 0, 4); b.w(0, -2, 0, -4, 2, -4); b.w(6, -4, 8, -4, 8, -2);
});
"""
# An RC low-pass filter fed with a square wave.
LOWPASS_PARTS = """
  b.c('ac', 0, 0, { wave: 'square', amp: 5, f: 200 }); b.c('resistor', 4, -4, { r: 1000 }); b.c('capacitor', 8, 0, { c: 1e-6 }, 1); b.c('ground', 0, 4);
  b.w(0, -2, 0, -4, 2, -4); b.w(6, -4, 8, -4, 8, -2); b.w(8, 2, 8, 4, 0, 4, 0, 2);
"""
LOWPASS = "await H.custom('RC low-pass', (b) => {" + LOWPASS_PARTS + "});\n"
LOWPASS_PROBED = "await H.custom('RC low-pass', (b) => {" + LOWPASS_PARTS.replace("b.c('capacitor'", "const cap = b.c('capacitor'") + "  return { traces: [{ id: cap, kind: 'v' }] };\n});\n"
LOWPASS_SCOPE = "await H.custom('RC low-pass', (b) => {" + LOWPASS_PARTS + "}, { scope: true });\n"
# The low-pass with the bench oscilloscope on it: CH1 the input, CH2 the output.
LOWPASS_OSC = "await H.custom('RC low-pass', (b) => {" + LOWPASS_PARTS + """
  b.c('oscilloscope', 20, -2);
  b.w(15, 2, 15, -6, 0, -6, 0, -4); b.w(17, 2, 17, -5, 8, -5, 8, -4); b.w(25, 2, 25, 6, 0, 6, 0, 4);
});
"""
# The voltage divider with a multimeter across the bottom resistor.
DIVIDER_DMM = """await H.custom('Voltage divider', (b) => {
  b.c('dc', 0, 0, { v: 9 }); b.c('resistor', 6, -2, { r: 1000 }, 1); b.c('resistor', 6, 2, { r: 2000 }, 1); b.c('ground', 0, 4);
  b.w(0, -2, 0, -4, 6, -4); b.w(0, 2, 0, 4, 6, 4);
  b.c('dmm', 14, 0);
  b.w(16, 4, 16, 6, 10, 6, 10, 0, 6, 0); b.w(14, 4, 14, 7, 6, 7, 6, 4);
});
"""
NO_TOAST = "H.$('#toast').classList.remove('on');\n"
# The gallery (and the parts' and stickers' galleries) kept in this browser, chosen before the clip.
KEEP_IN_BROWSER = """
  const keepIn = async (open) => { open(); await H.sleep(800); const k = H.byText('#gallery button', 'Keep it in this browser'); if (k) { k.click(); await H.sleep(900); } H.A().closeSheets(); await H.sleep(300); };
"""


# ---- The home page ----------------------------------------------------------------------------------
@clip('hero', """await H.example('Astable multivibrator', { scope: true });
H.A().settings.inspector = false; H.A().applyPanels(); H.A().setRunning(false); H.$('#btn-reset').click(); await H.sleep(400);
H.A().editor.fit(false); H.zoom(1.62); { const ed = H.A().editor; ed.animateTo(ed.scale, ed.ox, ed.oy + 14, false); }
""" + NO_TOAST)
def _(c):
    c.wait(400)
    c.tap('#btn-run', 700, after=2600)
    c.move(c.part('npn:1'), 700); c.wait(1500)                # its readouts, on hover
    c.move(c.part('led:2'), 700); c.wait(1500)
    c.move((960, 440), 600)
    c.js('CLIP.hide()')
    c.wait(1500)


# ---- Getting started --------------------------------------------------------------------------------
@clip('start-examples', "await H.example('Voltage divider');\n" + NO_TOAST)
def _(c):
    c.menu('examples')
    c.wait(500)
    c.tap(c.el("CLIP.text('#ex-grid .g-name', 'RC charge & discharge').previousElementSibling"), 700, after=1800)
    c.tap(c.part('spdt:1'), 600, after=1800)


@clip('start-parts', BLANK)
def _(c):
    c.tap(PART.format('resistor'), 600)
    c.tap((430, 280), 600)
    c.tap((610, 280), 500)
    c.key('Escape'); c.wait(300)
    c.tap(PART.format('capacitor'), 600)
    c.tap((520, 400), 600)
    c.key('Escape'); c.wait(900)


@clip('start-wire', LAMP_OPEN)
def _(c):
    c.drag(c.term('dc:1', 0), c.term('resistor:1', 0), 900, after=500)
    c.drag(c.term('resistor:1', 1), c.term('lamp:1', 0), 900, after=500)
    c.move((880, 200), 600); c.wait(1200)


@clip('start-run', "await H.example('RC charge & discharge'); H.A().setRunning(false); H.$('#btn-reset').click();\n" + NO_TOAST)
def _(c):
    c.tap('#btn-run', 700, after=1200)
    c.tap(c.part('spdt:1'), 600, after=2000)
    c.tap('#btn-run', 600, after=900)


# ---- Values and readouts ----------------------------------------------------------------------------
@clip('val-edit', "await H.example('Voltage divider');\n" + NO_TOAST)
def _(c):
    c.tap(c.part('resistor:2'), 600, after=600)
    c.tap(c.el("[...document.querySelectorAll('#inspector input')].find((i) => i.value === '2k')"), 600, after=200)
    c.key('Control+A'); c.type('4.7k'); c.key('Enter')
    c.wait(1800)


@clip('val-bar', "await H.custom('Parts', (b) => { b.c('resistor', 0, 0, { r: 4700 }); });\nH.zoom(1.6);\n" + NO_TOAST)
def _(c):
    c.tap(c.part('resistor:1'), 600, after=500)
    c.tap('#sel-rotate', 600, after=500)
    c.tap('#sel-flip', 500, after=500)
    c.tap('#sel-duplicate', 500, after=1200)


# ---- Wiring -----------------------------------------------------------------------------------------
@clip('wi-corners', LAMP_HALF)
def _(c):
    c.tool('wire')
    a, b = c.term('resistor:1', 1), c.term('lamp:1', 0)
    c.tap(a, 600, after=300)
    c.tap((b[0], a[1]), 600, after=300)
    c.tap(b, 600, after=500)
    c.tool('select')
    c.move((880, 200), 600); c.wait(1000)


@clip('wi-move', LAMP)
def _(c):
    p = c.part('lamp:1')
    c.drag(p, (p[0] + 110, p[1] + 20), 1000, after=500)
    q = c.part('resistor:1')
    c.drag(q, (q[0], q[1] - 60), 900, after=400)
    c.move((880, 520), 600); c.wait(1000)


# ---- Scope and analyses -----------------------------------------------------------------------------
@clip('sc-open', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.wait(500)
    c.tap('#btn-scope', 700, after=3500)


@clip('sc-probe', LOWPASS_SCOPE)
def _(c):
    c.tap(c.part('capacitor:1'), 600, after=600)
    c.tap(c.el("[...document.querySelectorAll('#inspector .sel-btn')].find((x) => /Scope V/.test(x.textContent))"), 600, after=1500)
    c.tap(c.part('ac:1'), 600, after=600)
    c.tap(c.el("[...document.querySelectorAll('#inspector .sel-btn')].find((x) => /Scope V/.test(x.textContent))"), 600, after=2000)


@clip('sc-mode', LOWPASS_PROBED)
def _(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'AC sweep')"), 600, after=3000)


# ---- Bench instruments ------------------------------------------------------------------------------
@clip('in-dmm', DIVIDER_DMM)
def _(c):
    c.wait(400)
    c.dbl(c.part('dmm:1'), 700, after=2600)


@clip('in-scope', LOWPASS_OSC)
def _(c):
    c.wait(600)
    c.dbl(c.part('oscilloscope:1'), 700, after=3200)


# ---- Your own parts ---------------------------------------------------------------------------------
@clip('pt-more', "await H.example('Half adder');\n" + KEEP_IN_BROWSER + "await keepIn(() => H.A().openPartsBrowser());\nconst d = H.$('#parts'); d.scrollLeft = d.scrollWidth;\n" + NO_TOAST)
def _(c):
    c.tap('#parts .part.more', 700, after=1400)
    c.tap(c.el("CLIP.text('#g-grid .g-name', 'Built-in parts').previousElementSibling"), 700, after=1800)


@clip('pt-browser', "await H.example('Half adder');\n" + KEEP_IN_BROWSER + "await keepIn(() => H.A().openPartsBrowser());\nH.A().openPartsBrowser(); await H.sleep(900);\n" + NO_TOAST)
def _(c):
    c.tap(c.el("CLIP.text('#g-grid .g-name', 'Built-in parts').previousElementSibling"), 700, after=1200)
    c.move((520, 380), 500)
    c.wheel(0, 260); c.wait(900)
    c.wheel(0, 260); c.wait(1200)


@clip('pt-editor', "await H.example('Half adder');\nH.A().newPart(); await H.sleep(900);\n" + NO_TOAST)
def _(c):
    c.tap(c.el("H.$('#pe-text')", 0, -40), 600, after=300)
    c.key('Control+Home')
    for _ in range(2):
        c.key('ArrowDown')
    c.key('End')
    for _ in range(8):
        c.key('Backspace')
    c.type('Light sensor', delay=80)
    c.wait(900)
    c.tap('#pe-ai', 700, after=1500)


# ---- Hierarchical sheets ----------------------------------------------------------------------------
SHEET = "await H.custom('Sheets', (b) => { b.c('subsheet', -4, -3, { title: 'Filter' }); });\nH.zoom(1.3);\n" + NO_TOAST
EDGE = "(() => { const c = CLIP.part('subsheet:1'), s = sheetOf(c); return CLIP.world(c.x + s.w / 2, c.y); })()"


@clip('hs-add', BLANK)
def _(c):
    c.tap('#btn-subsheet', 700, after=400)
    c.tap((480, 280), 700, after=900)
    c.tap('#sheet-infinite', 700, after=1400)


@clip('hs-pin', SHEET)
def _(c):
    p = c.page.evaluate(f'() => {EDGE}')
    c.dbl(tuple(p), 800, after=900)
    c.type('EN', delay=120); c.key('Enter'); c.wait(1400)


@clip('hs-open', SHEET)
def _(c):
    c.dbl(c.part('subsheet:1'), 800, after=1800)
    c.tap('#nav-up', 700, after=1400)


# ---- Groups and stickers ----------------------------------------------------------------------------
@clip('gr-group', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    box = c.page.evaluate("""() => { const bs = ['led:1', 'resistor:1'].map((r) => worldBox(CLIP.part(r)));
      const a = CLIP.world(Math.min(...bs.map((b) => b[0])), Math.min(...bs.map((b) => b[1]))), z = CLIP.world(Math.max(...bs.map((b) => b[2])), Math.max(...bs.map((b) => b[3])));
      return [a[0] - 30, a[1] - 24, z[0] + 18, z[1] + 16]; }""")
    c.drag((box[0], box[1]), (box[2], box[3]), 900, after=600)
    c.tap('#sel-group', 600, after=1400)


@clip('gr-sticker', "await H.example('Astable multivibrator');\n" + KEEP_IN_BROWSER + "await keepIn(() => WB.stickers.open());\nawait H.select('led:1', 'resistor:1'); H.A().editor.sel = H.A().withGroups(H.A().editor.sel); H.A().selectionChanged();\n" + NO_TOAST)
def _(c):
    c.tap('#sel-sticker', 700, after=1200)
    c.tap(c.text('#gallery button', 'Save here'), 700, after=1500)


@clip('gr-place', BLANK + KEEP_IN_BROWSER + "await keepIn(() => WB.stickers.open());\n")
def _(c):
    c.tap('#btn-sticker', 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap((520, 320), 700, after=1400)


# ---- Nova -------------------------------------------------------------------------------------------
@clip('nv-key', "await H.example('Astable multivibrator');\nH.A().openSettings(); await H.sleep(500); H.$('#ai-group').scrollIntoView({ block: 'center' }); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.tap('#ai-provider [data-value="anthropic"]', 700, after=700)
    c.tap('#ai-provider [data-value="openai"]', 600, after=700)
    c.tap('#ai-provider [data-value="gemini"]', 600, after=700)
    c.tap('#ai-key', 600, after=1200)


@clip('nv-open', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.menu('nova')
    c.wait(1200)
    c.move(c.el("document.querySelector('.nv-chip')"), 700); c.wait(700)
    c.move(c.el("document.querySelectorAll('.nv-chip')[1]"), 500); c.wait(1200)


@clip('nv-ask', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.tap(c.part('capacitor:1'), 700, after=600)
    c.tap('#sel-ai', 700, after=2200)


# (sv-share and li-people are made from the published app, so the link and its QR code show its real address.)
# ---- Saving and sharing -----------------------------------------------------------------------------
@clip('sv-menu', "await H.example('Astable multivibrator');\n" + KEEP_IN_BROWSER + "await keepIn(() => H.$('[data-act=\"gallery\"]').click());\n" + NO_TOAST)
def _(c):
    c.menu()
    c.tap('#mi-save-gallery', 600, after=1200)
    c.menu('gallery')
    c.wait(1800)


@clip('sv-export', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.menu('export')
    c.wait(400)
    c.tap('[data-seg="format"] [data-value="svg"]', 700, after=600)
    c.tap('[data-seg="style"] [data-value="print"]', 600, after=600)
    c.tap('[data-seg="format"] [data-value="pdf"]', 600, after=1400)


@clip('sv-share', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.menu('share')
    c.wait(1000)
    c.tap('#share-copy', 700, after=1600)


# ---- Live boards ------------------------------------------------------------------------------------
@clip('li-laser', "await H.example('Astable multivibrator');\n" + NO_TOAST)
def _(c):
    c.tool('laser')
    c.js('CLIP.quiet(true)')
    a, b = c.part('led:1'), c.part('led:2')
    c.hover([a, (a[0] + 40, a[1] - 30), ((a[0] + b[0]) / 2, a[1] + 40), (b[0] - 40, b[1] - 30), b, (b[0] + 10, b[1] + 50)], 2400)
    c.wait(900)
    c.js('CLIP.quiet(false)')


@clip('li-people', "await H.example('Astable multivibrator');\nawait H.menu('share'); await H.sleep(1200); H.A().closeSheets(); await H.sleep(400);\n" + NO_TOAST)
def _(c):
    c.tap('#live-pill', 700, after=1600)
    c.key('Escape'); c.wait(300)
    c.menu('share')
    c.wait(1500)


# ---- Look and language ------------------------------------------------------------------------------
SETTINGS = "await H.example('Astable multivibrator');\nH.A().openSettings(); await H.sleep(500);\n" + NO_TOAST


@clip('lk-theme', SETTINGS)
def _(c):
    t = c.page.evaluate("() => H.dark() ? 'light' : 'dark'")
    back = 'dark' if t == 'light' else 'light'
    c.tap(f'[data-seg="theme"] [data-value="{t}"]', 700, after=1200)
    c.tap(f'[data-seg="theme"] [data-value="{back}"]', 600, after=900)
    c.tap('[data-seg="grid"] [data-value="lines"]', 600, after=1200)


@clip('lk-symbols', SETTINGS + "H.$('[data-seg=\"resistor\"]').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('[data-seg="resistor"] [data-value="iec"]', 700, after=900)
    c.tap('[data-seg="gates"] [data-value="iec"]', 600, after=900)
    c.key('Escape'); c.wait(1800)


@clip('lk-lang', SETTINGS)
def _(c):
    c.tap('#lang-btn', 700, after=700)
    c.tap('#lang-menu [data-lang="hu"]', 700, after=1600)
    c.tap('#lang-btn', 600, after=600)
    c.tap('#lang-menu [data-lang="en"]', 600, after=1200)
