// Opción D. La sombra de cada fila responde a la posición del cursor, como si la luz viniera de él.
(() => {
  if (!matchMedia("(hover: hover)").matches || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.querySelectorAll(".vd-table tbody tr").forEach((row) => {
    row.addEventListener("pointermove", (event) => {
      const box = row.getBoundingClientRect();
      const offset = (event.clientX - (box.left + box.width / 2)) / (box.width / 2);
      row.style.setProperty("--sx", (-offset * 10).toFixed(1));
    });
    row.addEventListener("pointerleave", () => row.style.setProperty("--sx", 0));
  });
})();
