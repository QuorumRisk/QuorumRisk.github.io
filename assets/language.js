/* Progressive ES/EN navigation. Existing canonical HTML remains the source of truth. */
(() => {
  'use strict';
  const path = p => p.replace(/\/index\.html$/, '/').replace(/\/?$/, '/');
  const pair = p => path(p).replace(/^\/en(?=\/)/, '');
  const check = pair(location.pathname) === '/chequeo/';
  const cache = new Map();
  let rendered = path(location.pathname), busy = false;
  const alternate = () => document.querySelector('.language-switch a:not([aria-current="page"])');
  function target(a) {
    const u = new URL(a.href, location.href);
    if (u.origin !== location.origin || pair(u.pathname) !== pair(rendered)) return null;
    u.hash = location.hash;
    return u;
  }
  function load(u) {
    const key = path(u.pathname);
    if (!cache.has(key)) cache.set(key, fetch(key, {credentials:'same-origin',headers:{Accept:'text/html'}})
      .then(async r => {
        if (!r.ok || new URL(r.url).origin !== location.origin) throw Error('language response');
        const d = new DOMParser().parseFromString(await r.text(),'text/html');
        if (d.documentElement.lang !== (key.startsWith('/en/')?'en':'es') ||
            !d.querySelector('main') || !d.querySelector('.site-header') || !d.querySelector('.footer') ||
            [...d.querySelectorAll('script')].some(s=>s.type!=='application/ld+json' && s.getAttribute('src')!=='/assets/language.js')) throw Error('language document');
        return d;
      }).catch(e => {cache.delete(key);throw e;}));
    return cache.get(key);
  }
  function prefetch() {
    const a=alternate(), u=a&&target(a);
    if (!u || check || navigator.connection?.saveData || /2g/.test(navigator.connection?.effectiveType||'')) return;
    load(u).catch(()=>{});
  }
  function position() {
    const h=document.querySelector('.site-header').getBoundingClientRect().bottom;
    const sections=[...document.querySelectorAll('main > section')];
    const i=sections.findIndex(s=>s.getBoundingClientRect().bottom>Math.max(0,h)+1), r=sections[i]?.getBoundingClientRect();
    return {i,id:sections[i]?.id,y:scrollY,f:r?Math.max(0,Math.min(1,(h-r.top)/Math.max(1,r.height))):0};
  }
  function apply(d,u,push) {
    const pos=position(), opens=[...document.querySelectorAll('main details')].map(e=>e.open);
    const focus=document.activeElement?.closest('.language-switch') && document.activeElement.matches(':focus-visible');
    cache.set(rendered,Promise.resolve(new DOMParser().parseFromString(document.documentElement.outerHTML,'text/html')));
    const oldSwitch=document.querySelector('.language-switch');
    const newHeader=document.importNode(d.querySelector('.site-header'),true);
    const newSwitch=newHeader.querySelector('.language-switch');
    // Keep the segmented control alive so its indicator can animate.
    oldSwitch.setAttribute('aria-label',newSwitch.getAttribute('aria-label'));
    for(const a of oldSwitch.querySelectorAll('a')){
      const next=newSwitch.querySelector('a[hreflang="'+a.hreflang+'"]');
      a.href=next.getAttribute('href');
      if(next.hasAttribute('aria-current'))a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    newSwitch.replaceWith(oldSwitch);
    document.querySelector('.site-header').replaceWith(newHeader);
    for (const s of ['main','.footer']) document.querySelector(s).replaceWith(document.importNode(d.querySelector(s),true));
    document.documentElement.lang=d.documentElement.lang;
    document.title=d.title;
    const meta='meta[name="description"],meta[property^="og:"],link[rel="canonical"],script[type="application/ld+json"]';
    document.head.querySelectorAll(meta).forEach(e=>e.remove());
    d.head.querySelectorAll(meta).forEach(e=>document.head.append(document.importNode(e,true)));
    document.querySelectorAll('main details').forEach((e,i)=>e.open=!!opens[i]);
    rendered=path(u.pathname);
    if(push)history.pushState({qrLanguage:true},'',u.pathname+u.search+u.hash);
    const r=(pos.id?document.getElementById(pos.id):document.querySelectorAll('main > section')[pos.i])?.getBoundingClientRect();
    const h=document.querySelector('.site-header').getBoundingClientRect().bottom;
    window.scrollTo({top:pos.y<2?0:Math.max(0,r?scrollY+r.top+pos.f*r.height-h:pos.y),behavior:'instant'});
    if(focus){const a=document.querySelector('.language-switch a[aria-current="page"]');(a?.getClientRects().length?a:alternate())?.focus({preventScroll:true});}
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.querySelector('main').animate([{opacity:.94},{opacity:1}],{duration:140,easing:'ease-out'});
  }
  async function change(u,push) {
    if(busy)return;busy=true;
    document.querySelector('.language-switch')?.setAttribute('aria-busy','true');
    try{apply(await load(u),u,push);}
    catch(_){location.assign(u.href);}
    finally{busy=false;document.querySelector('.language-switch')?.removeAttribute('aria-busy');}
  }
  document.addEventListener('pointerover',e=>{if(e.target.closest?.('.language-switch'))prefetch();},{passive:true});
  document.addEventListener('focusin',e=>{if(e.target.closest?.('.language-switch'))prefetch();});
  document.addEventListener('click',e=>{
    const a=e.target.closest?.('.language-switch a');
    if(!a||e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    const u=target(a);if(!u)return;
    if(path(u.pathname)===rendered){e.preventDefault();return;}
    if(check){
      const results=document.querySelector('#qc-results'),status=document.querySelector('#qc-status');
      if((results&&!results.hidden)||status?.classList.contains('is-busy')){
        const msg=document.documentElement.lang==='en'?'Changing language will clear the current analysis. Continue?':'Cambiar de idioma borrará el análisis actual. ¿Continuar?';
        if(!window.confirm(msg)){e.preventDefault();return;}
      }
      return;
    }
    e.preventDefault();change(u,true);
  });
  addEventListener('popstate',()=>{if(!check&&path(location.pathname)!==rendered&&pair(location.pathname)===pair(rendered))change(new URL(location.href),false);});
  if(!check){history.scrollRestoration='manual';if('requestIdleCallback'in window)requestIdleCallback(prefetch,{timeout:1500});else addEventListener('load',prefetch,{once:true});}
})();
