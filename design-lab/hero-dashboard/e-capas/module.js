// Opción E. Abrir una capa cierra las demás; profundidad según la distancia a la capa abierta;
// inclinación leve del conjunto con el cursor.
(() => {
  const root = document.querySelector(".ve");
  if (!root) return;
  const stack = root.querySelector(".ve-stack");
  const cards = [...root.querySelectorAll(".ve-card")];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const depth = () => {
    const open = cards.findIndex((c) => c.classList.contains("is-open"));
    cards.forEach((c, i) => c.style.setProperty("--d", Math.min(3, Math.abs(i - open))));
  };
  const open = (card) => {
    cards.forEach((c) => {
      const on = c === card;
      c.classList.toggle("is-open", on);
      c.querySelector(".ve-tab").setAttribute("aria-expanded", String(on));
    });
    depth();
  };
  cards.forEach((card) => card.querySelector(".ve-tab").addEventListener("click", () => open(card)));
  depth();

  if (reduce || !matchMedia("(hover: hover)").matches) return;
  let frame = 0;
  root.addEventListener("pointermove", (event) => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      const box = stack.getBoundingClientRect();
      const x = (event.clientX - box.left) / box.width - .5;
      const y = (event.clientY - box.top) / box.height - .5;
      root.classList.add("is-tilting");
      root.style.setProperty("--ry", `${(x * 5).toFixed(2)}deg`);
      root.style.setProperty("--rx", `${(-y * 4).toFixed(2)}deg`);
      root.style.setProperty("--sx", (x * 8).toFixed(1));
      root.style.setProperty("--sy", (y * 6).toFixed(1));
    });
  });
  root.addEventListener("pointerleave", () => {
    root.classList.remove("is-tilting");
    ["--rx", "--ry"].forEach((p) => root.style.setProperty(p, "0deg"));
    ["--sx", "--sy"].forEach((p) => root.style.setProperty(p, 0));
  });
})();
