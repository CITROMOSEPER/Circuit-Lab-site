"""The clips (imported by clips.py): the home page's, and each tutorial step done in the real app with a
visible cursor instead of red circles and arrows. A clip is a setup (JavaScript run in the app first,
with the helpers of shots.js as H, not recorded) and the actions (recorded), using clips.Clip as c.

Coordinates are those of a 1024 × 640 window. Parts are found by name (R1) or as type:n
('resistor:2', the second resistor), terminals by their number (c.term('resistor:1', 0))."""

import json

CLIPS = {}


def clip(name, setup='', quality=None, fps=None, start=None):
    def add(fn):
        fn.setup, fn.quality, fn.fps, fn.start = setup, quality, fps, start
        CLIPS[name] = fn
        return fn
    return add


DOCK = '#parts .part[data-type="{}"]'                          # a part's button in the dock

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
# A board with everything alive on it: an Arduino with a strip of LEDs, a screen and a button, and beside it two transistors
# taking turns. The camera starts on the colours, draws back over the whole circuit, somebody uses it, and it flies back in,
# so the end meets the beginning.
SHOW_SKETCH = r"""#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_NeoPixel.h>

const int COUNT = 12;
Adafruit_SSD1306 screen(128, 64, &Wire, -1, 400000);
Adafruit_NeoPixel strip(COUNT, 6, NEO_GRB + NEO_KHZ800);
bool bars = false;
int before = HIGH;
byte level[16];

void setup() {
  pinMode(2, INPUT_PULLUP);
  strip.begin();
  screen.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  screen.setTextColor(SSD1306_WHITE);
}

void loop() {
  unsigned long t = millis();
  int now = digitalRead(2);
  if (now == LOW && before == HIGH) bars = !bars;
  before = now;

  for (int i = 0; i < COUNT; i++) {
    byte light = 255;
    if (bars) light = max(6, 255 - 60 * (int)((t / 70 + COUNT - i) % COUNT));
    strip.setPixelColor(i, strip.ColorHSV(t * 24 + i * 5461L, 255, light));
  }
  strip.show();

  screen.clearDisplay();
  if (bars) {
    for (int i = 0; i < 16; i++) {
      byte to = 6 + 50 * abs(sin(t * 0.004 + i * 0.9) * sin(t * 0.0023 + i * 1.7));
      level[i] = max((int)to, level[i] - 4);
      screen.fillRect(i * 8, 63 - level[i], 6, level[i], SSD1306_WHITE);
    }
  } else {
    screen.setTextSize(2);
    screen.setCursor(4, 0);
    screen.print(F("Watch it"));
    screen.setCursor(4, 18);
    screen.print(F("run!"));
    int y0 = 0;
    for (int x = 0; x < 128; x += 3) {
      int y = 48 + 14 * sin(x * 0.09 - t * 0.008) * sin(x * 0.0245);
      if (x) screen.drawLine(x - 3, y0, x, y, SSD1306_WHITE);
      y0 = y;
    }
  }
  screen.display();
}
"""
SHOW = "const code = " + json.dumps(SHOW_SKETCH) + """;
await H.custom('Watch it run', (b) => {
  b.c('uno', 0, 0, { files: [{ name: 'show.ino', text: code }] }); b.net('5V', -9, -1, 2);
  b.c('neopixel', 12, 3, { count: 12 }); b.w(9, 3, 12, 3); b.net('5V', 12, 4, 2); b.c('ground', 12, 5, {}, 1);
  b.c('oled', 20, -5, { color: 'blue' }); b.w(9, -9, 10, -9, 10, -17, 21, -17, 21, -12); b.w(9, -8, 11, -8, 11, -16, 23, -16, 23, -12); b.net('5V', 19, -12, 3); b.c('ground', 17, -12, {}, 2);
  b.c('button', 14, 9); b.w(9, 7, 10, 7, 10, 9, 12, 9); b.w(16, 9, 18, 9); b.gnd(18, 9);
  const X = (x) => x + 29, Y = (y) => y - 7, w = (...p) => b.w(...p.map((v, i) => (i % 2 ? Y(v) : X(v))));
  const q1 = b.c('npn', X(5), Y(4), {}, 0, true), q2 = b.c('npn', X(23), Y(4));
  b.r(X(4), Y(-7), 470, 1); b.c('led', X(4), Y(-3), { color: 'red' }, 1); b.r(X(24), Y(-7), 470, 1); b.c('led', X(24), Y(-3), { color: 'green' }, 1);
  b.r(X(10), Y(-7), 47000, 1); b.r(X(18), Y(-7), 47000, 1); b.cap(X(14), Y(-1), 10e-6); b.cap(X(14), Y(2), 15e-6);
  b.c('rail', X(14), Y(-9), { v: 9 }); b.gnd(X(4), Y(6), X(24), Y(6));
  w(4, -9, 10, -9, 14, -9, 18, -9, 24, -9); w(4, -1, 4, 2); w(24, -1, 24, 2); w(10, -5, 10, 2, 10, 4, 7, 4); w(18, -5, 18, -1, 18, 4, 21, 4);
  w(4, -1, 12, -1); w(16, -1, 18, -1); w(24, 2, 16, 2); w(12, 2, 10, 2);
  return { traces: [{ id: q1, kind: 'v' }, { id: q2, kind: 'v' }] };
}, { sim: { dt: 1e-4, speed: 167 }, timeDiv: 0.2 });
H.panel(false); H.A().openCode(CLIP.part('uno:1')); await H.sleep(300); await H.A().uploadCode(); H.A().closeCode(); H.A().editor.sel = new Set(); H.A().selectionChanged(); await H.sleep(2200);
"""
CLOSE = "[11.5, -9.6, 31.5, 6.1]"


@clip('hero', quality=46, fps=12, start=(790, 37), setup=SHOW + "await H.fly(" + CLOSE + ", 0);\n" + NO_TOAST)
def _(c):
    c.js('CLIP.hide()')
    c.wait(900)
    c.js("await H.fly([-10, -18, 55, 12], 2600)")
    c.wait(900)
    b = c.part('button:1')
    c.move(b, 700); c.page.mouse.down(); c.wait(220); c.page.mouse.up()
    c.wait(300)
    c.js("H.A().editor.sel = new Set(); H.A().selectionChanged();")
    c.wait(1500)
    c.tap('#btn-scope', 700, after=300)
    c.js("await H.fly([30, -18, 56, 2], 1500)")
    c.wait(1500)
    c.tap('#btn-scope', 600, after=100)
    c.js('CLIP.hide()'); c.page.mouse.move(790, 37)              # (off the board: nothing under it tells its values)
    c.js('CLIP.hide()')
    c.js("await H.fly(" + CLOSE + ", 2300)")
    c.wait(500)


