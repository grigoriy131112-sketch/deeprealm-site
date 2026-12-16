(function () {
  const data = window.RP_DATA || { factions: [] };
  const cfg = window.RP_CONFIG || {};

  const grid = document.getElementById("rolesGrid");
  const chips = document.getElementById("roleChips");
  const search = document.getElementById("roleSearch");
  const count = document.getElementById("rolesCount");

  const state = { faction: "all", query: "" };

  const allRoles = data.factions.flatMap((f) =>
    f.roles.map((r) => ({ ...r, faction: f.name, locked: !!f.locked }))
  );

  function makeChip(id, label) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip" + (id === state.faction ? " is-active" : "");
    b.dataset.faction = id;
    b.textContent = label;
    b.addEventListener("click", () => {
      state.faction = id;
      chips.querySelectorAll(".chip").forEach((c) => c.classList.toggle("is-active", c === b));
      render();
    });
    return b;
  }

  function buildChips() {
    chips.appendChild(makeChip("all", "Все роли"));
    data.factions.forEach((f) => chips.appendChild(makeChip(f.id, f.name)));
  }

  function roleCard(r) {
    const el = document.createElement("article");
    el.className = "role" + (r.s === "taken" ? " role--taken" : "");
    const name = document.createElement("div");
    name.className = "role__name";
    const dot = document.createElement("span");
    dot.className = "dot";
    name.appendChild(dot);
    name.appendChild(document.createTextNode(r.n));
    el.appendChild(name);
    if (r.d) {
      const note = document.createElement("div");
      note.className = "role__note";
      note.textContent = r.d;
      el.appendChild(note);
    }
    return el;
  }

  function render() {
    const q = state.query.trim().toLowerCase();
    let list = allRoles;

    if (q) {
      list = list.filter((r) => r.n.toLowerCase().includes(q) || (r.d || "").toLowerCase().includes(q));
    } else if (state.faction !== "all") {
      const faction = data.factions.find((f) => f.id === state.faction);
      if (faction) list = list.filter((r) => r.faction === faction.name);
    }

    grid.textContent = "";
    const frag = document.createDocumentFragment();
    list.forEach((r) => frag.appendChild(roleCard(r)));
    grid.appendChild(frag);

    const free = list.filter((r) => r.s !== "taken" && !r.locked).length;
    count.textContent = "Найдено ролей: " + list.length + " · свободно: " + free;
  }

  if (grid && chips && search && data.factions.length) {
    buildChips();
    search.addEventListener("input", () => {
      state.query = search.value;
      render();
    });
    render();
  }

  document.querySelectorAll("[data-join]").forEach((a) => {
    if (cfg.joinUrl) a.setAttribute("href", cfg.joinUrl);
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener");
  });

  document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (!reduce) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        });
      },
      { rootMargin: "0px 0px -10% 0px", threshold: 0.06 }
    );
    document.querySelectorAll(".reveal").forEach((el) => io.observe(el));
  } else {
    document.querySelectorAll(".reveal").forEach((el) => el.classList.add("in"));
  }

  const bar = document.querySelector(".topbar");
  if (bar) {
    const onScroll = () => bar.classList.toggle("is-scrolled", window.scrollY > 16);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  const canvas = document.getElementById("stars");
  if (!canvas) return;

  const ctx = canvas.getContext("2d", { alpha: true });
  if (!ctx) return;
  let w = 0, h = 0, dpr = 1, parts = [], raf = 0, visible = true;
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  const TILT = 0.44;

  function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = rect.width;
    h = rect.height;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function build() {
    const area = w * h;
    const n = Math.max(900, Math.min(6000, Math.round(area / 380)));
    const R = Math.min(w, h) * 0.56;
    parts = Array.from({ length: n }, () => {
      const rr = Math.pow(Math.random(), 0.62) * R;
      const spread = 0.12 + 0.5 * (rr / R);
      return {
        r: rr,
        a: Math.random() * Math.PI * 2,
        y: (Math.random() + Math.random() + Math.random() - 1.5) * R * 0.11 * spread,
        s: Math.random() * 1.5 + 0.6,
        o: 0.34 + Math.random() * 0.62,
        tw: Math.random() * Math.PI * 2,
        tws: 0.004 + Math.random() * 0.012
      };
    });
    parts.sort((p, q) => p.r - q.r);
  }

  function colorFor(t, alpha) {
    const peach = [255, 201, 163];
    const lilac = [198, 168, 255];
    const violet = [138, 123, 255];
    const a = Math.min(1, Math.max(0, t));
    if (a < 0.12) {
      return "rgba(255, 250, 246," + alpha.toFixed(3) + ")";
    }
    let c;
    if (a < 0.5) {
      const k = a / 0.5;
      c = peach.map((v, i) => Math.round(v + (lilac[i] - v) * k));
    } else {
      const k = (a - 0.5) / 0.5;
      c = lilac.map((v, i) => Math.round(v + (violet[i] - v) * k));
    }
    return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + alpha.toFixed(3) + ")";
  }

  let angle = 0;

  function frame() {
    ctx.clearRect(0, 0, w, h);

    pointer.x += (pointer.tx - pointer.x) * 0.05;
    pointer.y += (pointer.ty - pointer.y) * 0.05;

    const cx = w / 2 + pointer.x * 26;
    const cy = h / 2 + pointer.y * 18;
    const R = Math.min(w, h) * 0.56;
    angle += 0.0016;

    const core = ctx.createRadialGradient(cx, cy, 0, cx, cy, R * 0.55);
    core.addColorStop(0, "rgba(255, 244, 238, .55)");
    core.addColorStop(0.22, "rgba(226, 206, 255, .30)");
    core.addColorStop(0.55, "rgba(150, 130, 255, .12)");
    core.addColorStop(1, "rgba(138, 123, 255, 0)");
    ctx.fillStyle = core;
    ctx.fillRect(cx - R, cy - R, R * 2, R * 2);

    ctx.globalCompositeOperation = "lighter";

    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      p.a += 0.00022 + (R - p.r) * 0.0000008;
      p.tw += p.tws;

      const ca = Math.cos(p.a + angle);
      const sa = Math.sin(p.a + angle);
      const x1 = p.r * ca;
      const z1 = p.r * sa;

      const px = cx + x1;
      const py = cy + z1 * TILT + p.y;

      const depth = 0.55 + 0.45 * ((z1 / R) + 1) / 2;
      const twinkle = 0.72 + 0.28 * Math.sin(p.tw);
      const alpha = p.o * depth * twinkle;
      const t = p.r / R;

      const size = p.s * (0.7 + depth * 0.6);
      ctx.fillStyle = colorFor(t, alpha);
      ctx.fillRect(px - size / 2, py - size / 2, size, size);
    }

    ctx.globalCompositeOperation = "source-over";
    raf = requestAnimationFrame(frame);
  }

  function start() {
    resize();
    build();
    cancelAnimationFrame(raf);
    if (reduce) {
      angle = 0.6;
      frame();
      cancelAnimationFrame(raf);
    } else {
      raf = requestAnimationFrame(frame);
    }
  }

  start();

  window.addEventListener("resize", () => {
    clearTimeout(canvas._t);
    canvas._t = setTimeout(start, 180);
  });

  window.addEventListener("pointermove", (e) => {
    pointer.tx = (e.clientX / window.innerWidth - 0.5) * 2;
    pointer.ty = (e.clientY / window.innerHeight - 0.5) * 2;
  }, { passive: true });

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      cancelAnimationFrame(raf);
    } else if (!reduce) {
      raf = requestAnimationFrame(frame);
    }
  });

  if ("IntersectionObserver" in window) {
    const heroIo = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        visible = e.isIntersecting;
        if (visible && !reduce) {
          cancelAnimationFrame(raf);
          raf = requestAnimationFrame(frame);
        } else {
          cancelAnimationFrame(raf);
        }
      });
    }, { threshold: 0 });
    heroIo.observe(canvas);
  }
})();
