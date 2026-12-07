// Bilingual header and ES/EN switch: real-browser checks.
//
//   node docs/design/tests/header_language.mjs            (chromium)
//   QR_BROWSER=firefox node docs/design/tests/header_language.mjs
//   QR_BROWSER=webkit  node docs/design/tests/header_language.mjs
//
// Optional: QR_PLAYWRIGHT (path to the playwright package), QR_EXECUTABLE (browser
// binary), QR_FONT (local Manrope[wght].ttf, served in place of Google Fonts),
// QR_OUT (evidence folder, default /tmp/qr-header-evidence), QR_QUICK=1 (fewer sizes),
// QR_BASE_URL (test a deployed site, e.g. https://quorumrisk.co, instead of this checkout).
// Every external request other than Google Fonts (and QR_BASE_URL) is blocked.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const pw = require(process.env.QR_PLAYWRIGHT || 'playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const BROWSER = process.env.QR_BROWSER || 'chromium';
const OUT = process.env.QR_OUT || '/tmp/qr-header-evidence';
const FONT = process.env.QR_FONT ? fs.readFileSync(process.env.QR_FONT) : null;
const BASE = (process.env.QR_BASE_URL || '').replace(/\/$/, '');
fs.mkdirSync(OUT, { recursive: true });

const PAIRS = [
  ['/', '/en/'], ['/chequeo/', '/en/chequeo/'], ['/prediccion-de-mora/', '/en/prediccion-de-mora/'],
  ['/recuperacion-de-cartera-morosa/', '/en/recuperacion-de-cartera-morosa/'],
  ['/diagnostico-y-tablero-de-cartera/', '/en/diagnostico-y-tablero-de-cartera/'],
  ['/auditoria-de-modelos/', '/en/auditoria-de-modelos/'], ['/casos/alerta-temprana/', '/en/casos/alerta-temprana/'],
  ['/casos/recuperacion-de-cartera/', '/en/casos/recuperacion-de-cartera/'], ['/privacidad/', '/en/privacidad/'],
];
const INFO = PAIRS.filter(([es]) => es !== '/chequeo/');
const ALL_SIZES = [[1920, 1080], [1728, 864], [1536, 864], [1440, 900], [1366, 768], [1280, 720], [1152, 648], [1024, 768],
  [820, 1180], [768, 1024], [430, 932], [390, 844], [375, 812], [360, 800], [320, 568],
  [1180, 820], [932, 430], [844, 390], [568, 320], [1000, 700], [700, 900], [500, 900], [460, 800]];
const SIZES = process.env.QR_QUICK ? [[1440, 900], [1024, 768], [390, 844], [320, 568]] : ALL_SIZES;
const LIVE_SIZES = [[1440, 900], [1280, 720], [1024, 768], [768, 1024], [390, 844], [320, 568]];

let checks = 0; const failures = [];
const check = (ok, label) => { checks++; if (!ok) { failures.push(label); console.log('FAIL', label); } return ok; };

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.json': 'application/json' };
function serve(root) {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const u = new URL(req.url, 'http://x'); const p = decodeURIComponent(u.pathname);
      let f = path.join(root, p);
      if (!f.startsWith(root)) { res.writeHead(403); return res.end(); }
      try {
        if (fs.statSync(f).isDirectory()) {
          if (!p.endsWith('/')) { res.writeHead(301, { Location: p + '/' + u.search }); return res.end(); }
          f = path.join(f, 'index.html');
        }
        const body = fs.readFileSync(f);
        res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(body);
      } catch { res.writeHead(404, { 'Content-Type': 'text/html' }); res.end('<!doctype html><title>404</title>'); }
    });
    srv.listen(0, '127.0.0.1', () => resolve({ srv, origin: `http://127.0.0.1:${srv.address().port}` }));
  });
}