# ---- Getting started --------------------------------------------------------------------------------
@clip('start-examples', "await H.example('Voltage divider');\n" + NO_TOAST)
def _(c):
    c.menu('examples')
    c.wait(500)
    c.tap(c.el("CLIP.text('#ex-grid .g-name', 'RC charge & discharge').previousElementSibling"), 700, after=1800)
    c.tap(c.part('spdt:1'), 600, after=1800)


@clip('start-parts', BLANK)
def _(c):
    c.tap(DOCK.format('resistor'), 600)
    c.tap((430, 280), 600)
    c.tap((610, 280), 500)
    c.key('Escape'); c.wait(300)
    c.tap(DOCK.format('capacitor'), 600)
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


@clip('wi-move', LAMP + 'H.zoom(0.72);\n')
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


@clip('in-awg', """await H.custom('Waveform generator', (b) => { b.c('awg', 0, 0, { f1: 800, a1: 4, mf1: 100, md1: 100 }); b.c('oscilloscope', 50, -1);
  b.w(-3, 3, -3, 7, 45, 7, 45, 3); b.w(3, 3, 3, 5, 55, 5, 55, 3); b.gnd(3, 5); }); H.panel(false); H.fitTo(0.01, 0.99); await H.sleep(300);\n""" + NO_TOAST)
def _(c):
    c.wait(300)
    c.dbl(c.part('awg:1'), 600, after=1100)
    c.tap(c.text('.instr .igrid button', 'Square'), 600, after=1000)
    c.tap(c.text('.instr .igrid button', 'Triangle'), 450, after=1000)
    c.tap(c.text('.instr .igrid button', 'Sine'), 450, after=700)
    c.tap(c.text('.instr button', 'Modulate'), 600, after=700)
    c.tap(c.text('.instr .itab button', 'AM'), 500, after=2400)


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


# (a place in the part editor's drawing, in the part's own grid steps)
PE = "((x, y) => { const r = H.$('#pe-canvas').getBoundingClientRect(), v = H.A().pe.view; return [r.left + v.x + x * v.s, r.top + v.y + y * v.s]; })"
PART = """const text = `---
id: clipcnt1
name: Counter
category: My parts
prefix: U
description: A two-bit counter with an enable input.
---

## Pins

- 1 CLK left 2 input
- 2 EN left 4 input
- 3 Q0 right 2 output
- 4 Q1 right 4 output
- 5 GND bottom 4 power
- 6 VCC top 4 power

## Logic

high = V(VCC)
low = V(GND)
count = rising(CLK) & EN ? (count + 1) % 4 : count
{Q1, Q0} = count

## Tests

- EN=1 CLK=pulse -> Q0=1 Q1=0
- CLK=pulse -> Q0=0 Q1=1
- EN=0 CLK=pulse -> Q0=0 Q1=1
`;
"""


@clip('pt-editor', "await H.example('Half adder');\nH.A().newPart(); await H.sleep(900);\n" + NO_TOAST)
def _(c):
    at = lambda x, y: tuple(c.page.evaluate(f'() => {PE}({x}, {y})'))
    c.tap('#pe-form input', 600, after=150)
    c.key('Control+A')
    c.type('Light sensor', delay=70)
    c.key('Enter'); c.wait(500)
    c.drag(at(6, 2), at(2, 6), 900, after=600)             # B, from the right side to the bottom
    c.tap('#pe-tools [data-tool="circle"]', 600, after=250)
    c.drag(at(2, 2), at(3, 2), 600, after=500)
    for x in (5.2, 6.2):                                    # the light that falls on it
        c.tap('#pe-tools [data-tool="line"]', 500, after=150)
        c.drag(at(x, -1), at(x - 1.5, 0.5), 500, after=250)
    c.wait(1200)


@clip('pt-try', "await H.example('Half adder');\n" + PART + "H.A().editPart(text); H.A().segs.peright('try'); H.A().pe.bench.set('CLK', { kind: 'clock', f: 700 }); H.A().pe.drives.set('CLK', { kind: 'clock', f: 700 }); H.A().pePins(); await H.sleep(900);\n" + NO_TOAST)
def _(c):
    at = lambda x, y: tuple(c.page.evaluate(f'() => {PE}({x}, {y})'))
    c.wait(500)
    c.tap(at(-2, 4), 800, after=3200)                       # EN: it counts
    c.tap(at(-2, 4), 200, after=1200)                       # … and stops
    c.tap(at(-2, 4), 200, after=1800)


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


# ---- Boards: Arduino, FPGA ------------------------------------------------------------------------------
QUIET = "H.$('#toast').classList.remove('on'); H.$('#code [data-value=\"output\"]')?.click();\n"
WARM = "await H.A().uploadCode(); await H.sleep(300); H.$('#cd-clear').click();\n"          # the compiler loaded, so the clip doesn't wait for it
UNO_LED = "b.r(13, -5, 330); b.c('led', 17, -3, { color: 'red' }, 1); b.gnd(17, -1); b.w(9, -5, 11, -5); b.w(15, -5, 17, -5);"


def pick(c, now, to):
    """Select the text `now` in the code by a double click on it, and type `to` over it."""
    x, y = c.page.evaluate("""(t) => { const a = H.$('#cd-text'), i = a.value.indexOf(t), before = a.value.slice(0, i), line = before.split('\\n').length - 1, col = i - before.lastIndexOf('\\n') - 1;
      const s = getComputedStyle(a), r = a.getBoundingClientRect(), g = document.createElement('canvas').getContext('2d'); g.font = s.font;
      const w = g.measureText('0').width; return [r.left + parseFloat(s.paddingLeft) + (col + t.length / 2) * w - a.scrollLeft, r.top + parseFloat(s.paddingTop) + (line + 0.5) * parseFloat(s.lineHeight) - a.scrollTop]; }""", now)
    c.dbl((x, y), 600, after=250)
    c.type(to, delay=130)
    c.wait(300)


@clip('ar-code', "await H.board('Blink', { open: false });\n" + QUIET)
def _(c):
    c.wait(700)
    c.dbl(c.part('uno:1', 0, 60), 700, after=1500)
    c.move((760, 260), 600)
    c.wheel(0, 120); c.wait(1600)


@clip('ar-upload', "await H.board('Blink', { low: '17%' });\n" + WARM + QUIET)
def _(c):
    c.wait(300)
    pick(c, '700', '80')
    pick(c, '300', '80')
    c.tap('#cd-upload', 600, after=200)
    c.page.wait_for_function("!document.querySelector('#code').classList.contains('busy') && /bytes|%/.test(document.querySelector('#cd-out').textContent)", timeout=20000)
    c.move(c.part('led:1', 0, 60), 700); c.wait(2000)


