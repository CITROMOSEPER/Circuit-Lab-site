/* Runs inside the Circuit Lab app while (the Whiteboard site's, with Circuit Lab's helpers at the end) a clip is recorded (see clips.py), after shots.js.
   A visible cursor follows the real (Playwright-driven) mouse: a soft dot that presses in and sends
   out a ripple on each tap, so a viewer can see where to tap and what to drag. */
(() => {
  const css = document.createElement('style');
  css.textContent = `
    #clip-cursor { position: fixed; left: 0; top: 0; width: 26px; height: 26px; margin: -13px 0 0 -13px; border-radius: 50%;
      background: rgba(20, 20, 24, 0.28); border: 2.5px solid rgba(255, 255, 255, 0.95); box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
      z-index: 100000; pointer-events: none; transition: transform 120ms ease, background-color 120ms ease, opacity 200ms ease; opacity: 0; }
    #clip-cursor.on { opacity: 1; }
    #clip-cursor.down { transform: scale(0.72); background: rgba(26, 107, 255, 0.55); }
    .clip-ripple { position: fixed; width: 26px; height: 26px; margin: -13px 0 0 -13px; border-radius: 50%; border: 3px solid rgba(26, 107, 255, 0.85);
      z-index: 99999; pointer-events: none; animation: clip-ripple 520ms ease-out forwards; }
    @keyframes clip-ripple { from { transform: scale(0.6); opacity: 1; } to { transform: scale(2.6); opacity: 0; } }`;
  document.head.appendChild(css);
  const c = document.createElement('div');
  c.id = 'clip-cursor';
  document.body.appendChild(c);
  const at = (e) => { c.style.transform = ''; c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; c.classList.add('on'); };
  addEventListener('pointermove', at, true);
  addEventListener('pointerdown', (e) => {
    at(e); c.classList.add('down');
    const r = document.createElement('div'); r.className = 'clip-ripple'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    document.body.appendChild(r); setTimeout(() => r.remove(), 600);
  }, true);
  addEventListener('pointerup', () => c.classList.remove('down'), true);
  window.CLIP = {
    hide: () => c.classList.remove('on'),
    /* While a tool shows its own pointer (the laser), the cursor dot stays out of the way. */
    quiet: (on) => { c.style.visibility = on ? 'hidden' : ''; },
    /* The centre of an element (a selector or an element), for the mouse to go to. */
    at: (t, dx = 0, dy = 0) => { const e = typeof t === 'string' ? document.querySelector(t) : t; const r = e.getBoundingClientRect(); return [r.left + r.width / 2 + dx, r.top + r.height / 2 + dy]; },
    /* Circuit Lab: a point of the board (world units) on the screen. */
    world: (x, y) => { const ed = app.editor; return [x * ed.scale + ed.ox, y * ed.scale + ed.oy]; },
    /* A part, by its name (R1) or as type:n ('resistor:2'): itself. */
    part: (ref) => {
      const seen = {};
      return app.circuit.components.find((c) => { seen[c.type] = (seen[c.type] || 0) + 1; return c.name === ref || `${c.type}:${seen[c.type]}` === ref; });
    },
    /* The middle of a part on the screen, nudged by (dx, dy) screen pixels. */
    partAt: (ref, dx = 0, dy = 0) => { const b = worldBox(CLIP.part(ref)); const p = CLIP.world((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); return [p[0] + dx, p[1] + dy]; },
    /* A part's terminal k on the screen. */
    term: (ref, k) => { const t = termPos(CLIP.part(ref))[k]; return CLIP.world(t[0], t[1]); },
    /* The first element matching sel whose text is, or starts with, text. */
    text: (sel, text) => [...document.querySelectorAll(sel)].find((e) => e.textContent.trim() === text) || [...document.querySelectorAll(sel)].find((e) => e.textContent.trim().startsWith(text)),
  };
})();
