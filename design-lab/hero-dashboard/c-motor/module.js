// Opción C. Secuencia única: llegada sin orden, cálculo, reordenamiento y acción.
(() => {
  const panel = document.querySelector(".sample.vc");
  if (!panel) return;
  const tbody = panel.querySelector("tbody");
  const sorted = [...tbody.rows];                 // el HTML ya viene ordenado (estado final)
  const arrival = [2, 0, 3, 1].map((i) => sorted[i]); // CLI-0003, 0001, 0004, 0002
  const replay = panel.querySelector(".vc-replay");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let timers = [];

  const at = (ms, fn) => timers.push(setTimeout(fn, ms));
  const place = (order) => order.forEach((row) => tbody.appendChild(row));

  function count(row) {
    const num = row.querySelector(".vc-num");
    const target = Number(row.dataset.v);
    const start = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - start) / 650);
      num.textContent = `${Math.round(target * (1 - Math.pow(1 - t, 3)))} %`;
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  function reorder() {
    const before = new Map(sorted.map((row) => [row, row.getBoundingClientRect().top]));
    place(sorted);
    sorted.forEach((row) => {
      const delta = before.get(row) - row.getBoundingClientRect().top;
      if (!delta) return;
      row.classList.add("is-moving");
      row.style.transition = "none";
      row.style.transform = `translateY(${delta}px)`;
    });
    tbody.offsetHeight; // fija la posición de partida
    sorted.forEach((row) => {
      row.style.transition = "transform 720ms cubic-bezier(.65, 0, .25, 1)";
      row.style.transform = "";
    });
    at(760, () => sorted.forEach((row) => { row.classList.remove("is-moving"); row.style.transition = ""; }));
  }

  function finish() {
    timers.forEach(clearTimeout);
    timers = [];
    place(sorted);
    sorted.forEach((row) => {
      row.classList.remove("is-scored", "is-acted", "is-moving", "is-crowned");
      row.style.transform = row.style.transition = "";
      row.querySelector(".vc-num").textContent = `${row.dataset.v} %`;
    });
    panel.classList.remove("is-running");
    tbody.removeAttribute("aria-busy");
    replay.hidden = false;
  }

  function prime() {
    timers.forEach(clearTimeout);
    timers = [];
    replay.hidden = true;
    tbody.setAttribute("aria-busy", "true");
    sorted.forEach((row) => row.classList.remove("is-scored", "is-acted", "is-crowned"));
    panel.classList.add("vc-instant"); // el paso al estado de espera no se anima
    place(arrival);
    panel.classList.add("is-running");
    panel.offsetHeight;
    requestAnimationFrame(() => panel.classList.remove("vc-instant"));
  }

  function run() {
    prime();
    arrival.forEach((row, k) => at(420 + k * 230, () => { row.classList.add("is-scored"); count(row); }));
    at(1850, reorder);
    sorted.forEach((row, k) => at(2650 + k * 140, () => row.classList.add("is-acted")));
    at(2650, () => sorted[0].classList.add("is-crowned"));
    at(3400, finish);
  }

  replay.addEventListener("click", () => { if (!reduce) run(); });
  if (reduce) { replay.hidden = true; return; }

  prime(); // estado de espera desde el primer pintado, sin destello del resultado final
  const start = () => (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => setTimeout(run, 250));
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) { io.disconnect(); start(); }
    }, { threshold: .45 });
    io.observe(panel);
  } else start();
})();
