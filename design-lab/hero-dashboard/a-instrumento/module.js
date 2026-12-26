// Opción A. Luz que sigue al cursor y barrido único de las agujas al cargar.
(() => {
  const panel = document.querySelector(".sample.va");
  if (!panel) return;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const ready = () => requestAnimationFrame(() => panel.classList.add("is-ready"));
  if (reduce) ready();
  else (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => setTimeout(ready, 120));

  if (reduce || !matchMedia("(hover: hover)").matches) return;
  let frame = 0;
  panel.addEventListener("pointermove", (event) => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      const box = panel.getBoundingClientRect();
      panel.style.setProperty("--mx", `${event.clientX - box.left}px`);
      panel.style.setProperty("--my", `${event.clientY - box.top}px`);
    });
  });
  panel.addEventListener("pointerenter", () => panel.classList.add("is-lit"));
  panel.addEventListener("pointerleave", () => panel.classList.remove("is-lit"));
})();
