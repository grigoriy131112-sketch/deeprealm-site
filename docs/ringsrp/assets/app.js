(function () {
  const data = window.RP_DATA || { factions: [] };
  const cfg = window.RP_CONFIG || {};
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* roles */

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

  function roleCard(r) {
    const el = document.createElement("article");
    el.className = "role" + (r.s === "taken" ? " role--taken" : r.locked ? " role--locked" : "");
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
    chips.appendChild(makeChip("all", "Все роли"));
    data.factions.forEach((f) => chips.appendChild(makeChip(f.id, f.name)));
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

  /* reveal */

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

  /* pointer effects */

  const spot = document.querySelector(".spotlight");
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };

  window.addEventListener("pointermove", (e) => {
    pointer.tx = e.clientX;
    pointer.ty = e.clientY;
    if (spot) {
      spot.style.opacity = "1";
      spot.style.transform = "translate3d(" + e.clientX + "px," + e.clientY + "px,0)";
    }
  }, { passive: true });

  document.addEventListener("pointerleave", () => {
    if (spot) spot.style.opacity = "0";
  });

  document.querySelectorAll(".card, .member").forEach((el) => {
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", (e.clientX - r.left) + "px");
      el.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });

  /* embers */

  const embers = document.getElementById("embers");
  if (embers && !reduce) {
    const ectx = embers.getContext("2d");
    let ew = 0, eh = 0, parts = [], era = 0;

    function esize() {
      const rect = embers.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      ew = rect.width;
      eh = rect.height;
      embers.width = Math.round(ew * dpr);
      embers.height = Math.round(eh * dpr);
      ectx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function eseed() {
      const n = Math.max(40, Math.min(140, Math.round((ew * eh) / 14000)));
      parts = Array.from({ length: n }, () => ({
        x: Math.random() * ew,
        y: Math.random() * eh,
        r: Math.random() * 1.6 + 0.5,
        vy: -(Math.random() * 0.22 + 0.05),
        sway: Math.random() * Math.PI * 2,
        a: Math.random() * 0.5 + 0.15,
        ember: Math.random() < 0.62
      }));
    }

    function eframe(t) {
      ectx.clearRect(0, 0, ew, eh);
      ectx.globalCompositeOperation = "lighter";
      for (let i = 0; i < parts.length; i++) {
        const p = parts[i];
        p.y += p.vy;
        p.sway += 0.01;
        p.x += Math.sin(p.sway) * 0.16;
        if (p.y < -10) { p.y = eh + 10; p.x = Math.random() * ew; }
        const alpha = p.a * (0.6 + 0.4 * Math.sin(p.sway * 1.6));
        ectx.fillStyle = p.ember
          ? "rgba(255, 140, 70," + alpha.toFixed(3) + ")"
          : "rgba(140, 225, 215," + alpha.toFixed(3) + ")";
        ectx.beginPath();
        ectx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ectx.fill();
      }
      ectx.globalCompositeOperation = "source-over";
      era = requestAnimationFrame(eframe);
    }

    esize();
    eseed();
    era = requestAnimationFrame(eframe);
    window.addEventListener("resize", () => {
      clearTimeout(embers._t);
      embers._t = setTimeout(() => { esize(); eseed(); }, 180);
    });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) cancelAnimationFrame(era);
      else era = requestAnimationFrame(eframe);
    });
  }

  /* eye of sauron, line art in the hero background */

  const eye = document.getElementById("eye");
  if (eye) {
    const ctx = eye.getContext("2d");
    if (ctx) {
      let W = 0, H = 0, raf = 0;

      function rand(i) {
        const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
        return x - Math.floor(x);
      }

      function esizeEye() {
        const rect = eye.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        W = Math.max(280, rect.width || 600);
        H = Math.max(280, rect.height || 600);
        eye.width = Math.round(W * dpr);
        eye.height = Math.round(H * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }

      function draw(t) {
        const S = Math.min(W, H);
        const cx = W / 2;
        const cy = H / 2;
        const R = S * 0.30;

        ctx.clearRect(0, 0, W, H);
        ctx.save();

        const glow = ctx.createRadialGradient(cx, cy, R * 0.3, cx, cy, R * 2.6);
        glow.addColorStop(0, "rgba(255, 150, 80, .26)");
        glow.addColorStop(0.4, "rgba(255, 110, 60, .08)");
        glow.addColorStop(1, "rgba(255, 80, 40, 0)");
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, W, H);

        const lw = Math.max(1.2, S * 0.006);

        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (let i = 0; i < 54; i++) {
          const a = (i / 54) * Math.PI * 2;
          const flick = 0.7 + 0.3 * Math.sin(t * 0.003 + i * 1.9);
          const ex = cx + Math.cos(a) * R * 1.68;
          const ey = cy + Math.sin(a) * R * 1.02;
          const len = R * (0.05 + rand(i) * 0.15) * flick;
          const dx = Math.cos(a) * len;
          const dy = Math.sin(a) * len * 0.6;
          const g = ctx.createLinearGradient(ex, ey, ex + dx, ey + dy);
          g.addColorStop(0, "rgba(255, 200, 120, .55)");
          g.addColorStop(1, "rgba(255, 90, 40, 0)");
          ctx.strokeStyle = g;
          ctx.lineWidth = lw;
          ctx.beginPath();
          ctx.moveTo(ex, ey);
          ctx.lineTo(ex + dx, ey + dy);
          ctx.stroke();
        }
        ctx.restore();

        const eyeGrad = ctx.createLinearGradient(cx - R * 1.7, cy, cx + R * 1.7, cy);
        eyeGrad.addColorStop(0, "rgba(255, 214, 150, .85)");
        eyeGrad.addColorStop(0.5, "rgba(255, 170, 100, .95)");
        eyeGrad.addColorStop(1, "rgba(255, 120, 70, .85)");
        ctx.strokeStyle = eyeGrad;
        ctx.lineWidth = lw * 1.6;
        ctx.shadowColor = "rgba(255, 140, 70, .8)";
        ctx.shadowBlur = S * 0.03;
        ctx.beginPath();
        ctx.moveTo(cx - R * 1.65, cy);
        ctx.bezierCurveTo(cx - R * 0.95, cy - R * 1.05, cx + R * 0.95, cy - R * 1.05, cx + R * 1.65, cy);
        ctx.bezierCurveTo(cx + R * 0.95, cy + R * 0.95, cx - R * 0.95, cy + R * 0.95, cx - R * 1.65, cy);
        ctx.stroke();
        ctx.shadowBlur = 0;

        const iris = ctx.createRadialGradient(cx, cy, R * 0.1, cx, cy, R * 0.72);
        iris.addColorStop(0, "rgba(255, 220, 150, .16)");
        iris.addColorStop(0.5, "rgba(255, 140, 70, .14)");
        iris.addColorStop(0.85, "rgba(190, 60, 25, .16)");
        iris.addColorStop(1, "rgba(90, 18, 8, .22)");
        ctx.fillStyle = iris;
        ctx.beginPath();
        ctx.arc(cx, cy, R * 0.72, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = "rgba(255, 200, 130, .6)";
        ctx.lineWidth = lw;
        ctx.beginPath();
        ctx.arc(cx, cy, R * 0.72, 0, Math.PI * 2);
        ctx.stroke();

        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(t * 0.00006);
        for (let i = 0; i < 64; i++) {
          const a = (i / 64) * Math.PI * 2;
          const r0 = R * (0.46 + rand(i) * 0.04);
          const r1 = R * (0.66 + rand(i + 2) * 0.05);
          ctx.strokeStyle = "rgba(255, 180, 110, " + (0.18 + rand(i + 4) * 0.3).toFixed(3) + ")";
          ctx.lineWidth = lw * 0.8;
          ctx.beginPath();
          ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
          ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
          ctx.stroke();
        }
        ctx.restore();

        const dil = 1 + Math.sin(t * 0.0012) * 0.05;
        ctx.save();
        ctx.translate(cx, cy);
        ctx.beginPath();
        ctx.ellipse(0, 0, R * 0.10, R * 0.60 * dil, 0, 0, Math.PI * 2);
        ctx.strokeStyle = "rgba(255, 150, 80, .85)";
        ctx.lineWidth = lw * 1.4;
        ctx.shadowColor = "rgba(255, 120, 40, .9)";
        ctx.shadowBlur = S * 0.03;
        ctx.stroke();
        ctx.shadowBlur = 0;
        ctx.beginPath();
        ctx.ellipse(0, 0, R * 0.035, R * 0.50 * dil, 0, 0, Math.PI * 2);
        ctx.strokeStyle = "rgba(255, 200, 140, .45)";
        ctx.lineWidth = lw * 0.7;
        ctx.stroke();
        ctx.restore();

        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        const hg = ctx.createRadialGradient(cx - R * 0.28, cy - R * 0.30, 0, cx - R * 0.28, cy - R * 0.30, R * 0.4);
        hg.addColorStop(0, "rgba(255, 240, 200, .35)");
        hg.addColorStop(1, "rgba(255, 200, 140, 0)");
        ctx.fillStyle = hg;
        ctx.beginPath();
        ctx.arc(cx - R * 0.28, cy - R * 0.30, R * 0.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        ctx.restore();
      }

      function loop(t) {
        draw(t);
        raf = requestAnimationFrame(loop);
      }

      esizeEye();
      if (reduce) {
        draw(1200);
      } else {
        raf = requestAnimationFrame(loop);
      }

      window.addEventListener("resize", () => {
        clearTimeout(eye._t);
        eye._t = setTimeout(() => {
          esizeEye();
          if (reduce) draw(1200);
        }, 180);
      });

      document.addEventListener("visibilitychange", () => {
        if (reduce) return;
        if (document.hidden) cancelAnimationFrame(raf);
        else raf = requestAnimationFrame(loop);
      });
    }
  }
})();
