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

  /* eye of sauron */

  const eye = document.getElementById("eye");
  if (eye) {
    const ctx = eye.getContext("2d");
    if (ctx) {
      let S = 0, dpr = 1, raf = 0;

      function rand(i) {
        const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
        return x - Math.floor(x);
      }

      function esizeEye() {
        const rect = eye.getBoundingClientRect();
        dpr = Math.min(window.devicePixelRatio || 1, 2);
        S = Math.max(120, rect.width || 200);
        eye.width = Math.round(S * dpr);
        eye.height = Math.round(S * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }

      function draw(t) {
        const c = S / 2;
        const R = S * 0.255;
        ctx.clearRect(0, 0, S, S);
        ctx.save();
        const pulse = 1 + Math.sin(t * 0.0016) * 0.015;
        ctx.translate(c, c);
        ctx.scale(pulse, pulse);
        ctx.translate(-c, -c);

        const glow = ctx.createRadialGradient(c, c, R * 0.5, c, c, R * 1.9);
        glow.addColorStop(0, "rgba(255, 150, 80, .30)");
        glow.addColorStop(0.45, "rgba(255, 110, 60, .12)");
        glow.addColorStop(1, "rgba(255, 80, 40, 0)");
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, S, S);

        ctx.save();
        ctx.translate(c, c);
        ctx.rotate(t * 0.00004);
        for (let i = 0; i < 56; i++) {
          const a = (i / 56) * Math.PI * 2;
          const r = R * 1.50;
          ctx.save();
          ctx.translate(Math.cos(a) * r, Math.sin(a) * r);
          ctx.rotate(a + Math.PI / 2);
          const h = rand(i) * 0.5 + 0.5;
          ctx.strokeStyle = "rgba(255," + (70 + Math.floor(rand(i + 9) * 60)) + ",60," + (0.25 + rand(i + 3) * 0.45).toFixed(3) + ")";
          ctx.lineWidth = Math.max(1.2, S * 0.007);
          ctx.beginPath();
          ctx.moveTo(-2 * h, -6);
          ctx.quadraticCurveTo(3 * h, 0, -1 * h, 6);
          ctx.moveTo(-2 * h, -6);
          ctx.lineTo(2 * h, -8);
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();

        ctx.globalCompositeOperation = "lighter";
        for (let i = 0; i < 110; i++) {
          const a = (i / 110) * Math.PI * 2 + Math.sin(t * 0.0008 + i) * 0.02;
          const flick = 0.75 + 0.25 * Math.sin(t * 0.004 + i * 1.7);
          const len = R * (0.14 + rand(i) * 0.26) * flick;
          const w = 0.012 + rand(i + 5) * 0.012;
          const x1 = c + Math.cos(a - w) * R * 0.97;
          const y1 = c + Math.sin(a - w) * R * 0.97;
          const x2 = c + Math.cos(a + w) * R * 0.97;
          const y2 = c + Math.sin(a + w) * R * 0.97;
          const x3 = c + Math.cos(a) * (R + len);
          const y3 = c + Math.sin(a) * (R + len);
          const g = ctx.createLinearGradient(x1, y1, x3, y3);
          g.addColorStop(0, "rgba(255, 210, 110, .55)");
          g.addColorStop(1, "rgba(255, 70, 20, 0)");
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x3, y3);
          ctx.lineTo(x2, y2);
          ctx.closePath();
          ctx.fill();
        }
        ctx.globalCompositeOperation = "source-over";

        const iris = ctx.createRadialGradient(c, c, R * 0.1, c, c, R);
        iris.addColorStop(0, "#ffe9b0");
        iris.addColorStop(0.30, "#ffc06a");
        iris.addColorStop(0.62, "#f26a2e");
        iris.addColorStop(0.86, "#b3301a");
        iris.addColorStop(1, "#5e120b");
        ctx.fillStyle = iris;
        ctx.beginPath();
        ctx.arc(c, c, R, 0, Math.PI * 2);
        ctx.fill();

        ctx.save();
        ctx.translate(c, c);
        ctx.rotate(t * 0.00008);
        for (let i = 0; i < 90; i++) {
          const a = rand(i) * Math.PI * 2;
          const r0 = R * (0.30 + rand(i + 1) * 0.18);
          const r1 = R * (0.86 + rand(i + 2) * 0.1);
          ctx.strokeStyle = "rgba(" + (90 + Math.floor(rand(i + 4) * 60)) + ",20,10," + (0.12 + rand(i + 6) * 0.22).toFixed(3) + ")";
          ctx.lineWidth = 1 + rand(i + 7);
          ctx.beginPath();
          ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
          ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
          ctx.stroke();
        }
        ctx.restore();

        ctx.strokeStyle = "rgba(255, 200, 130, .7)";
        ctx.lineWidth = Math.max(1.5, S * 0.006);
        ctx.beginPath();
        ctx.arc(c, c, R * 0.995, 0, Math.PI * 2);
        ctx.stroke();

        const dil = 1 + Math.sin(t * 0.0012) * 0.06;
        ctx.save();
        ctx.translate(c, c);
        ctx.beginPath();
        ctx.ellipse(0, 0, R * 0.115, R * 0.46 * dil, 0, 0, Math.PI * 2);
        ctx.fillStyle = "#140502";
        ctx.shadowColor = "rgba(255, 120, 40, .9)";
        ctx.shadowBlur = S * 0.06;
        ctx.fill();
        ctx.restore();

        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        const hg = ctx.createRadialGradient(c - R * 0.3, c - R * 0.35, 0, c - R * 0.3, c - R * 0.35, R * 0.5);
        hg.addColorStop(0, "rgba(255, 240, 200, .5)");
        hg.addColorStop(1, "rgba(255, 200, 140, 0)");
        ctx.fillStyle = hg;
        ctx.beginPath();
        ctx.arc(c - R * 0.3, c - R * 0.35, R * 0.5, 0, Math.PI * 2);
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

      window.addEventListener("pointermove", (e) => {
        if (reduce) return;
        const dx = (e.clientX / window.innerWidth - 0.5) * 10;
        const dy = (e.clientY / window.innerHeight - 0.5) * 8;
        eye.style.transform = "translate3d(" + dx.toFixed(2) + "px," + dy.toFixed(2) + "px,0)";
      }, { passive: true });
    }
  }
})();
