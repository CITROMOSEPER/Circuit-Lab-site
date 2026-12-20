/* Runs inside the Circuit Lab app (see shots.py): sets up each tutorial scene with the app's own
   circuits and windows, then draws red circles and arrows over what to tap (as the Whiteboard site's). */
window.H = (() => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const $ = (s) => document.querySelector(s);
  const A = () => window.app;
  const dark = () => document.documentElement.dataset.theme === 'dark';

  function rect(t) {
    if (Array.isArray(t)) return { x: t[0], y: t[1], w: t[2] || 0, h: t[3] || 0 };
    const e = typeof t === 'string' ? $(t) : t;
    const r = e.getBoundingClientRect();
    return { x: r.left, y: r.top, w: r.width, h: r.height };
  }
  /* The first element matching sel whose text (trimmed) is, or starts with, text. */
  const byText = (sel, text) => [...document.querySelectorAll(sel)].find((e) => e.textContent.trim() === text)
    || [...document.querySelectorAll(sel)].find((e) => e.textContent.trim().startsWith(text));

  /* An example circuit by its name, running, fitted to the room the panels leave. */
  /* A circuit of the scene's own: build(b) puts it together with the examples' builder (js/examples.js), and may
     return { traces } for the oscilloscope. */
  const custom = (name, build, o) => example(name, o, () => { const b = builder(), r = build(b) || {}; return b.done({ dt: 1e-5, speed: 20 }, { timeDiv: 0.002, traces: r.traces || [] }); });
  async function example(name, { scope = false } = {}, build = null) {
    const ex = build ? { name, build } : EXAMPLES.find((x) => x.name === name);
    A().loadExample(ex); await sleep(900);
    if (!!A().settings.scope !== scope) A().toggleScope(scope);
    await sleep(300);
    A().editor.fit(false); await sleep(400);
    $('#toast').classList.remove('on');
  }
  /* Zoom the view by k around the middle of the room the panels leave. */
  function zoom(k) {
    const ed = A().editor, ins = A().insets();
    const cx = ins.left + (ed.W - ins.left - ins.right) / 2, cy = ins.top + (ed.H - ins.top - ins.bottom) / 2;
    ed.animateTo(ed.scale * k, cx - (cx - ed.ox) * k, cy - (cy - ed.oy) * k, false);
  }
  /* Select parts, as a tap would: by their names (R1, Q2…) or as type:n ('resistor:2', the second one). */
  async function select(...names) {
    const seen = {};
    const ids = A().circuit.components.filter((c) => { seen[c.type] = (seen[c.type] || 0) + 1; return names.includes(c.name) || names.includes(`${c.type}:${seen[c.type]}`); }).map((c) => c.id);
    A().editor.sel = new Set(ids); A().selectionChanged(); await sleep(350);
  }
  const menu = async (act) => { $('#btn-menu').click(); await sleep(300); if (act) { $(`[data-act="${act}"]`).click(); await sleep(500); } };

  /* ---- Marks ---------------------------------------------------------------- */
  const RED = '#ff3b30';
  let svg = null;
  function layer() {
    if (svg) return svg;
    svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('style', 'position:fixed;inset:0;width:100vw;height:100vh;z-index:9999;pointer-events:none;overflow:visible');
    document.body.appendChild(svg);
    return svg;
  }
  function path(d, w) {
    layer();
    const halo = document.createElementNS(svg.namespaceURI, 'path');
    halo.setAttribute('d', d); halo.setAttribute('fill', 'none'); halo.setAttribute('stroke', dark() ? 'rgba(0,0,0,0.45)' : 'rgba(255,255,255,0.75)');
    halo.setAttribute('stroke-width', w + 4); halo.setAttribute('stroke-linecap', 'round'); halo.setAttribute('stroke-linejoin', 'round');
    const p = document.createElementNS(svg.namespaceURI, 'path');
    p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', RED);
    p.setAttribute('stroke-width', w); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round');
    layer().append(halo, p);
  }
  /* A loose loop around a target, drawn like a marker: a little more than once round, slightly uneven. */
  function ring(t, pad = 10, seed = 1) {
    const r = rect(t), cx = r.x + r.w / 2, cy = r.y + r.h / 2, rx = r.w / 2 + pad, ry = r.h / 2 + pad;
    let d = '', a0 = -2.2 + seed * 0.3;
    for (let i = 0; i <= 64; i++) {
      const a = a0 + (i / 64) * Math.PI * 2.18, k = 1 + 0.045 * Math.sin(a * 3 + seed) + 0.03 * (i / 64);
      d += (i ? 'L' : 'M') + (cx + Math.cos(a) * rx * k).toFixed(1) + ' ' + (cy + Math.sin(a) * ry * k).toFixed(1);
    }
    path(d, 4);
    return { cx, cy, rx: rx * 1.03, ry: ry * 1.03 };
  }
  /* A curved arrow from a point to the edge of a target (or a point). */
  function arrow(from, to, bend = 0.25) {
    let tx, ty;
    if (Array.isArray(to) && to.length === 2) [tx, ty] = to;
    else {
      const r = rect(to), cx = r.x + r.w / 2, cy = r.y + r.h / 2, dx = from[0] - cx, dy = from[1] - cy;
      const rx = r.w / 2 + 18, ry = r.h / 2 + 18, k = 1 / Math.sqrt((dx * dx) / (rx * rx) + (dy * dy) / (ry * ry));
      tx = cx + dx * k; ty = cy + dy * k;
    }
    const [fx, fy] = from, mx = (fx + tx) / 2, my = (fy + ty) / 2, nx = -(ty - fy) * bend, ny = (tx - fx) * bend;
    const qx = mx + nx, qy = my + ny;
    path(`M${fx} ${fy} Q${qx} ${qy} ${tx} ${ty}`, 4.5);
    const ang = Math.atan2(ty - qy, tx - qx), L = 16;
    path(`M${tx - L * Math.cos(ang - 0.45)} ${ty - L * Math.sin(ang - 0.45)} L${tx} ${ty} L${tx - L * Math.cos(ang + 0.45)} ${ty - L * Math.sin(ang + 0.45)}`, 4.5);
  }
  const centre = (t) => { const r = rect(t); return [r.x + r.w / 2, r.y + r.h / 2]; };
  return { sleep, $, A, dark, rect, byText, example, custom, zoom, select, menu, ring, arrow, centre };
})();