@clip('ar-serial', "await H.board('Button and LED', { low: '44%' });\n" + QUIET)
def _(c):
    c.tap('#code [data-value="serial"]', 600, after=600)
    b = c.part('button:1')
    for _ in range(3):
        c.move(b, 600); c.page.mouse.down(); c.wait(260); c.page.mouse.up(); c.wait(650)
    c.wait(700)


@clip('ar-sensor', "await H.example('Weather station'); await H.sleep(1500); H.fitTo(0.29, 0.97); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.tap(c.part('dht:1'), 700, after=700)
    a = c.el("[...document.querySelectorAll('#inspector *')].find((e) => !e.children.length && e.textContent.trim() === 'Temperature').closest('.row, label, .field-row, div')", 60)
    c.drag(a, (a[0] + 24, a[1]), 900, after=1500)
    c.wait(1600)


BLOCKS_PALETTE = """(t) => { const f = Blocks.ws.getFlyout().getWorkspace(), b = f.getAllBlocks(false).find((x) => x.type === t && !x.isShadow()), r = b.getSvgRoot().getBoundingClientRect(); return [r.left + 12, r.top + 12]; }"""


@clip('bl-choose', "await H.custom('My first program', (b) => { b.c('uno', 0, 0); " + UNO_LED + " });\nawait H.board('', { open: false, x1: 0.48 }); await Blocks.load?.();\n" + QUIET)
def _(c):
    c.dbl(c.part('uno:1', 0, 60), 700, after=900)
    c.tap('#cd-choose .cd-way', 700, after=2400)
    c.wait(700)


@clip('bl-drag', """await H.custom('Blocks', (b) => { b.c('uno', 0, 0, { files: [{ name: 'sketch.ino', text: '' }], blocks: JSON.stringify({ blocks: { languageVersion: 0, blocks: [
  { type: 'ard_loop', x: 30, y: 30, deletable: false, next: { block: { type: 'ard_toggle', fields: { PIN: '13' } } } }] } }) }); """ + UNO_LED + """ });
await H.board('', { low: '15%', x1: 0.48 }); await H.sleep(2500);\n""" + WARM + QUIET)
def _(c):
    c.tap(c.text('#cd-blocks *', 'Time'), 600, after=700)
    a = c.page.evaluate(BLOCKS_PALETTE, 'ard_wait')
    b = c.page.evaluate("() => { const r = Blocks.ws.getAllBlocks(false).find((x) => x.type === 'ard_toggle').getSvgRoot().getBoundingClientRect(); return [r.left + 16, r.bottom + 14]; }")
    c.drag(tuple(a), tuple(b), 1300, after=700)
    c.tap('#cd-upload', 700, after=300)
    c.move(c.part('led:1', 0, 60), 700)
    c.wait(4200)


@clip('bl-code', "await H.board('Night light', { low: '15%', x1: 0.48 });\n" + QUIET)
def _(c):
    c.wait(400)
    c.tap(c.text('#cd-tabs *', 'sketch.ino'), 700, after=1800)
    c.tap(c.text('#cd-tabs *', 'Blocks'), 600, after=1300)


@clip('bl-text', "await H.board('Night light', { low: '15%', x1: 0.48 });\n" + QUIET)
def _(c):
    c.wait(300)
    c.tap('#cd-convert', 700, after=1700)
    c.tap('#confirm-ok', 700, after=1100)
    c.move((760, 300), 500); c.wait(1100)


@clip('fp-code', "await H.board('Traffic light', { low: '18%' });\n" + QUIET)
def _(c):
    c.wait(300)
    c.move((760, 260), 600)
    c.wheel(0, 260); c.wait(900)
    p = c.part('button:1')
    c.move(p, 700); c.page.mouse.down(); c.wait(400); c.page.mouse.up()
    c.wait(300)
    c.move(c.part('led:3', 0, 40), 600)
    c.wait(3600)


@clip('fp-pins', "await H.board('Traffic light', { low: '58%' });\n" + QUIET)
def _(c):
    c.tap('#code [data-value="pins"]', 600, after=900)
    c.tap('#cd-out .cd-pin.all button', 600, after=1100)
    c.tap(c.el("CLIP.text('#pick-menu *', '2.5')"), 600, after=1300)
    c.move((760, 470), 400); c.wheel(0, 170); c.wait(1500)


@clip('fp-draw', "await H.example('Running light'); H.panel(false); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    c.wait(900)
    c.dbl(c.part('fpga:1'), 700, after=1200)
    c.js(NO_TOAST)
    c.move(c.part('decoder:1', 60, 0), 700)
    c.wait(2600)


@clip('fp-sheet', "await H.example('Adder from sheets'); H.panel(false); H.A().enterSheet(CLIP.part('fpga:1')); await H.sleep(1500); H.A().editor.fit(false); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.wait(700)
    c.dbl(c.part('subsheet:1'), 800, after=600)
    c.js(NO_TOAST)
    c.wait(2600)
    c.tap('#nav-up', 700, after=1500)


# ---- Real components --------------------------------------------------------------------------------------
@clip('re-limits', "await H.example('Gain and bandwidth'); H.panel(false); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    c.wait(300)
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'AC sweep')"), 600, after=1800)
    c.hover([(300, 330), (610, 330), (860, 330)], 1800)
    c.wait(900)


@clip('re-spice', "await H.example('Common-emitter amplifier'); await H.select('npn:1');\n" + NO_TOAST)
def _(c):
    b = c.el("H.byText('#inspector button', 'SPICE model')")
    c.move((130, 420), 500)
    c.page.evaluate("() => H.byText('#inspector button', 'SPICE model').scrollIntoView({ block: 'center', behavior: 'smooth' })"); c.wait(700)
    c.tap(c.el("H.byText('#inspector button', 'SPICE model')"), 500, after=700)
    c.tap('#sp-text', 500, after=200); c.key('Control+A'); c.wait(250)
    c.page.keyboard.insert_text('.model 2N2222 NPN(IS=14.34f BF=255.9 VAF=74.03 IKF=0.2847\n+ CJE=22.01p CJC=7.306p TF=411.1p RB=10 RC=1)')
    c.wait(1100)
    c.tap(c.text('#sp-list button', 'Use'), 600, after=1900)


@clip('re-part', "await H.example('JFET amplifier'); await H.select('njf:1');\n" + NO_TOAST)
def _(c):
    c.tap(c.el("[...document.querySelectorAll('#inspector button')].find((b) => /Generic/.test(b.textContent)) || [...document.querySelectorAll('#inspector select')][0]"), 700, after=1200)
    c.tap(c.el("CLIP.text('#pick-menu *', 'J201') || CLIP.text('#pick-menu *', '2N')"), 600, after=2000)


# ---- Digital circuits ---------------------------------------------------------------------------------------
@clip('di-bus', "await H.example('Counter with display'); H.panel(false); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    c.wait(700)
    c.move(c.part('counter:1'), 700); c.wait(1300)
    c.move(c.part('bcd7:1'), 700); c.wait(1500)
    c.move((880, 520), 500); c.wait(700)


@clip('di-find', "await H.example('Counter with display'); H.panel(false); H.A().editor.fit(false); H.zoom(0.8);\n" + NO_TOAST)
def _(c):
    c.tap('#btn-search', 700, after=1200)
    c.tap('#search', 400, after=200)
    c.type('shift', delay=140); c.wait(900)
    c.key('Enter'); c.wait(500)
    c.tap((300, 480), 700, after=700)
    c.key('Escape'); c.wait(900)


@clip('di-memory', "await H.custom('Memory', (b) => { b.c('rom', 0, 0, { addr: 8 }); }); H.zoom(0.7); await H.select('rom:1');\n" + NO_TOAST)
def _(c):
    c.tap(c.text('#inspector button', 'Contents'), 700, after=1000)
    c.tap(c.el("document.querySelector('#me-scroll')", -int(c.page.evaluate("() => document.querySelector('#me-scroll').offsetWidth / 2")) + 90, -int(c.page.evaluate("() => document.querySelector('#me-scroll').offsetHeight / 2")) + 14), 600, after=300)
    c.type('3F065B4F666D7D077F6F', delay=130)
    c.wait(1000)


@clip('di-delay', "await H.example('Delay timers', { scope: true }); H.panel(false); H.A().editor.fit(false); H.zoom(1.35);\n" + NO_TOAST)
def _(c):
    c.wait(400)
    c.tap(c.part('logicin:1'), 600, after=2300)
    c.tap(c.part('logicin:1'), 300, after=2300)


@clip('di-errors', """await H.custom('Errors', (b) => { b.c('logicin', 0, 0, { on: true, value: 1 }); b.c('logicin', 0, 8); b.c('and', 14, 4); b.c('logicout', 21, 4);
  b.c('not', 7, 0); b.w(2, 0, 4, 0); b.w(2, 8, 11, 8, 11, 5, 12, 5); b.w(10, 0, 11, 0, 11, 3, 12, 3); b.w(17, 4, 19, 4); }); H.panel(false); H.A().editor.fit(false);\n""" + NO_TOAST)
def _(c):
    c.drag(c.term('not:1', 1), c.term('logicin:2', 0), 1100, after=1400)
    c.tap('#banner .err-msg', 700, after=1800)


# ---- Sound --------------------------------------------------------------------------------------------------
@clip('so-speaker', "await H.custom('Speaker', (b) => { b.c('ac', 0, 0, { amp: 3, f: 440 }); b.c('speaker', 8, 0, { rlen: 1 }, 1); b.gnd(0, 2, 8, 2); b.w(0, -2, 0, -3, 8, -3, 8, -2); }); await H.select('speaker:1');\n" + NO_TOAST)
def _(c):
    c.wait(500)
    c.page.evaluate("() => H.byText('#inspector button', 'Render').scrollIntoView({ block: 'center', behavior: 'smooth' })"); c.wait(500)
    c.tap(c.text('#inspector button', 'Render'), 600, after=2600)
    c.page.evaluate("() => H.byText('#inspector button', 'Save as WAV')?.scrollIntoView({ block: 'center', behavior: 'smooth' })"); c.wait(1500)


TUNE = """const sr = 22050, n = sr * 6, dv = new DataView(new ArrayBuffer(44 + n * 2)), w = (o, t) => [...t].forEach((ch, i) => dv.setUint8(o + i, ch.charCodeAt(0)));
w(0, 'RIFF'); dv.setUint32(4, 36 + n * 2, true); w(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 1, true); dv.setUint32(24, sr, true); dv.setUint32(28, sr * 2, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true); w(36, 'data'); dv.setUint32(40, n * 2, true);
const notes = [262, 330, 392, 523, 392, 330]; for (let i = 0; i < n; i++) { const t = i / sr, k = Math.floor(t * 2), u = t * 2 - k; dv.setInt16(44 + i * 2, Math.sin(2 * Math.PI * notes[k % 6] * t) * Math.exp(-3 * u) * 26000, true); }
const tune = new File([dv.buffer], 'melody.wav', { type: 'audio/wav' });
"""


@clip('so-file', TUNE + "await H.custom('Sound', (b) => { const s = b.c('soundfile', 0, 0, { amp: 2 }); b.r(5, -4, 1000); b.c('capacitor', 9, 0, { c: 1e-7 }, 1); b.gnd(0, 4, 9, 4); b.w(0, -2, 0, -4, 3, -4); b.w(7, -4, 9, -4, 9, -2); b.w(0, 2, 0, 4); b.w(9, 2, 9, 4); return { traces: [{ id: s, kind: 'v' }] }; }, { scope: true, sim: { dt: 5e-5, speed: 334 }, timeDiv: 0.2 });\nawait H.A().setSoundFile(CLIP.part('soundfile:1'), tune); await H.select('soundfile:1'); await H.sleep(500);\n" + NO_TOAST)
def _(c):
    c.wait(400)
    c.page.evaluate("() => document.querySelector('#inspector .transport').scrollIntoView({ block: 'center', behavior: 'smooth' })"); c.wait(600)
    c.tap(c.el("document.querySelector('#inspector .transport button')"), 600, after=900)
    c.tap(c.el("document.querySelectorAll('#inspector .transport button')[2]"), 500, after=900)
    c.tap(c.el("document.querySelectorAll('#inspector .transport button')[2]"), 200, after=1600)


# Music and synthesizers. The synthesizer's sound isn't recorded, so its steps are longer here, and it keeps up while the clip is made.
SYNTH = "await H.example('Analog synthesizer'); H.panel(false); H.A().circuit.settings.dt = 1 / 12000; H.A().live();\n"
KNOB = "(() => { const k = H.A().circuit.components.find((c) => c.type === 'knob' && c.props.label === '%s' && c.y > %d && c.x > %d); return CLIP.world(k.x, k.y); })()"
SLIDE = "(() => { const k = CLIP.part('slider:%d'), m = 2 ** k.props.bits - 1; return CLIP.world(k.x - 2.7 + 5 * %s / m, k.y); })()"          # (its knob, now or at a value)


@clip('so-effects', "await H.example('Music through effects', { scope: true }); H.panel(false); H.A().settings.scopeH = 200; H.A().layoutPanels(); await H.fly([27, -16, 65, 7], 0); await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.wait(700)
    p = c.part('pot:1'); c.move(p, 700); c.page.mouse.down(); c.wait(750); c.move((p[0] + 60, p[1]), 1300); c.page.mouse.up(); c.wait(2400)          # (held, then dragged: its wiper)
    c.js("await H.fly([-3, 30, 36, 46], 1500)"); c.wait(500)
    c.drag(c.page.evaluate(SLIDE % (1, 'k.props.value')), c.page.evaluate(SLIDE % (1, '13')), 1500, after=2200)


@clip('so-synth', SYNTH + "await H.fly([26, -3, 102, 43], 0); await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.wait(900)
    p = c.page.evaluate(KNOB % ('Cut-off', -1, 49)); c.drag(p, (p[0], p[1] - 45), 1100, after=700)
    c.drag((p[0], p[1]), (p[0], p[1] + 30), 900, after=500)
    k = c.part('keyboard:1')
    c.page.keyboard.down('Shift')
    for dx in (-60, -12, 34): c.tap((k[0] + dx, k[1] + 32), 420, after=450)
    c.page.keyboard.up('Shift'); c.wait(1600)


@clip('so-seq', SYNTH + "await H.fly([26, -3, 102, 43], 0); Instruments.open(H.A(), CLIP.part('keyboard:1')); await H.sleep(500); { const p = [...Instruments.panels.values()][0]; p.root.querySelector('.seq-big').click(); } await H.sleep(1500);\n" + NO_TOAST)
def _(c):
    c.wait(700)
    r = c.page.evaluate("() => { const r = document.querySelector('.instr.full .seq-roll canvas').getBoundingClientRect(); return [r.left, r.top]; }")
    at = lambda step, row: (r[0] + 46 + (step + .5) * 24, r[1] + 20 + (row + .5) * 14)
    for s, y in ((32, 12), (33, 9), (34, 7)): c.tap(at(s, y), 480, after=250)
    c.drag(at(35, 5), at(37, 5), 800, after=2600)


@clip('so-digital', """await H.custom('Digital control', (b) => {
  b.c('vco', 0, 0, { dig: true, sync: false, fbits: 10, pbits: 8 }); const q = termPos({ type: 'vco', x: 0, y: 0, rot: 0, props: { dig: true } });
  const s = (y, k, bits, value) => { b.c('slider', -14, y, { bits, value }); b.w(-10, y, -7 - k, y); b.w(-7 - k, y, -7 - k, q[k][1]); b.w(-7 - k, q[k][1], ...q[k]); };
  s(q[1][1] - 5, 0, 10, 300); s(q[1][1], 1, 8, 128); s(q[1][1] + 5, 2, 4, 0);
  const o = b.w(...q[7], 10, q[7][1]); b.r(10, q[7][1] + 2, 10000, 1); b.gnd(10, q[7][1] + 4);
  return { traces: [{ id: o, kind: 'v' }] };
}, { scope: true, sim: { dt: 2e-5, speed: 40 }, timeDiv: 0.001 }); H.panel(false); H.A().settings.scopeH = 200; H.A().layoutPanels(); await H.sleep(300); await H.fly([-20, -12, 14, 9], 0); await H.sleep(1200);\n""" + NO_TOAST)
def _(c):
    c.wait(700)
    for n, to in ((1, 800), (2, 40), (3, 8)):
        c.drag(c.page.evaluate(SLIDE % (n, 'k.props.value')), c.page.evaluate(SLIDE % (n, to)), 1200, after=1700)



# Eurorack modules: a knob of one (world units: TYPES has them where they are drawn), and the drum sequencer's cells.
MODKNOB = "(() => { const c = CLIP.part('%s'), k = '%s', was = c.props[k]; for (let y = -7; y < 7.5; y += 0.25) for (let x = -20; x < 20; x += 0.25) if (TYPES[c.type].wheelAt(c, [x, y])) { TYPES[c.type].wheel(c, 1, [x, y]); const hit = c.props[k] !== was; TYPES[c.type].wheel(c, -1, [x, y]); if (hit) { c.props[k] = was; return CLIP.world(c.x + x + 0.3, c.y + y + 1.2); } } })()"
RACK = "await H.example('%s', { scope: %s }); H.panel(false); H.A().settings.scopeH = 170; H.A().layoutPanels(); H.A().live?.();\n"


@clip('so-modular', RACK % ('A first patch', 'true') + "await H.fly([-6, -13, 84, 28], 0); await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.wait(1500)
    c.js("await H.fly([-3, -14, 50, 9], 1400)"); c.wait(500)
    p = c.page.evaluate(MODKNOB % ('eu_vcf:1', 'cut')); c.drag(p, (p[0], p[1] + 22), 1300, after=900)
    c.drag(p, (p[0], p[1] - 24), 1500, after=700)
    p = c.page.evaluate(MODKNOB % ('eu_vcf:1', 'res')); c.drag(p, (p[0] + 28, p[1]), 1100, after=1800)


@clip('so-drums', RACK % ('Four drums and a bass', 'false') + "await H.fly([-4, -11, 44, 12], 0); await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.wait(1200)
    cell = lambda i, k: c.page.evaluate("([i, k]) => { const c = CLIP.part('eu_trig:1'); return CLIP.world(c.x + (i - 7.5) * 1.6 + Math.floor(i / 4) * 0.4 - 0.6, c.y - 4.6 + 1.7 * k); }", [i, k])
    for i in (2, 6, 10, 14): c.tap(cell(i, 3), 520, after=420)
    c.tap(cell(8, 0), 650, after=2600)


@clip('so-inside', RACK % ('Inside a wavefolder', 'true') + "H.A().settings.scopeH = 250; H.A().layoutPanels(); await H.fly([-4, -13, 52, 7], 0); await H.sleep(2000);\n" + NO_TOAST)
def _(c):
    c.wait(700)
    p = c.part('pot:1'); c.move(p, 700); c.page.mouse.down(); c.wait(750); c.move((p[0], p[1] + 21), 1900); c.wait(900); c.move((p[0], p[1] - 4), 1900); c.page.mouse.up(); c.wait(1800)


# ---- The maths behind it ---------------------------------------------------------------------------------------
RLC = "await H.custom('RLC filter', (b) => { b.c('ac', 0, 0, { amp: 5, f: 1000 }); b.r(6, -4, 1000); b.c('inductor', 13, -4, { l: 0.1 }); b.c('capacitor', 19, 0, { c: 1e-7 }, 1); b.w(0, -2, 0, -4, 4, -4); b.w(8, -4, 11, -4); b.w(15, -4, 19, -4, 19, -2); b.gnd(0, 2, 19, 2); }, { sim: { dt: 5e-6, speed: 10, rate: 1e-4 } }); H.panel(false); await H.fly([-37, -13, 25, 9], 0); await H.sleep(500);\n"
CELL = "([r, q]) => { const p = Instruments.panels.get('__maths'), b = p.cv.getBoundingClientRect(), n = p.M.n, ac = p.M.ac, side = ac ? 66 : 62, gap = ac ? 14 : 20, w = (b.width - 16 - 2 * (side + gap)) / n, h = ac ? 36 : 26; return [b.left + 8 + (q + 0.5) * w, b.top + 22 + (r + 0.5) * h]; }"


def maths(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'The maths')"), 600, after=300)
    c.page.evaluate("() => { const r = Instruments.panels.get('__maths').root; r.style.transition = 'left 300ms, top 300ms'; r.style.left = '16px'; r.style.top = '70px'; }"); c.wait(900)


@clip('ma-matrix', RLC + NO_TOAST)
def _(c):
    maths(c)
    for q in ((0, 0), (1, 1), (1, 2), (2, 2)): c.move(c.page.evaluate(CELL, q), 650); c.wait(900)
    c.wait(500)


@clip('ma-equations', RLC + NO_TOAST)
def _(c):
    maths(c)
    c.tap(c.el("CLIP.text('.instr .seg button', 'Equations')"), 700, after=2600)
    c.tap(c.el("CLIP.text('.instr .seg button', 'Solving')"), 700, after=2400)


@clip('ma-complex', RLC + "H.A().settings.phasorForm = 'complex'; H.A().setAnalysis('phasor'); await H.sleep(500);\n" + NO_TOAST)
def _(c):
    maths(c)
    for q in ((1, 1), (2, 2)): c.move(c.page.evaluate(CELL, q), 650); c.wait(1000)
    c.tap(c.el("CLIP.text('.instr-tools .seg button, .instr .seg button', 'A∠φ')"), 700, after=1200)
    c.move(c.page.evaluate(CELL, (1, 1)), 650); c.wait(1800)


# ---- Results on the circuit, other programs --------------------------------------------------------------------
@clip('sc-phasor', "await H.custom('RC low-pass', (b) => { b.c('ac', 0, 0, { amp: 5, f: 200 }); b.c('resistor', 9, -6, { r: 1000 }); b.c('capacitor', 24, 0, { c: 1e-6 }, 1); b.gnd(0, 5, 24, 5); b.w(0, -2, 0, -6, 7, -6); b.w(11, -6, 24, -6, 24, -2); b.w(0, 2, 0, 5); b.w(24, 2, 24, 5); }); H.panel(false); H.fitTo(0.16, 0.92); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'AC phasors')"), 600, after=1900)
    c.move(c.part('capacitor:1', 60, 60), 700); c.wait(2000)


@clip('sv-kicad', "await H.example('555 oscillator');\n" + NO_TOAST)
def _(c):
    c.menu('export')
    c.wait(300)
    c.tap('[data-seg="format"] [data-value="kicad"]', 700, after=1400)
    c.tap('[data-seg="format"] [data-value="spice"]', 600, after=1500)


# ---- The Mega, the Pico and the ESP32 ---------------------------------------------------------------
# (a board of the ESP32's kind starts in a few seconds: a scene waits for what it is about to show)
ONLINE = "for (let i = 0; i < 120 && !H.A().circuit.components.some((c) => H.A().elOf(c)?.st.ip); i++) await H.sleep(250);\n"


def press(c, ref, ms=420, after=500):
    """A push button of the circuit, held long enough for its board to see it."""
    c.move(c.part(ref), 600)
    c.page.mouse.down(); c.wait(ms); c.page.mouse.up(); c.wait(after)


def in_page(c, text):
    """A link or a button of a board's own web page (it is in a frame), on the screen."""
    b = c.page.frame_locator('#np-frame').get_by_text(text, exact=True).first.bounding_box(timeout=15000)
    return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2


@clip('ar-mega', "await H.example('Step sequencer'); H.panel(false); await H.sleep(1200); await H.fly([-42, -4, 42, 47], 0); await H.sleep(2000); await H.fly([-42, -4, 42, 47], 0);\n" + NO_TOAST)
def _(c):
    c.wait(1200)
    for k in (2, 4, 7):
        press(c, f'button:{k}', 500, 700)
    c.wait(1800)


@clip('bd-pico', "await H.board('Pico dimmer', { low: '20%' }); await H.sleep(1500);\n" + QUIET)
def _(c):
    c.wait(700)
    pick(c, '500', '90')
    c.tap('#cd-upload', 600, after=1500)
    c.move(c.part('pico:1', 0, 40), 700); c.wait(2600)


@clip('bd-prompt', "await H.board('Pico dimmer', { low: '46%' }); await H.sleep(1500);\n" + QUIET)
def _(c):
    c.tap('#code [data-value="serial"]', 600, after=900)
    c.tap('#cd-stop', 600, after=900)
    c.tap('#cd-line', 500, after=200)
    c.type('knob.read_u16()', delay=60); c.key('Enter'); c.wait(1300)
    c.type('led.duty_u16(0)', delay=60); c.key('Enter'); c.wait(1700)


@clip('bd-dac', "await H.example('ESP32 waveforms', { scope: true }); H.panel(false); await H.sleep(200); H.A().editor.fit(false); H.fly([-19, -8, 13, 8], 0); for (let i = 0; i < 100 && !(H.A().sim.t > 0.6); i++) await H.sleep(250); await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.wait(900)
    c.move(c.part('esp32:1', -30, 30), 700)
    c.wait(3600)


# ---- Wi-Fi and Bluetooth ----------------------------------------------------------------------------
@clip('wf-page', "await H.example('ESP32 web switch');\n" + ONLINE + "await H.sleep(2500); H.fitTo(0.29, 0.97); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.tap(c.part('esp32:1', 0, 40), 700, after=700)
    c.tap(c.text('#inspector button', 'Web page'), 700, after=300)
    at = in_page(c, 'On'); c.wait(700)
    c.tap(at, 700, after=300)
    c.page.frame_locator('#np-frame').get_by_text('on', exact=True).first.wait_for(timeout=15000); c.wait(700)
    c.tap('#netpage [data-close]', 600, after=2000)


@clip('wf-internet', "await H.example('Outdoor thermometer');\n" + "for (let i = 0; i < 160 && !H.byText('button', 'Allow')?.offsetParent; i++) await H.sleep(250);\nH.fitTo(0.29, 0.97); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.wait(900)
    c.tap(c.el("[...document.querySelectorAll('button')].find((e) => e.offsetParent && e.textContent.trim() === 'Allow')"), 800, after=600)
    c.page.wait_for_function("Lan.log.some(([, s]) => /200/.test(s))", timeout=30000)
    c.move(c.part('oled:1', 0, 90), 700); c.wait(2600)


@clip('wf-now', "await H.example('ESP-NOW remote'); H.panel(false); H.fitTo(0.03, 0.97); await H.sleep(9000);\n" + NO_TOAST)
def _(c):
    c.wait(400)
    press(c, 'button:1', 700, 2300)
    press(c, 'button:1', 700, 2300)


@clip('wf-module', "await H.example('Wi-Fi thermometer');\n" + ONLINE + "await H.sleep(2500);\n" + NO_TOAST)
def _(c):
    c.tap(c.part('wifimodule:1'), 700, after=700)
    c.tap(c.text('#inspector button', 'Web page'), 700, after=300)
    at = in_page(c, 'On'); c.wait(700)
    c.tap(at, 700, after=300)
    c.page.frame_locator('#np-frame').get_by_text('The light is on.').first.wait_for(timeout=20000); c.wait(700)
    c.tap('#netpage [data-close]', 600, after=1800)


# ---- Sweeps of a value, Monte Carlo, and circuits from other programs -------------------------------
AS_TIME = "H.A().closeSheets(); await H.sleep(300); H.A().setAnalysis('tran'); await H.sleep(500);\n"


def over_plot(c, sel='#analysis canvas', n=0):
    b = c.page.evaluate("([s, n]) => { const r = [...document.querySelectorAll(s)].filter((e) => e.offsetParent)[n].getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", [sel, n])
    c.hover([(b[0] + b[2] * k, b[1] + b[3] * 0.5) for k in (0.2, 0.45, 0.7, 0.5)], 2600)


@clip('sc-sweep', "await H.example('Damping, step by step'); await H.sleep(800);\n" + AS_TIME + NO_TOAST)
def _(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'Parameter sweep')"), 600, after=2200)
    over_plot(c); c.wait(900)


@clip('sc-monte', "await H.example('Two hundred filters'); await H.sleep(800);\n" + AS_TIME + NO_TOAST)
def _(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'Monte Carlo')"), 600, after=1800)
    over_plot(c); c.wait(300)
    for _ in range(13):
        c.js("H.$('#analysis .instr-body').scrollTop += 42"); c.wait(35)
    c.wait(2600)


NETLIST = """* A two-stage amplifier
V1 vcc 0 9
Vin in 0 SIN(0 0.01 1k)
C1 in b1 1u
R1 vcc b1 100k
R2 b1 0 22k
R3 vcc c1 4.7k
R4 e1 0 1k
Q1 c1 b1 e1 2N3904
C2 c1 b2 1u
R5 vcc b2 100k
R6 b2 0 22k
R7 vcc c2 4.7k
R8 e2 0 1k
Q2 c2 b2 e2 2N3904
C3 c2 out 1u
R9 out 0 10k
.model 2N3904 NPN(IS=6.73f BF=416 VAF=74 CJE=4.5p CJC=3.6p TF=301p)
.end
"""


@clip('sv-import', BLANK)
def _(c):
    c.tap('#btn-menu', 450, after=350)
    c.move('[data-act="import"]', 500); c.wait(400)
    with c.page.expect_file_chooser() as fc:
        c.page.mouse.down(); c.wait(90); c.page.mouse.up()
    fc.value.set_files({'name': 'Two-stage amplifier.cir', 'mimeType': 'text/plain', 'buffer': NETLIST.encode()})
    c.wait(2400)
    c.js("H.A().editor.fit(true)"); c.wait(1800)


# ---- Signals and control ------------------------------------------------------------------------------
def value(c, key, text, after=300):
    """Type a value into a field of the parameters."""
    c.tap(f'#insp .irow[data-key="{key}"] input', 600, after=150); c.key('Control+A'); c.wait(150)
    c.type(text, delay=130); c.key('Enter'); c.wait(after)


@clip('ct-loop', "await H.example('PID control loop', { scope: true }); H.panel(true); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    c.tap(c.part('sigpid:1'), 600, after=400)
    value(c, 'ki', '0'); value(c, 'kd', '0')
    c.tap('#btn-reset', 600, after=2600)
    value(c, 'ki', '2.5'); value(c, 'kd', '1')
    c.tap('#btn-reset', 600, after=4200)


def analysis_view(c, name, after=1300):
    c.tap(c.el("document.querySelector('#analysis .instr-body button.dd, #analysis .instr-body [aria-haspopup]')"), 600, after=400)
    c.tap(c.el(f"CLIP.text('#pick-menu .mi', {name!r})"), 500, after=after)


@clip('ct-margins', "await H.example('How far from swinging'); await H.sleep(700);\nH.A().closeSheets(); await H.sleep(300); H.A().analysisCfg().ctlView = 'step'; H.A().setAnalysis('tran'); await H.sleep(500);\n" + NO_TOAST)
def _(c):
    c.tap('#btn-mode', 600, after=500)
    c.tap(c.el("CLIP.text('#mode-menu .mi', 'Loop analysis')"), 600, after=1500)
    analysis_view(c, 'Bode'); analysis_view(c, 'Nyquist'); analysis_view(c, 'Root locus', 2200)


@clip('ct-spectrum', "const ex = EXAMPLES.find((e) => e.name === 'Spectrum of a noisy signal'); await H.example(ex.name, { scope: true }); H.panel(false); if (H.$('#scope-spec').getAttribute('aria-pressed') === 'true') H.$('#scope-spec').click(); H.A().editor.fit(false); await H.sleep(300); H.zoom(1.6); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.wait(1700)
    c.tap('#scope-spec', 700, after=1500)
    b = c.page.evaluate("() => { const r = document.querySelector('#scope-canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    c.hover([(b[0] + b[2] * k, b[1] + b[3] * 0.45) for k in (0.15, 0.29, 0.6)], 2200); c.wait(1300)


# ---- PLC ------------------------------------------------------------------------------------------------
def plc(name, view='ladder', x1=0.5, start=''):
    return f"await H.example({name!r}); H.panel(false); {start} H.A().openPlc(CLIP.part('plc:1')); await H.sleep(500); H.$('[data-seg=\"plcview\"] [data-value=\"{view}\"]').click(); await H.sleep(300); H.fitTo(0.015, {x1}, 2); await H.sleep(500);\n" + NO_TOAST


@clip('pl-ladder', "await H.example('Start and stop'); H.panel(false); H.fitTo(0.015, 0.5, 2); await H.sleep(400);\n" + NO_TOAST)
def _(c):
    c.dbl(c.part('plc:1'), 700, after=1000)
    c.js('H.fitTo(0.015, 0.5, 2)'); c.wait(400)
    c.move(c.part('button:1'), 700); c.page.mouse.down(); c.wait(700); c.page.mouse.up(); c.wait(1900)
    c.move(c.part('button:2'), 600); c.page.mouse.down(); c.wait(600); c.page.mouse.up(); c.wait(1500)


@clip('pl-edit', plc('Stairway light'))
def _(c):
    c.tap(c.el("document.querySelector('#plc-body [data-p=\"l0.o\"]')"), 700, after=600)
    c.tap(c.el("[...document.querySelectorAll('#plc-props label')].find((l) => l.textContent.trim() === 'Time').querySelector('input')"), 600, after=200)
    c.key('Control+A'); c.wait(200); c.type('2s', delay=200); c.key('Enter'); c.wait(500)
    c.tap('#plc-tools [data-tab="I"]', 600, after=600)
    c.drag(c.el("[...document.querySelectorAll('#plc-table .ft')].find((r) => r.textContent.includes('I0.1')).querySelectorAll('.chip')[1]"), c.el("document.querySelector('#plc-body [data-p=\"l0.1\"]')"), 1100, after=900)
    c.tap('#plc-tools [data-tab="I"]', 500, after=400)
    c.move(c.part('button:1'), 800); c.page.mouse.down(); c.wait(500); c.page.mouse.up(); c.wait(3300)


# The lamp made to flash: a block dragged onto the sheet, then joined to its neighbours, while it runs.
@clip('pl-fbd', plc('Start and stop, in FBD', 'fbd', x1=0.47))
def _(c):
    pin = lambda side, b, k: c.el(f"document.querySelector('#plc-body [data-pin=\"{side}|{b}|{k}\"]')")
    c.move(c.part('button:1'), 700); c.page.mouse.down(); c.wait(500); c.page.mouse.up(); c.wait(1500)
    c.tap('#plc-tools [data-grp="FBD"]', 600, after=500)
    b = c.page.evaluate("() => { const q = document.querySelector('#plc-body [data-b=\"B02\"]').getBoundingClientRect(); return [q.left + q.width / 2, q.bottom + 75]; }")
    c.drag(c.el("document.querySelector('#plc-tools [data-add=\"timli\"]')"), b, 1100, after=1300)
    new = c.page.evaluate("() => [...document.querySelectorAll('#plc-body [data-b]')].map((e) => e.dataset.b).sort().pop()")
    c.key('Escape'); c.wait(500)
    c.drag(pin('o', 'B02', 0), pin('i', new, 0), 900, after=500)
    c.drag(pin('o', new, 0), pin('i', 'B04', 0), 1100, after=600)
    c.move(c.part('lamp:1'), 700); c.wait(4200)


@clip('pl-states', plc('Traffic lights', 'states', start='H.A().resetSim?.();'))
def _(c):
    c.wait(500)
    c.js("const m = CLIP.part('m_cross:1'), ed = H.A().editor, k = 19; ed.animateTo(k, 270 - m.x * k, 330 - m.y * k, true)"); c.wait(900)
    p = c.page.evaluate("() => { const m = CLIP.part('m_cross:1'); return CLIP.world(m.x + 6.6, m.y + 6.6); }")
    c.move(p, 800); c.page.mouse.down(); c.wait(500); c.page.mouse.up()
    c.move((p[0] - 60, p[1] + 60), 500); c.wait(8000)


@clip('pl-machines', "await H.example('Lift for three floors'); H.panel(false); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    def call(n):
        p = c.page.evaluate("(y) => { const m = CLIP.part('m_lift:1'); return CLIP.world(m.x + 3.4, m.y + liftBtnY({ ...defaultProps('m_lift'), ...m.props }, y)); }", n - 1)
        c.move(p, 700); c.page.mouse.down(); c.wait(450); c.page.mouse.up()
    c.wait(400); call(3); c.wait(700); call(2)
    c.move((560, 540), 700); c.wait(8200)


# The five stations in a row, some parts already on their way; the camera goes along with them.
@clip('pl-mps', "await H.example('The whole MPS line'); H.panel(false); const T = () => H.A().sim.t, el = () => H.A().net.elements.find((e) => e.type === 'mps1'); H.A().setRunning(false); for (let n = 0, more = [16, 0, 4, 2, 1, 5, 0, 2]; n < 200 && T() < 29; n++) { if (more.length && T() > more[0]) { el().st.mag.push(...more.slice(1)); more = []; } for (let k = 0; k < 300; k++) H.A().sim.step(); await H.sleep(0); } H.A().setRunning(true); await H.fly([-27, -15, 79, 17], 0);\n" + NO_TOAST, quality=58, fps=12)
def _(c):
    c.move((560, 560), 400); c.wait(4200)
    c.js("await H.fly([77, -15, 183, 17], 2400)"); c.wait(4600)
    c.js("await H.fly([129, -15, 235, 17], 1800)"); c.wait(3800)


# ---- Three-phase power ------------------------------------------------------------------------------------
@clip('pw-motor', "await H.example('Starting a motor', { scope: true }); H.panel(false); H.A().editor.fit(false);\n" + NO_TOAST)
def _(c):
    c.tap('#btn-reset', 700, after=300)
    c.move(c.part('im3:1', 0, 70), 800); c.wait(5200)


@clip('pw-short', "await H.example('A short circuit', { scope: true }); H.panel(false); H.A().settings.scopeH = 190; H.A().layoutPanels(); await H.sleep(300); H.A().editor.fit(false); await H.sleep(300); H.zoom(1.35); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.tap('#btn-reset', 700, after=300)
    c.move(c.part('fault3:1', -60, 40), 800); c.wait(5200)


@clip('pw-phasor', "await H.example('Phasors of a three-phase load'); H.panel(false); H.A().editor.fit(false); await H.sleep(300);\n" + NO_TOAST)
def _(c):
    c.wait(500)
    c.tap('#res-table', 800, after=900)
    for _ in range(12):
        c.js("H.$('#analysis .instr-body').scrollTop += 9"); c.wait(30)
    c.wait(900)
    c.tap(c.el("CLIP.text('#analysis button', 'Tip to tail')"), 700, after=1700)
    for k in ('Z1 · I1', 'Z1 · I2', 'Z1 · I3'):
        c.tap(c.el(f"CLIP.text('#analysis .ph-pick button', {k!r})"), 450, after=350)
    c.wait(1300)


# What a board's pins can do, under the mouse.
@clip('re-pins', "await H.board('Blink', { open: false }); H.fitTo(0.05, 0.95, 1.5); await H.sleep(500);\n" + QUIET)
def _(c):
    n = c.page.evaluate("() => { const u = CLIP.part('uno:1'), T = termPos(u); return ['D13', 'D9', 'D1', 'A4'].map((w) => T.findIndex((q, k) => termName(u, k) === w)); }")
    for k in n:
        c.move(c.term('uno:1', k), 800); c.wait(1700)
