// Opción B. Subida inicial por la escala y resalte del tramo de cada cliente.
(() => {
  const panel = document.querySelector(".sample.vb");
  if (!panel) return;
  const field = panel.querySelector(".vb-field");
  const rows = [...panel.querySelectorAll(".vb-rows li")];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const ready = () => requestAnimationFrame(() => panel.classList.add("is-ready"));
  if (reduce) ready();
  else (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => setTimeout(ready, 120));

  const show = (row) => {
    rows.forEach((r) => r.classList.toggle("is-hl", r === row));
    field.style.setProperty("--hl", row.style.getPropertyValue("--v"));
    field.classList.add("is-focus");
  };
  const clear = () => {
    rows.forEach((r) => r.classList.remove("is-hl"));
    field.classList.remove("is-focus");
  };
  rows.forEach((row) => {
    row.addEventListener("pointerenter", () => show(row));
    row.addEventListener("pointerleave", clear);
  });
})();