async function newContext(browser, opts) {
  const ctx = await browser.newContext({ deviceScaleFactor: 1, ...opts });
  await ctx.route('**/*', (r) => {
    const u = new URL(r.request().url());
    if (u.hostname === '127.0.0.1' || (BASE && u.origin === BASE)) return r.continue();
    if (u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') {
      if (!FONT) return r.continue();
      if (u.hostname === 'fonts.googleapis.com') return r.fulfill({ status: 200, contentType: 'text/css', body: "@font-face{font-family:'Manrope';font-style:normal;font-weight:200 800;font-display:swap;src:url(https://fonts.gstatic.com/s/manrope/local.ttf) format('truetype')}" });
      return r.fulfill({ status: 200, contentType: 'font/ttf', body: FONT, headers: { 'Access-Control-Allow-Origin': '*' } });
    }
    return r.abort();
  });
  return ctx;
}
const settle = (page) => page.evaluate(async () => { await document.fonts.ready; await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); });

// Geometry of every visible header part, keyed by role.
const GEOMETRY = () => {
  const out = {}; const h = document.querySelector('.site-header');
  const box = (e) => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; };
  const vis = (e) => e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  out.header = box(h);
  const q = (k, s) => { const e = h.querySelector(s); if (vis(e)) out[k] = box(e); };
  q('logo', '.logo'); q('menu', '.mobile-nav summary'); q('switch', '.language-switch'); q('cta', '.header-cta'); q('indicatorTrack', '.language-switch');
  h.querySelectorAll('.nav > a').forEach((a, i) => { if (vis(a)) out['nav' + i] = box(a); });
  h.querySelectorAll('.language-switch a').forEach((a) => { if (vis(a)) out['lang-' + a.hreflang] = box(a); });
  return out;
};
// Overlaps, clipping, truncation and overflow inside the header.
const HEADER_HEALTH = () => {
  const h = document.querySelector('.site-header');
  const items = [...h.querySelectorAll('.logo, .nav > a, .mobile-nav summary, .language-switch, .header-cta')].filter((e) => e.getClientRects().length);
  const r = items.map((e) => e.getBoundingClientRect());
  const overlaps = [];
  for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
    const a = r[i], b = r[j];
    if (a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5) overlaps.push(items[i].className + ' x ' + items[j].className);
  }
  const outside = items.filter((e, i) => r[i].left < -0.5 || r[i].right > innerWidth + 0.5).map((e) => e.className);
  const truncated = [...h.querySelectorAll('.nav > a, .mobile-nav summary, .header-cta, .language-switch a, .logo-text')]
    .filter((e) => e.getClientRects().length && (e.scrollWidth > e.clientWidth + 1)).map((e) => e.className || e.textContent);
  const ctaLines = (() => { const c = h.querySelector('.header-cta'); const range = document.createRange(); range.selectNodeContents(c); return new Set([...range.getClientRects()].map((x) => Math.round(x.top))).size; })();
  const options = [...h.querySelectorAll('.language-switch a')].filter((a) => a.getBoundingClientRect().width > 20).length;
  return { overlaps, outside, truncated, ctaLines, options, overflow: document.documentElement.scrollWidth - innerWidth };
};
// Click or tap at the element centre. locator.click() may scroll the page to reveal
// a sticky element, which would move the reading position under test.
async function press(page, selector, touch) {
  const b = await page.locator(selector).boundingBox();
  if (touch) await page.touchscreen.tap(b.x + b.width / 2, b.y + b.height / 2);
  else await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
}
const near = (a, b, tol = 1) => Object.keys(a).length === Object.keys(b).length &&
  Object.keys(a).every((k) => b[k] && a[k].every((v, i) => Math.abs(v - b[k][i]) <= tol));
const diff = (a, b) => Object.keys({ ...a, ...b }).filter((k) => !a[k] || !b[k] || a[k].some((v, i) => Math.abs(v - b[k][i]) > 1)).join(',');

const { srv, origin } = BASE ? { srv: { close() {} }, origin: BASE } : await serve(ROOT);
const launchOpts = { args: BROWSER === 'chromium' ? ['--no-sandbox'] : [] };
if (process.env.QR_EXECUTABLE) launchOpts.executablePath = process.env.QR_EXECUTABLE;
const browser = await pw[BROWSER].launch(launchOpts);
const consoleErrors = [];
const watch = (page) => {
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(`${page.url()} ${m.text()}`); });
  page.on('pageerror', (e) => consoleErrors.push(`${page.url()} ${e.message}`));
};

