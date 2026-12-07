/* Quórum Risk: cambio de idioma ES/EN.
   Cada idioma sigue siendo una página estática con su URL, canonical y
   hreflang; sin JavaScript, el selector navega como cualquier enlace.
   En las páginas informativas el cambio ocurre en el mismo documento: se trae
   la página equivalente, se sincronizan los textos de la cabecera sin
   reconstruirla (el indicador se desliza), se sustituyen contenido, pie y
   metadatos, se conservan la posición de lectura, los desplegables abiertos y
   el foco, y la nueva URL entra en el historial.
   En el chequeo, que guarda el análisis en memoria, se navega de forma normal
   (el indicador se desliza mientras carga la otra versión) y se pide
   confirmación antes de descartar un análisis en curso.
   Ante cualquier respuesta inesperada se navega de forma normal. */
(() => {
  'use strict';
  const d = document;
  const root = d.documentElement;
  const header = d.querySelector('.site-header');
  const sw = header && header.querySelector('.language-switch');
  if (!sw) return;

  const norm = (p) => p.replace(/index\.html$/, '').replace(/\/?$/, '/');
  const pair = (p) => norm(p).replace(/^\/en(?=\/)/, '');
  const langOf = (p) => (/^\/en\//.test(norm(p)) ? 'en' : 'es');
  const pathOf = (a) => norm(new URL(a.href, location.href).pathname);
  const isCheck = !!d.getElementById('qc-results');
  const canSwap = !isCheck && 'fetch' in window && 'DOMParser' in window && !!(history && history.pushState);
  const reduce = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  const META = 'meta[name="description"],link[rel="canonical"],meta[property^="og:"],link[rel="alternate"][hreflang],script[type="application/ld+json"]';
  const KEEP = new Set(['class', 'style', 'open', 'aria-busy']);
  const pending = new Map();
  const ready = new Map();
  let rendered = norm(location.pathname);
  let busy = false;
  let token = 0;
  let live = null;

  /* ---------- chequeo: no perder un análisis ---------- */
  function analysisInProgress() {
    const $ = (id) => d.getElementById(id);
    const results = $('qc-results'), status = $('qc-status'), sheet = $('qc-sheet'), mail = d.querySelector('#qc-lead input[type="email"]');
    return !!((results && !results.hidden) || (status && /\bis-busy\b/.test(status.className)) ||
      (sheet && !sheet.hidden) || (mail && mail.value.trim()));
  }
  const confirmText = () => (root.lang === 'en'
    ? 'Changing the language will clear the current analysis. Do you want to continue?'
    : 'Cambiar de idioma borrará el análisis actual. ¿Quieres continuar?');

  /* ---------- carga y validación de la página equivalente ---------- */
  function sameShape(a, b) {
    if (a.nodeType !== b.nodeType) return false;
    if (a.nodeType !== 1) return true;
    if (a.tagName !== b.tagName || a.childNodes.length !== b.childNodes.length) return false;
    for (let i = 0; i < a.childNodes.length; i++) if (!sameShape(a.childNodes[i], b.childNodes[i])) return false;
    return true;
  }

  function parse(html, path) {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const h = doc.querySelector('.site-header'), main = doc.querySelector('main'), foot = doc.querySelector('footer.footer');
    if (doc.documentElement.lang !== langOf(path) || !h || !main || !foot) throw new Error('document');
    if (h.querySelector('script') || main.querySelector('script') || foot.querySelector('script')) throw new Error('script');
    if (!sameShape(header, h)) throw new Error('header');
    return {
      path, lang: langOf(path), title: doc.title,
      header: d.importNode(h, true), main: d.importNode(main, true), footer: d.importNode(foot, true),
      meta: [...doc.head.querySelectorAll(META)].map((n) => d.importNode(n, true)),
    };
  }

  function load(path) {
    if (!pending.has(path)) {
      pending.set(path, fetch(path, { credentials: 'same-origin', headers: { Accept: 'text/html' } })
        .then((r) => {
          if (!r.ok || new URL(r.url).origin !== location.origin || !/text\/html/i.test(r.headers.get('content-type') || '')) throw new Error('response');
          return r.text();
        })
        .then((html) => { const page = parse(html, path); ready.set(path, page); return page; })
        .catch((err) => { pending.delete(path); throw err; }));
    }
    return pending.get(path);
  }

  function prefetch() {
    if (!canSwap) return;
    const c = navigator.connection;
    if (c && (c.saveData || /2g$/.test(c.effectiveType || ''))) return;
    const other = sw.querySelector('a[hreflang]:not([aria-current="page"])');
    if (other) { const p = pathOf(other); if (pair(p) === pair(rendered) && !ready.has(p)) load(p).catch(() => {}); }
  }

  /* ---------- posición de lectura ---------- */
  const line = () => Math.max(0, header.getBoundingClientRect().bottom) + 8;
  const blockish = (el) => !/^inline/.test(getComputedStyle(el).display);

  function anchor() {
    if (scrollY < 2) return { top: true };
    const y = line();
    const wrap = d.querySelector('main .wrap');
    const x = Math.min(innerWidth - 2, Math.max(2, (wrap ? wrap.getBoundingClientRect().left : 0) + 24));
    let el = d.elementFromPoint(x, Math.min(y, innerHeight - 2));
    const box = el && el.closest('main, footer.footer');
    if (!box) return { y: scrollY };
    while (el !== box && !blockish(el)) el = el.parentElement;
    const path = [];
    for (let n = el; n !== box; n = n.parentElement) path.unshift([...n.parentElement.children].indexOf(n));
    const r = el.getBoundingClientRect();
    return { box: box.tagName.toLowerCase(), path, f: r.height ? Math.min(1, Math.max(0, (y - r.top) / r.height)) : 0 };
  }

  function scrollToY(top) {
    const prev = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    window.scrollTo(0, Math.max(0, Math.round(top)));
    root.style.scrollBehavior = prev;
  }

  function restore(a) {
    if (a.top) return scrollToY(0);
    if (!a.box) return scrollToY(a.y);
    let el = d.querySelector(a.box === 'main' ? 'main' : 'footer.footer'), f = a.f;
    for (const i of a.path) {
      const next = el && el.children[i];
      if (!next) { f = 0; break; }
      el = next;
    }
    if (!el) return;
    const r = el.getBoundingClientRect();
    scrollToY(scrollY + r.top + f * r.height - line());
  }

  /* ---------- aplicar la otra versión ---------- */
  function sync(a, b) {
    if (a.nodeType === 3) { if (a.data !== b.data) a.data = b.data; return; }
    if (a.nodeType !== 1) return;
    for (const { name } of [...a.attributes]) if (!KEEP.has(name) && !b.hasAttribute(name)) a.removeAttribute(name);
    for (const { name, value } of [...b.attributes]) if (!KEEP.has(name) && a.getAttribute(name) !== value) a.setAttribute(name, value);
    for (let i = 0; i < a.childNodes.length; i++) sync(a.childNodes[i], b.childNodes[i]);
  }

  function snapshot() {
    return {
      path: rendered, lang: root.lang, title: d.title, header: header.cloneNode(true),
      main: d.querySelector('main'), footer: d.querySelector('footer.footer'),
      meta: [...d.head.querySelectorAll(META)],
    };
  }

  function announce(text) {
    if (!live) {
      live = d.createElement('p');
      live.className = 'qr-sr-only';
      live.setAttribute('aria-live', 'polite');
      d.body.append(live);
    }
    live.textContent = '';
    setTimeout(() => { live.textContent = text; }, 60);
  }

  function apply(page, state, push) {
    const old = snapshot();
    sync(header, page.header);
    old.main.replaceWith(page.main);
    old.footer.replaceWith(page.footer);
    old.meta.forEach((n) => n.remove());
    d.head.append(...page.meta);
    d.title = page.title;
    root.lang = page.lang;
    d.querySelectorAll('main details').forEach((x, i) => { if (i < state.open.length) x.open = state.open[i]; });
    ready.set(old.path, old);
    rendered = page.path;
    if (push) {
      history.scrollRestoration = 'manual';
      history.pushState({ qrLanguage: page.lang }, '', page.path + location.search + location.hash);
    }
    restore(state.anchor);
    announce(page.title);
  }

  function mark(lang) {
    sw.querySelectorAll('a[hreflang]').forEach((a) => {
      if (a.hreflang === lang) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
  }

  function animated(page, state, push) {
    // Con movimiento reducido el selector no se anima por separado: forma parte
    // del fundido general, así el indicador no recorre el control.
    const named = [...sw.querySelectorAll('.language-indicator, a[hreflang]')];
    const calm = reduce.matches;
    if (calm) named.forEach((n) => { n.style.viewTransitionName = 'none'; });
    const mine = ++token;
    sw.classList.add('is-swapping');
    const t = d.startViewTransition(() => apply(page, state, push));
    const done = () => {
      if (mine !== token) return;
      sw.classList.remove('is-swapping');
      named.forEach((n) => { n.style.viewTransitionName = ''; });
    };
    t.finished.then(done, done);
    return t.updateCallbackDone;
  }

  async function change(target, push) {
    if (busy) return;
    busy = true;
    sw.setAttribute('aria-busy', 'true');
    const cached = ready.get(target);
    if (!cached) mark(langOf(target)); // respuesta inmediata mientras llega la otra versión
    try {
      const page = cached || await load(target);
      const state = { anchor: anchor(), open: [...d.querySelectorAll('main details')].map((x) => x.open) };
      if (cached && d.startViewTransition && !d.hidden) await animated(page, state, push);
      else apply(page, state, push);
    } catch (err) {
      location.assign(target + location.search + location.hash);
    } finally {
      busy = false;
      sw.removeAttribute('aria-busy');
    }
    // Atrás o adelante pulsados durante el cambio: alinear el contenido con la URL.
    const now = norm(location.pathname);
    if (now !== rendered && pair(now) === pair(rendered)) change(now, false);
  }

  /* ---------- eventos ---------- */
  sw.addEventListener('click', (e) => {
    const a = e.target.closest('a[hreflang]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const target = pathOf(a);
    if (a.getAttribute('aria-current') === 'page' || target === rendered) { e.preventDefault(); return; }
    if (pair(target) !== pair(rendered)) return;
    if (isCheck) {
      if (analysisInProgress() && !window.confirm(confirmText())) { e.preventDefault(); return; }
      mark(langOf(target)); // el indicador se desliza mientras carga la otra versión
      return;
    }
    if (!canSwap) return;
    e.preventDefault();
    if (!busy) change(target, true);
  });

  ['pointerenter', 'focusin', 'touchstart'].forEach((type) => sw.addEventListener(type, prefetch, { passive: true }));

  addEventListener('popstate', () => {
    const target = norm(location.pathname);
    if (target === rendered) {
      // Tras un cambio de idioma el historial gestiona su propio desplazamiento;
      // para los anclajes de la página se vuelve a la sección enlazada.
      const el = history.scrollRestoration === 'manual' && location.hash && d.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (el) el.scrollIntoView({ block: 'start' });
      return;
    }
    if (canSwap && pair(target) === pair(rendered)) change(target, false);
    else location.reload();
  });

  // Al volver con Atrás desde la caché del navegador, el selector refleja el
  // idioma que realmente muestra la página.
  addEventListener('pageshow', (e) => { if (e.persisted) mark(langOf(rendered)); });

  if (canSwap) {
    const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1200));
    if (d.readyState === 'complete') idle(prefetch, { timeout: 2500 });
    else addEventListener('load', () => idle(prefetch, { timeout: 2500 }), { once: true });
  }
})();