// 1. Full loads: identical header geometry ES/EN, nothing overlaps, both languages visible.
// With QR_SHEET=1 a contact sheet of headers and first screens is printed to the log
// (base64 JPEG between EVIDENCE markers) for visual review of each engine.
const rows = []; const sheet = [];
const SHEET_SIZES = ['1440x900', '1024x768', '390x844', '320x568'];
const SHEET_PAGES = ['/', '/en/', '/casos/alerta-temprana/', '/en/casos/alerta-temprana/'];
for (const [w, h] of SIZES) {
  const ctx = await newContext(browser, { viewport: { width: w, height: h }, reducedMotion: 'reduce' });
  const page = await ctx.newPage(); watch(page);
  for (const [es, en] of PAIRS) {
    const g = {}, health = {};
    for (const p of [es, en]) {
      await page.goto(origin + p); await settle(page);
      g[p] = await page.evaluate(GEOMETRY); health[p] = await page.evaluate(HEADER_HEALTH);
      if (process.env.QR_SHEET && SHEET_SIZES.includes(`${w}x${h}`) && SHEET_PAGES.includes(p)) {
        sheet.push({ label: `${w}x${h} ${p}`, png: await page.screenshot({ clip: { x: 0, y: 0, width: w, height: Math.ceil(g[p].header[3]) + 12 } }) });
        if (p === '/' || p === '/en/') sheet.push({ label: `${w}x${h} ${p} first screen`, png: await page.screenshot() });
      }
      const k = `${w}x${h} ${p}`; const x = health[p];
      check(x.overlaps.length === 0, `${k} header overlap ${x.overlaps}`);
      check(x.outside.length === 0, `${k} header item outside viewport ${x.outside}`);
      check(x.truncated.length === 0, `${k} truncated label ${x.truncated}`);
      check(x.options === 2, `${k} both languages visible`);
      check(x.overflow <= 0, `${k} horizontal overflow ${x.overflow}`);
      check(x.ctaLines === 1, `${k} header CTA on one line`);
    }
    const same = near(g[es], g[en]);
    check(same, `${w}x${h} ${es} header geometry ES/EN (${diff(g[es], g[en])})`);
    rows.push({ size: `${w}x${h}`, page: es, header: g[es].header, same });
  }
  await ctx.close();
}
console.log(`geometry: ${rows.length} page pairs compared`);

// 2. Live switch on informational pages: same document, same geometry, correct URL, metadata and content.
const STATIC = async (page, p) => { await page.goto(origin + p); await settle(page); return page.evaluate(() => ({
  lang: document.documentElement.lang, title: document.title,
  canonical: document.querySelector('link[rel=canonical]').href,
  description: document.querySelector('meta[name=description]')?.content,
  og: [...document.querySelectorAll('meta[property^="og:"]')].map((m) => m.getAttribute('property') + '=' + m.content).join('|'),
  alternates: [...document.querySelectorAll('link[rel=alternate][hreflang]')].map((l) => l.hreflang + '=' + l.href).join('|'),
  ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => s.textContent).join('|'),
  header: document.querySelector('.site-header').textContent.replace(/\s+/g, ' ').trim(),
  main: document.querySelector('main').textContent.replace(/\s+/g, ' ').trim(),
  footer: document.querySelector('footer').textContent.replace(/\s+/g, ' ').trim(),
})); };
const CURRENT = (page) => page.evaluate(() => ({
  lang: document.documentElement.lang, title: document.title,
  canonical: document.querySelector('link[rel=canonical]').href,
  description: document.querySelector('meta[name=description]')?.content,
  og: [...document.querySelectorAll('meta[property^="og:"]')].map((m) => m.getAttribute('property') + '=' + m.content).join('|'),
  alternates: [...document.querySelectorAll('link[rel=alternate][hreflang]')].map((l) => l.hreflang + '=' + l.href).join('|'),
  ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => s.textContent).join('|'),
  header: document.querySelector('.site-header').textContent.replace(/\s+/g, ' ').trim(),
  main: document.querySelector('main').textContent.replace(/\s+/g, ' ').trim(),
  footer: document.querySelector('footer').textContent.replace(/\s+/g, ' ').trim(),
}));
const settledSwitch = (page, lang) => page.waitForFunction((l) => document.documentElement.lang === l && !document.querySelector('.language-switch[aria-busy]') && !document.documentElement.matches(':active-view-transition'), lang, { timeout: 8000 }).catch(() =>
  page.waitForFunction((l) => document.documentElement.lang === l && !document.querySelector('.language-switch[aria-busy]'), lang, { timeout: 8000 }));

{
  const ctx = await newContext(browser, { viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  const ref = await ctx.newPage();
  const expected = {};
  for (const [es, en] of INFO) { expected[es] = await STATIC(ref, es); expected[en] = await STATIC(ref, en); }
  await ctx.close();
  for (const [w, h] of LIVE_SIZES) {
    const ctx2 = await newContext(browser, { viewport: { width: w, height: h }, reducedMotion: 'no-preference', hasTouch: w < 600, isMobile: false });
    const page = await ctx2.newPage(); watch(page);
    for (const [es, en] of INFO) {
      const k = `${w}x${h} ${es}`;
      await page.goto(origin + es); await settle(page);
      await page.evaluate(() => { window.__qrMarker = 'same-document'; });
      const before = await page.evaluate(GEOMETRY);
      await press(page, '.language-switch a[hreflang="en"]', w < 600);
      await settledSwitch(page, 'en'); await settle(page);
      const after = await page.evaluate(GEOMETRY);
      check(near(before, after), `${k} live switch keeps header geometry (${diff(before, after)})`);
      check(await page.evaluate(() => window.__qrMarker === 'same-document'), `${k} no full reload`);
      check(new URL(page.url()).pathname === en, `${k} URL is ${en}`);
      const now = await CURRENT(page);
      for (const f of ['lang', 'title', 'canonical', 'description', 'og', 'alternates', 'ld', 'header', 'main', 'footer']) check(now[f] === expected[en][f], `${k} ${f} matches the static English page`);
      await press(page, '.language-switch a[hreflang="es"]', w < 600);
      await settledSwitch(page, 'es'); await settle(page);
      const back = await CURRENT(page);
      check(back.main === expected[es].main && back.canonical === expected[es].canonical && back.header === expected[es].header, `${k} switching back restores Spanish`);
      check(await page.evaluate(() => window.__qrMarker === 'same-document'), `${k} no reload on the way back`);
      check(near(before, await page.evaluate(GEOMETRY)), `${k} geometry after round trip`);
    }
    await ctx2.close();
  }
}

// 3. Reading position, FAQ state, history and focus.
{
  const ctx = await newContext(browser, { viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  const page = await ctx.newPage(); watch(page);
  const at = () => page.evaluate(() => {
    const line = document.querySelector('.site-header').getBoundingClientRect().bottom + 8;
    const s = [...document.querySelectorAll('main > section')].find((x) => x.getBoundingClientRect().bottom > line);
    const r = s.getBoundingClientRect();
    return { id: s.id || [...s.parentElement.children].indexOf(s), f: (line - r.top) / r.height, y: scrollY };
  });
  for (const [p, sel, lang] of [['/', '#casos .card:nth-child(2) p', 'en'], ['/', '#preguntas', 'en'], ['/en/', '#confidencialidad .trust-item:nth-child(2)', 'es'], ['/prediccion-de-mora/', 'main > section:nth-of-type(3)', 'en']]) {
    await page.goto(origin + p); await settle(page);
    await page.evaluate((s) => { const e = document.querySelector(s); const y = e.getBoundingClientRect().top + scrollY - 160; document.documentElement.style.scrollBehavior = 'auto'; scrollTo(0, y); }, sel);
    await settle(page);
    const b = await at();
    await press(page, `.language-switch a[hreflang="${lang}"]`); await settledSwitch(page, lang); await settle(page);
    const a = await at();
    check(a.id === b.id && Math.abs(a.f - b.f) < 0.12, `${p} reading position kept: section ${b.id} -> ${a.id}, fraction ${b.f.toFixed(2)} -> ${a.f.toFixed(2)}`);
  }
  await page.goto(origin + '/'); await settle(page);
  await page.evaluate(() => { const g = document.querySelectorAll('.faq-group'); g[1].open = true; document.documentElement.style.scrollBehavior = 'auto'; g[1].scrollIntoView(); window.__qrMarker = 1; });
  await press(page, '.language-switch a[hreflang="en"]'); await settledSwitch(page, 'en');
  check(JSON.stringify(await page.evaluate(() => [...document.querySelectorAll('.faq-group')].map((x) => x.open))) === '[false,true,false]', 'FAQ open state kept');
  await page.goBack(); await settledSwitch(page, 'es');
  check(await page.evaluate(() => window.__qrMarker === 1) && new URL(page.url()).pathname === '/', 'history back returns to Spanish without reload');
  check(await page.evaluate(() => document.querySelectorAll('.faq-group')[1].open), 'FAQ state survives history back');
  await page.goForward(); await settledSwitch(page, 'en');
  check(await page.evaluate(() => window.__qrMarker === 1) && new URL(page.url()).pathname === '/en/', 'history forward returns to English without reload');
  // Keyboard: focus stays on the selector after Enter.
  await page.goto(origin + '/prediccion-de-mora/'); await settle(page);
  await page.locator('.language-switch a[hreflang="en"]').focus();
  await page.keyboard.press('Enter'); await settledSwitch(page, 'en');
  check(await page.evaluate(() => document.activeElement?.closest('.language-switch') !== null), 'keyboard focus stays on the selector');
  await page.keyboard.press('Shift+Tab'); await page.keyboard.press('Enter'); await settledSwitch(page, 'es');
  check(new URL(page.url()).pathname === '/prediccion-de-mora/', 'keyboard switches back to Spanish');
  await ctx.close();
}

// 4. Indicator motion: slides smoothly with motion, does not travel with reduced motion.
//    The position is sampled from the browser's own animation state (the view-transition
//    group when the browser animates the swap with View Transitions, otherwise the
//    indicator's CSS transition), so it does not depend on how a browser composites
//    screenshots. Chromium also checks the composited frames.
{
  for (const motion of ['no-preference', 'reduce']) {
    const ctx = await newContext(browser, { viewport: { width: 1440, height: 900 }, reducedMotion: motion });
    const page = await ctx.newPage(); watch(page);
    await page.goto(origin + '/'); await settle(page);
    const en = await page.locator('.language-switch a[hreflang="en"]').boundingBox();
    await page.mouse.move(en.x + en.width / 2, en.y + en.height / 2); await page.waitForTimeout(800);
    // Slow every animation down so intermediate states can be sampled reliably.
    await page.addStyleTag({ content: '::view-transition-group(*),::view-transition-old(*),::view-transition-new(*){animation-duration:1400ms!important}.language-indicator{transition-duration:1400ms!important}' });
    const vt = await page.evaluate(() => typeof document.startViewTransition === 'function');
    await page.evaluate(() => {
      window.__qrSamples = [];
      const ind = document.querySelector('.language-indicator');
      const x = (t) => { if (!t || t === 'none') return 0; const m = t.match(/matrix\(([^)]+)\)/); return m ? +m[1].split(',')[4] : null; };
      const t0 = performance.now();
      const tick = () => {
        let group = null;
        try { const g = getComputedStyle(document.documentElement, '::view-transition-group(qr-language-indicator)').transform; if (document.documentElement.matches(':active-view-transition') || (g && g !== 'none')) group = x(g); } catch (e) { group = null; }
        let prog = null;
        try { const a = document.getAnimations().find((n) => String(n.effect && n.effect.pseudoElement || '').includes('qr-language-indicator')); if (a) prog = a.effect.getComputedTiming().progress; } catch (e) { prog = null; }
        window.__qrSamples.push({ t: Math.round(performance.now() - t0), group, prog, own: x(getComputedStyle(ind).transform) });
        if (performance.now() - t0 < 2000) requestAnimationFrame(tick);
      };
      document.querySelector('.language-switch').addEventListener('click', () => requestAnimationFrame(tick), { once: true });
    });
    const x0 = await page.evaluate(() => document.querySelector('.language-switch').getBoundingClientRect().x);
    const rest = await page.evaluate(() => document.querySelector('.language-indicator').getBoundingClientRect().x);
    await page.mouse.click(en.x + en.width / 2, en.y + en.height / 2);
    const xs = [];
    for (let i = 0; i < 7; i++) {
      await page.waitForTimeout(150);
      const shot = await page.screenshot({ clip: { x: x0, y: 18, width: 100, height: 46 } });
      fs.writeFileSync(`${OUT}/${BROWSER}-indicator-${motion}-${i}.png`, shot);
      if (BROWSER === 'chromium') xs.push(await page.evaluate(async (b64) => {
        const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
        const { data } = g.getImageData(0, 0, c.width, c.height); let sx = 0, n = 0;
        for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) { const o = (y * c.width + x) * 4; if (data[o] < 60 && data[o + 1] < 80 && data[o + 2] < 110) { sx += x; n++; } }
        return n > 150 ? +(sx / n).toFixed(1) : null;
      }, shot.toString('base64')));
    }
    await settledSwitch(page, 'en'); await page.waitForTimeout(700);
    const samples = await page.evaluate(() => window.__qrSamples);
    fs.writeFileSync(`${OUT}/${BROWSER}-indicator-${motion}-samples.json`, JSON.stringify({ viewTransitions: vt, samples }, null, 1));
    // Indicator travel over time: the view-transition group (absolute viewport position,
    // so relative to the indicator at rest) while it exists, else the element's own translation.
    // Without computed styles for the group, the group animation's own progress is used.
    const travel = await page.evaluate(() => document.querySelector('.language-indicator').getBoundingClientRect().width);
    const track = samples.map((s) => (s.group !== null && s.group !== 0 ? s.group - rest : (s.prog !== null && s.prog !== undefined ? s.prog * travel : s.own))).filter((v) => v !== null);
    const end = track[track.length - 1], start = 0;
    const between = track.filter((v) => v > start + 2 && v < end - 2);
    const monotonic = track.every((v, i) => i === 0 || v >= track[i - 1] - 0.5);
    if (motion === 'no-preference') {
      const src = samples.filter((s) => s.group !== null && s.group !== 0).length ? 'group' : samples.some((s) => s.prog !== null && s.prog !== undefined) ? 'progress' : 'own';
      const tBetween = samples.filter((s, i) => { const v = track[i]; return v > start + 2 && v < end - 2; }).map((s) => s.t);
      console.log(`${BROWSER} indicator samples: ${samples.length}, source ${src}, intermediate ${between.length} over ${tBetween.length ? tBetween[0] + '-' + tBetween[tBetween.length - 1] : '-'} ms, path ${track.filter((v, i) => i % 6 === 0).map((v) => Math.round(v)).join(' ')}`);
      check(end > 30 && new Set(between.map((v) => Math.round(v))).size >= 3 && monotonic, `${BROWSER} indicator slides (view transitions: ${vt}; ${between.length} intermediate positions)`);
      if (BROWSER === 'chromium') { const valid = xs.filter((v) => v !== null); check(valid.length >= 5 && new Set(valid.map((v) => Math.round(v / 3))).size >= 3 && valid[valid.length - 1] > valid[0], `chromium indicator slides in composited frames (${xs.join(',')})`); }
    } else {
      check(end > 30 && between.length === 0, `${BROWSER} reduced motion: indicator does not travel (${between.length} intermediate positions)`);
    }
    await ctx.close();
  }
}

// 5. Chequeo: ordinary navigation, guarded when an analysis exists.
{
  const ctx = await newContext(browser, { viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage(); watch(page);
  await page.goto(origin + '/chequeo/'); await settle(page);
  const g0 = await page.evaluate(GEOMETRY);
  await page.evaluate(() => { window.__qrMarker = 1; });
  await press(page, '.language-switch a[hreflang="en"]');
  await page.waitForURL('**/en/chequeo/'); await settle(page);
  check(await page.evaluate(() => document.documentElement.lang === 'en' && window.__qrMarker === undefined), 'chequeo switches by ordinary navigation');
  check(near(g0, await page.evaluate(GEOMETRY)), 'chequeo header geometry ES/EN');
  await page.goto(origin + '/chequeo/'); await settle(page);
  await page.locator('#qc-sample').click(); await page.locator('#qc-results:not([hidden])').waitFor({ timeout: 20000 });
  let asked = '';
  page.once('dialog', (dlg) => { asked = dlg.message(); dlg.dismiss(); });
  await press(page, '.language-switch a[hreflang="en"]'); await page.waitForTimeout(500);
  check(asked.includes('análisis') && new URL(page.url()).pathname === '/chequeo/' && await page.locator('#qc-results').isVisible(), 'chequeo: cancelling keeps the analysis');
  page.once('dialog', (dlg) => dlg.accept());
  await press(page, '.language-switch a[hreflang="en"]'); await page.waitForURL('**/en/chequeo/');
  check(await page.evaluate(() => document.documentElement.lang) === 'en', 'chequeo: confirming changes the language');
  await ctx.close();
}

// 6. Without JavaScript the selector is an ordinary link.
{
  const ctx = await newContext(browser, { viewport: { width: 1440, height: 900 }, javaScriptEnabled: false });
  const page = await ctx.newPage();
  await page.goto(origin + '/privacidad/'); await page.locator('.language-switch a[hreflang="en"]').click();
  await page.waitForURL('**/en/privacidad/');
  check(await page.locator('html').getAttribute('lang') === 'en', 'no-JS fallback navigates');
  await ctx.close();
}

// 7. Mobile menu opens below the header and inside the viewport, in both languages.
for (const [w, h] of [[390, 844], [320, 568], [768, 1024]]) {
  const ctx = await newContext(browser, { viewport: { width: w, height: h }, hasTouch: true });
  const page = await ctx.newPage(); watch(page);
  for (const p of ['/', '/en/']) {
    await page.goto(origin + p); await settle(page);
    await page.locator('.mobile-nav summary').tap();
    const r = await page.evaluate(() => { const n = document.querySelector('.mobile-nav nav').getBoundingClientRect(); const hb = document.querySelector('.site-header').getBoundingClientRect(); return { left: n.left, right: n.right, top: n.top, bottom: n.bottom, hb: hb.bottom }; });
    check(r.left >= 0 && r.right <= w && r.bottom <= h && r.top >= r.hb - 6, `${w}x${h} ${p} menu panel placement`);
    await page.screenshot({ path: `${OUT}/${BROWSER}-menu-${w}${p === '/' ? '-es' : '-en'}.png` });
  }
  await ctx.close();
}

// 8. Layout and accessibility refinements from the UX audit.
{
  const ctx = await newContext(browser, { viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage(); watch(page);
  // Data check: the file picker is reachable with the keyboard and opens with Space.
  for (const p of ['/chequeo/', '/en/chequeo/']) {
    await page.goto(origin + p); await settle(page);
    let reached = false;
    for (let i = 0; i < 25 && !reached; i++) { await page.keyboard.press('Tab'); reached = await page.evaluate(() => document.activeElement && document.activeElement.id === 'qc-file'); }
    const ring = reached && await page.evaluate(() => getComputedStyle(document.querySelector('.qc-file')).outlineStyle !== 'none');
    const chooser = reached ? await Promise.all([page.waitForEvent('filechooser', { timeout: 4000 }).then(() => true).catch(() => false), page.keyboard.press('Space')]).then((r) => r[0]) : false;
    check(reached && ring && chooser, `${p} file picker reachable by keyboard (focus ${reached}, ring ${ring}, opens ${chooser})`);
  }
  // Service cards are links as a whole; case cards (two links) are not.
  const instant = () => page.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; });
  await page.goto(origin + '/'); await settle(page); await instant();
  const card = page.locator('#soluciones .service-cards .card').first();
  await card.locator('h3').scrollIntoViewIfNeeded();
  const href = await card.locator('> a').getAttribute('href');
  const t = await card.locator('h3').boundingBox();
  await Promise.all([page.waitForURL((u) => u.pathname === href, { timeout: 8000 }).catch(() => {}), page.mouse.click(t.x + 10, t.y + t.height / 2)]);
  check(new URL(page.url()).pathname === href, `service card body opens ${href}`);
  await page.goto(origin + '/'); await settle(page); await instant();
  const caseP = page.locator('#casos .card p').first(); await caseP.scrollIntoViewIfNeeded();
  const cp = await caseP.boundingBox(); await page.mouse.click(cp.x + 20, cp.y + 5); await page.waitForTimeout(300);
  check(new URL(page.url()).pathname === '/', 'case card body is not a link');
  // Interior breadcrumbs: 44px touch area without moving the layout.
  await page.goto(origin + '/prediccion-de-mora/'); await settle(page);
  const hit = await page.evaluate(() => { const a = document.querySelector('.breadcrumbs a'); const r = a.getBoundingClientRect(); const x = r.left + r.width / 2; return [document.elementFromPoint(x, r.top - 5) === a, document.elementFromPoint(x, r.bottom + 5) === a]; });
  check(hit[0] && hit[1], 'breadcrumb touch area extends above and below the text');
  await ctx.close();
  for (const [w, h] of [[1024, 768], [960, 700], [820, 1180], [768, 1024], [320, 568]]) {
    const c2 = await newContext(browser, { viewport: { width: w, height: h } });
    const pg = await c2.newPage(); watch(pg);
    for (const p of ['/', '/en/']) {
      await pg.goto(origin + p); await settle(pg);
      const m = await pg.evaluate(() => {
        const r = (s) => document.querySelector(s).getBoundingClientRect();
        const btn = [...document.querySelectorAll('.hero-cta .actions .button')].map((b) => b.getBoundingClientRect());
        return { sample: r('.sample'), desc: r('.hero-intro'), tag: r('.sample-tag'), btn };
      });
      const k = `${w}x${h} ${p}`;
      if (w <= 920 && w > 580) check(Math.abs(m.sample.left - m.desc.left) <= 1 && Math.abs(m.sample.right - m.desc.right) <= 1, `${k} dashboard on the text edges`);
      if (w >= 921 && w <= 1040) {
        const oneRow = Math.abs(m.btn[0].top - m.btn[1].top) < 2;
        check(oneRow || (Math.abs(m.btn[0].width - m.btn[1].width) < 1 && Math.abs(m.btn[0].left - m.btn[1].left) < 1), `${k} hero buttons in one row or stacked at equal width`);
      }
      check(m.tag.right <= m.sample.right - 8, `${k} "simulated data" tag inside the dashboard`);
    }
    if (w === 320) {
      for (const p of ['/chequeo/?ejemplo=1', '/en/chequeo/?ejemplo=1']) {
        await pg.goto(origin + p); await pg.locator('#qc-results:not([hidden])').waitFor({ timeout: 20000 });
        await pg.evaluate(() => document.querySelectorAll('#qc-report details').forEach((d) => { d.open = true; }));
        await pg.waitForTimeout(200);
        check(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${p} report fits 320px with every variable open`);
      }
    }
    await c2.close();
  }
}

if (sheet.length) {
  const ctx = await newContext(browser, { viewport: { width: 1000, height: 800 } });
  const page = await ctx.newPage(); await page.goto(origin + '/privacidad/');
  for (let i = 0; i < sheet.length; i += 6) {
    const part = sheet.slice(i, i + 6).map((x) => ({ label: x.label, src: 'data:image/png;base64,' + x.png.toString('base64') }));
    const b64 = await page.evaluate(async (items) => {
      const imgs = await Promise.all(items.map(async (it) => { const im = new Image(); im.src = it.src; await im.decode(); return { ...it, im }; }));
      const W = 960; const scaled = imgs.map((x) => ({ ...x, s: Math.min(1, W / x.im.width, x.label.includes('first') ? 0.5 : 1) }));
      const H = scaled.reduce((a, x) => a + Math.round(x.im.height * x.s) + 26, 0);
      const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
      g.fillStyle = '#ff00ff'; g.fillRect(0, 0, W, H); let y = 0;
      for (const x of scaled) { g.fillStyle = '#000'; g.fillRect(0, y, W, 24); g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.fillText(x.label, 8, y + 17); y += 24; g.drawImage(x.im, 0, y, Math.round(x.im.width * x.s), Math.round(x.im.height * x.s)); y += Math.round(x.im.height * x.s) + 2; }
      return c.toDataURL('image/jpeg', 0.82).split(',')[1];
    }, part);
    console.log(`EVIDENCE-BEGIN ${BROWSER}-${i / 6}`); console.log(b64); console.log('EVIDENCE-END');
  }
  await ctx.close();
}
check(consoleErrors.length === 0, `console errors: ${consoleErrors.slice(0, 5).join(' | ')}`);
await browser.close(); srv.close();
fs.writeFileSync(`${OUT}/${BROWSER}-geometry.json`, JSON.stringify(rows, null, 1));
console.log(`${BROWSER}: ${checks} checks, ${failures.length} failures`);
process.exit(failures.length ? 1 : 0);
