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
  if (embers && !reduce && !document.querySelector(".eye-bg")) {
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

  /* eye of sauron, realistic hero backdrop */

  const eye = document.getElementById("eye");
  if (eye) {
    let ctx = eye.getContext("2d");
    const layer = document.createElement("canvas");
    const lctx = layer.getContext("2d");
    if (ctx) {
      let W = 0, H = 0, DPR = 1, raf = 0, visible = true;
      const px = { x: 0, y: 0 };

  const emberSprite = (function () {
    const s = 64;
    const c = document.createElement("canvas");
    c.width = c.height = s;
    const g = c.getContext("2d");
    const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    grd.addColorStop(0, "rgba(255, 255, 235, 1)");
    grd.addColorStop(0.22, "rgba(255, 210, 120, .95)");
    grd.addColorStop(0.55, "rgba(255, 110, 30, .38)");
    grd.addColorStop(1, "rgba(255, 40, 0, 0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, s, s);
    return c;
  })();

  function hash(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return x - Math.floor(x);
  }

  const fibers = [];
  for (let i = 0; i < 460; i++) {
    fibers.push({
      a: hash(i) * Math.PI * 2,
      len: 0.7 + hash(i + 7) * 0.3,
      w: 0.7 + hash(i + 13) * 1.9,
      tone: hash(i + 21),
      alpha: 0.18 + hash(i + 29) * 0.5,
      ph: hash(i + 37) * Math.PI * 2
    });
  }

  const particles = [];
  function resetParticle(p, initial) {
    p.ang = -Math.PI * (0.08 + Math.random() * 0.84);
    p.rad = 1 + Math.random() * 0.35;
    p.life = initial ? Math.random() * 2.4 : 0;
    p.max = 1.6 + Math.random() * 2.2;
    p.size = 1.4 + Math.random() * 4.2;
    p.vy = 18 + Math.random() * 46;
    p.vx = (Math.random() - 0.5) * 16;
    p.wob = Math.random() * Math.PI * 2;
    p.wobSpeed = 0.7 + Math.random() * 1.8;
  }
  for (let i = 0; i < 30; i++) {
    const p = {};
    resetParticle(p, true);
    particles.push(p);
  }

  function almond(cx, cy, aw, ahT, ahB) {
    ctx.beginPath();
    ctx.moveTo(cx - aw, cy);
    ctx.bezierCurveTo(cx - aw * 0.55, cy - ahT * 1.18, cx + aw * 0.55, cy - ahT * 1.18, cx + aw, cy);
    ctx.bezierCurveTo(cx + aw * 0.55, cy + ahB * 1.18, cx - aw * 0.55, cy + ahB * 1.18, cx - aw, cy);
    ctx.closePath();
  }

  function upperPoint(cx, cy, aw, ahT, s) {
    const p0x = -aw, p0y = 0;
    const p1x = -aw * 0.55, p1y = -ahT * 1.18;
    const p2x = aw * 0.55, p2y = -ahT * 1.18;
    const p3x = aw, p3y = 0;
    const u = 1 - s;
    const x = u * u * u * p0x + 3 * u * u * s * p1x + 3 * u * s * s * p2x + s * s * s * p3x;
    const y = u * u * u * p0y + 3 * u * u * s * p1y + 3 * u * s * s * p2y + s * s * s * p3y;
    const dx = 3 * u * u * (p1x - p0x) + 6 * u * s * (p2x - p1x) + 3 * s * s * (p3x - p2x);
    const dy = 3 * u * u * (p1y - p0y) + 6 * u * s * (p2y - p1y) + 3 * s * s * (p3y - p2y);
    const l = Math.hypot(dx, dy) || 1;
    return { x: cx + x, y: cy + y, nx: dy / l, ny: -dx / l, dx: dx / l, dy: dy / l };
  }

  function fireBlob(x, y, nx, ny, r, t, ph, alpha) {
    const wob = Math.sin(t * 2.2 + ph) * r * 0.3;
    const bx = x + nx * r * 0.35 - ny * wob;
    const by = y + ny * r * 0.35 + nx * wob;
    ctx.globalAlpha = Math.min(0.85, alpha * 2.6);
    ctx.drawImage(emberSprite, bx - r, by - r, r * 2, r * 2);
    ctx.globalAlpha = 1;
  }

  function flame(x, y, nx, ny, len, wid, t, ph, hot) {
    const sway = Math.sin(t * 2.6 + ph) * 0.45 + Math.sin(t * 6.3 + ph * 1.7) * 0.18;
    const tx = x + nx * len - ny * len * sway * 0.6;
    const ty = y + ny * len + nx * len * sway * 0.6;
    const px = -ny, py = nx;
    const g = ctx.createLinearGradient(x, y, tx, ty);
    g.addColorStop(0, hot ? "rgba(255, 248, 215, .7)" : "rgba(255, 210, 145, .45)");
    g.addColorStop(0.3, "rgba(255, 170, 60, .45)");
    g.addColorStop(0.7, "rgba(225, 70, 10, .18)");
    g.addColorStop(1, "rgba(120, 10, 0, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(x - px * wid, y - py * wid);
    ctx.quadraticCurveTo(
      x + nx * len * 0.45 - px * wid * 0.5,
      y + ny * len * 0.45 - py * wid * 0.5,
      tx, ty
    );
    ctx.quadraticCurveTo(
      x + nx * len * 0.45 + px * wid * 0.5,
      y + ny * len * 0.45 + py * wid * 0.5,
      x + px * wid, y + py * wid
    );
    ctx.closePath();
    ctx.fill();
  }

  function drawEye(t, cx, cy, ER) {
    const aw = ER * 1.24;
    const ahT = ER * 1.0;
    const ahB = ER * 0.92;
    const IR = ER * 0.70;

    ctx.save();
    almond(cx, cy, aw, ahT, ahB);
    ctx.clip();

    const sclera = ctx.createRadialGradient(cx, cy, IR * 0.9, cx, cy, ER * 1.05);
    sclera.addColorStop(0, "#1c0a07");
    sclera.addColorStop(0.55, "#0f0403");
    sclera.addColorStop(1, "#040101");
    ctx.fillStyle = sclera;
    ctx.beginPath();
    ctx.arc(cx, cy, ER, 0, Math.PI * 2);
    ctx.fill();

    const sph = ctx.createRadialGradient(cx - ER * 0.35, cy - ER * 0.4, ER * 0.1, cx, cy, ER * 1.05);
    sph.addColorStop(0, "rgba(255, 180, 120, .10)");
    sph.addColorStop(0.55, "rgba(120, 40, 20, .04)");
    sph.addColorStop(1, "rgba(0, 0, 0, .55)");
    ctx.fillStyle = sph;
    ctx.beginPath();
    ctx.arc(cx, cy, ER, 0, Math.PI * 2);
    ctx.fill();

    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, ER, 0, Math.PI * 2);
    ctx.clip();
    for (let i = 0; i < 12; i++) {
      const a = hash(i + 101) * Math.PI * 2;
      const r0 = IR * (0.92 + hash(i + 111) * 0.2);
      const r1 = ER * (0.98 + hash(i + 121) * 0.12);
      ctx.strokeStyle = "rgba(150, 30, 16, " + (0.10 + hash(i + 131) * 0.16).toFixed(3) + ")";
      ctx.lineWidth = 0.8 + hash(i + 141) * 1.4;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
      ctx.quadraticCurveTo(
        cx + Math.cos(a + 0.18) * (r0 + r1) * 0.5,
        cy + Math.sin(a + 0.18) * (r0 + r1) * 0.5,
        cx + Math.cos(a + 0.05) * r1,
        cy + Math.sin(a + 0.05) * r1
      );
      ctx.stroke();
    }
    const lidShadow = ctx.createLinearGradient(cx, cy - ER, cx, cy - ER * 0.15);
    lidShadow.addColorStop(0, "rgba(0, 0, 0, .8)");
    lidShadow.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = lidShadow;
    ctx.fillRect(cx - ER, cy - ER, ER * 2, ER * 0.95);

    const bottomShadow = ctx.createLinearGradient(cx, cy + ER, cx, cy + ER * 0.2);
    bottomShadow.addColorStop(0, "rgba(0, 0, 0, .65)");
    bottomShadow.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = bottomShadow;
    ctx.fillRect(cx - ER, cy + ER * 0.05, ER * 2, ER * 0.95);
    ctx.restore();

    const iris = ctx.createRadialGradient(cx, cy, IR * 0.08, cx, cy, IR);
    iris.addColorStop(0, "#fff6cf");
    iris.addColorStop(0.22, "#ffd27a");
    iris.addColorStop(0.5, "#ff8f2e");
    iris.addColorStop(0.78, "#c33a12");
    iris.addColorStop(0.94, "#6d1406");
    iris.addColorStop(1, "#2c0703");
    ctx.fillStyle = iris;
    ctx.beginPath();
    ctx.arc(cx, cy, IR, 0, Math.PI * 2);
    ctx.fill();

    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, IR, 0, Math.PI * 2);
    ctx.clip();
    const prx = IR * 0.105, pry = IR * 0.54;
    for (let i = 0; i < fibers.length; i++) {
      const f = fibers[i];
      const ca = Math.cos(f.a), sa = Math.sin(f.a);
      const hit = 1 / Math.sqrt((ca / prx) * (ca / prx) + (sa / pry) * (sa / pry));
      const r0 = hit * 1.06;
      const r1 = IR * f.len;
      if (r1 <= r0) continue;
      const flick = 0.78 + 0.22 * Math.sin(t * 1.6 + f.ph);
      let col;
      if (f.tone > 0.86) col = "255, 246, 205";
      else if (f.tone > 0.6) col = "255, 210, 130";
      else if (f.tone > 0.32) col = "255, 150, 60";
      else col = "190, 52, 20";
      ctx.strokeStyle = "rgba(" + col + ", " + (f.alpha * flick).toFixed(3) + ")";
      ctx.lineWidth = f.w;
      const rm = (r0 + r1) * 0.5;
      const off = (hash(i + 41) - 0.5) * IR * 0.09;
      ctx.beginPath();
      ctx.moveTo(cx + ca * r0, cy + sa * r0);
      ctx.quadraticCurveTo(cx + ca * rm - sa * off, cy + sa * rm + ca * off, cx + ca * r1, cy + sa * r1);
      ctx.stroke();
    }

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < 26; i++) {
      const a = hash(i + 501) * Math.PI * 2;
      const rr = IR * (0.16 + hash(i + 511) * 0.4);
      const bx = cx + Math.cos(a) * rr;
      const by = cy + Math.sin(a) * rr;
      const sz = IR * (0.04 + hash(i + 521) * 0.09);
      const fl = 0.6 + 0.4 * Math.sin(t * 3.1 + hash(i + 531) * 6.28);
      const gg = ctx.createRadialGradient(bx, by, 0, bx, by, sz);
      gg.addColorStop(0, "rgba(255, 235, 170, " + (0.16 * fl).toFixed(3) + ")");
      gg.addColorStop(1, "rgba(255, 90, 20, 0)");
      ctx.fillStyle = gg;
      ctx.beginPath();
      ctx.arc(bx, by, sz, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    for (let i = 0; i < 240; i++) {
      const a = hash(i + 601) * Math.PI * 2;
      const rr = IR * (0.3 + hash(i + 611) * 0.68);
      const bx = cx + Math.cos(a) * rr;
      const by = cy + Math.sin(a) * rr;
      const sz = 0.6 + hash(i + 621) * 1.8;
      ctx.fillStyle = hash(i + 631) > 0.5 ? "rgba(80, 10, 4, .18)" : "rgba(255, 225, 160, .10)";
      ctx.beginPath();
      ctx.arc(bx, by, sz, 0, Math.PI * 2);
      ctx.fill();
    }

    for (let i = 0; i < 7; i++) {
      const rr = IR * (0.3 + i * 0.1);
      ctx.strokeStyle = "rgba(255, 190, 110, " + (0.05 + hash(i + 201) * 0.05).toFixed(3) + ")";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(cx, cy, rr, 0, Math.PI * 2);
      ctx.stroke();
    }

    const hot = ctx.createRadialGradient(cx, cy, prx * 0.4, cx, cy, IR * 0.5);
    hot.addColorStop(0, "rgba(255, 250, 220, .55)");
    hot.addColorStop(0.45, "rgba(255, 200, 110, .22)");
    hot.addColorStop(1, "rgba(255, 140, 60, 0)");
    ctx.fillStyle = hot;
    ctx.beginPath();
    ctx.arc(cx, cy, IR * 0.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(255, 150, 60, .45)";
    ctx.lineWidth = IR * 0.035;
    ctx.beginPath();
    ctx.arc(cx, cy, IR * 0.995, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = "rgba(38, 6, 2, .85)";
    ctx.lineWidth = IR * 0.07;
    ctx.beginPath();
    ctx.arc(cx, cy, IR * 0.96, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = "rgba(255, 244, 200, .35)";
    ctx.lineWidth = IR * 0.02;
    ctx.beginPath();
    ctx.arc(cx, cy, IR * 0.3, 0, Math.PI * 2);
    ctx.stroke();

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < 0; i++) {
      const a = -Math.PI / 2 + (hash(i + 801) - 0.5) * 2.0;
      const bx = cx + Math.cos(a) * IR * 0.2;
      const by = cy + Math.sin(a) * IR * 0.2;
      const ph = hash(i + 811) * 6.28;
      const fl = 0.6 + 0.4 * Math.sin(t * 2.8 + ph);
      const len = IR * (0.15 + hash(i + 821) * 0.3) * fl;
      flame(bx, by, Math.cos(a) * 0.25, -0.95, len, IR * 0.025, t, ph, false);
    }
    ctx.restore();

    ctx.restore();

    const pupil = ctx.createRadialGradient(cx, cy, 0, cx, cy, pry);
    pupil.addColorStop(0, "#000000");
    pupil.addColorStop(0.7, "#050101");
    pupil.addColorStop(1, "#1c0502");
    ctx.fillStyle = pupil;
    ctx.beginPath();
    ctx.ellipse(cx, cy, prx, pry, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(255, 190, 110, .75)";
    ctx.lineWidth = Math.max(1, IR * 0.012);
    ctx.shadowColor = "rgba(255, 140, 50, .9)";
    ctx.shadowBlur = IR * 0.09;
    ctx.beginPath();
    ctx.ellipse(cx, cy, prx, pry, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.shadowBlur = 0;

    const gl = ctx.createRadialGradient(cx - IR * 0.34, cy - IR * 0.42, 0, cx - IR * 0.34, cy - IR * 0.42, IR * 0.55);
    gl.addColorStop(0, "rgba(255, 255, 255, .30)");
    gl.addColorStop(0.5, "rgba(255, 245, 220, .08)");
    gl.addColorStop(1, "rgba(255, 245, 220, 0)");
    ctx.fillStyle = gl;
    ctx.beginPath();
    ctx.ellipse(cx - IR * 0.3, cy - IR * 0.36, IR * 0.42, IR * 0.26, -0.6, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "rgba(255, 255, 255, .55)";
    ctx.beginPath();
    ctx.ellipse(cx - IR * 0.36, cy - IR * 0.44, IR * 0.05, IR * 0.03, -0.6, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawPupil(cx, cy, IR) {
    const prx = IR * 0.105, pry = IR * 0.54;
    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, pry);
    g.addColorStop(0, "#000000");
    g.addColorStop(0.72, "#020101");
    g.addColorStop(1, "#150402");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(cx, cy, prx, pry, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(255, 190, 110, .5)";
    ctx.lineWidth = Math.max(1, IR * 0.012);
    ctx.shadowColor = "rgba(255, 140, 50, .8)";
    ctx.shadowBlur = IR * 0.08;
    ctx.beginPath();
    ctx.ellipse(cx, cy, prx, pry, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.shadowBlur = 0;

    ctx.fillStyle = "rgba(255, 255, 255, .45)";
    ctx.beginPath();
    ctx.ellipse(cx - IR * 0.36, cy - IR * 0.44, IR * 0.05, IR * 0.03, -0.6, 0, Math.PI * 2);
    ctx.fill();
  }

  function drawLids(t, cx, cy, ER) {
    const aw = ER * 1.24;
    const ahT = ER * 1.0;
    const ahB = ER * 0.92;

    const lidGrad = ctx.createRadialGradient(cx, cy, ER * 0.86, cx, cy, ER * 1.55);
    lidGrad.addColorStop(0, "rgba(58, 20, 9, .95)");
    lidGrad.addColorStop(0.5, "rgba(26, 10, 6, .92)");
    lidGrad.addColorStop(1, "rgba(4, 1, 1, 0)");
    ctx.fillStyle = lidGrad;
    ctx.beginPath();
    ctx.moveTo(cx - aw, cy);
    ctx.bezierCurveTo(cx - aw * 0.55, cy - ahT * 1.18, cx + aw * 0.55, cy - ahT * 1.18, cx + aw, cy);
    ctx.lineTo(cx + aw * 1.35, cy - ER * 1.5);
    ctx.lineTo(cx - aw * 1.35, cy - ER * 1.5);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = lidGrad;
    ctx.beginPath();
    ctx.moveTo(cx - aw, cy);
    ctx.bezierCurveTo(cx - aw * 0.55, cy + ahB * 1.18, cx + aw * 0.55, cy + ahB * 1.18, cx + aw, cy);
    ctx.lineTo(cx + aw * 1.35, cy + ER * 1.5);
    ctx.lineTo(cx - aw * 1.35, cy + ER * 1.5);
    ctx.closePath();
    ctx.fill();

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const rim = ctx.createLinearGradient(cx - aw, cy, cx + aw, cy);
    rim.addColorStop(0, "rgba(255, 120, 40, .10)");
    rim.addColorStop(0.5, "rgba(255, 190, 110, .42)");
    rim.addColorStop(1, "rgba(255, 120, 40, .10)");
    ctx.strokeStyle = rim;
    ctx.lineWidth = Math.max(2, ER * 0.016);
    ctx.shadowColor = "rgba(255, 140, 60, .8)";
    ctx.shadowBlur = ER * 0.06;
    ctx.beginPath();
    ctx.moveTo(cx - aw, cy);
    ctx.bezierCurveTo(cx - aw * 0.55, cy - ahT * 1.18, cx + aw * 0.55, cy - ahT * 1.18, cx + aw, cy);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx - aw, cy);
    ctx.bezierCurveTo(cx - aw * 0.55, cy + ahB * 1.18, cx + aw * 0.55, cy + ahB * 1.18, cx + aw, cy);
    ctx.stroke();
    ctx.restore();

    ctx.strokeStyle = "rgba(0, 0, 0, .5)";
    ctx.lineWidth = ER * 0.02;
    ctx.beginPath();
    ctx.moveTo(cx - aw * 1.04, cy - ahT * 0.24);
    ctx.bezierCurveTo(cx - aw * 0.5, cy - ahT * 1.42, cx + aw * 0.5, cy - ahT * 1.42, cx + aw * 1.04, cy - ahT * 0.24);
    ctx.stroke();

    for (let i = 0; i < 220; i++) {
      const s = hash(i + 701);
      const pt = upperPoint(cx, cy, aw, ahT, Math.min(0.995, Math.max(0.005, s)));
      const d = ER * (0.02 + hash(i + 711) * 0.22);
      const bx = pt.x + pt.nx * d;
      const by = pt.y + pt.ny * d;
      const sz = 0.6 + hash(i + 721) * 2.2;
      ctx.fillStyle = hash(i + 731) > 0.5 ? "rgba(70, 26, 14, .16)" : "rgba(255, 150, 90, .05)";
      ctx.beginPath();
      ctx.arc(bx, by, sz, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawFlames(t, cx, cy, ER) {
    const aw = ER * 1.24;
    const ahT = ER * 1.0;
    const ahB = ER * 0.92;

    ctx.save();
    ctx.globalCompositeOperation = "lighter";

    const halo = ctx.createRadialGradient(cx, cy, ER * 0.9, cx, cy, ER * 1.9);
    halo.addColorStop(0, "rgba(255, 120, 40, .16)");
    halo.addColorStop(0.5, "rgba(255, 80, 20, .06)");
    halo.addColorStop(1, "rgba(255, 60, 10, 0)");
    ctx.fillStyle = halo;
    ctx.fillRect(cx - ER * 2.2, cy - ER * 2.2, ER * 4.4, ER * 4.4);

    for (let i = 0; i < 26; i++) {
      const s = (i + 0.5) / 26;
      const pt = upperPoint(cx, cy, aw, ahT, s);
      const ph = hash(i + 301) * Math.PI * 2;
      const flick = 0.55 + 0.45 * Math.sin(t * 2.7 + ph) * Math.sin(t * 1.1 + ph * 0.6);
      const r = ahT * (0.09 + hash(i + 311) * 0.24) * (0.6 + flick * 0.7);
      fireBlob(pt.x, pt.y, pt.nx, pt.ny, r, t, ph, 0.10 + 0.08 * hash(i + 321));
    }

    for (let i = 0; i < 12; i++) {
      const s = (i + 0.5) / 12;
      const pt = upperPoint(cx, cy, aw, ahT, s);
      const edge = 0.3 + 0.7 * Math.sin(s * Math.PI);
      const ph = hash(i + 331) * Math.PI * 2;
      const flick = 0.6 + 0.4 * Math.sin(t * 3.3 + ph) * Math.sin(t * 1.4 + ph * 0.7);
      const len = ahT * (0.12 + edge * 0.52) * (0.6 + hash(i + 341) * 0.6) * (0.7 + flick * 0.5);
      const wid = ER * 0.034 * (0.6 + hash(i + 351) * 0.8);
      flame(pt.x, pt.y, pt.nx, pt.ny, len, wid, t, ph, hash(i + 361) > 0.45);
    }

    for (let i = 0; i < 6; i++) {
      const s = (i + 0.5) / 6;
      const u = 1 - s;
      const p0x = -aw, p0y = 0;
      const p1x = -aw * 0.55, p1y = ahB * 1.18;
      const p2x = aw * 0.55, p2y = ahB * 1.18;
      const p3x = aw, p3y = 0;
      const x = u * u * u * p0x + 3 * u * u * s * p1x + 3 * u * s * s * p2x + s * s * s * p3x;
      const y = u * u * u * p0y + 3 * u * u * s * p1y + 3 * u * s * s * p2y + s * s * s * p3y;
      const ph = hash(i + 401) * Math.PI * 2;
      const r = ahB * (0.05 + hash(i + 411) * 0.10) * (0.7 + 0.3 * Math.sin(t * 2.6 + ph));
      fireBlob(cx + x, cy + y, 0, 1, r, t, ph, 0.12);
    }

    ctx.restore();
  }

  function drawEmbers(t, dt, cx, cy, ER) {
    const aw = ER * 1.24;
    const ahT = ER * 1.0;

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.life += dt;
      if (p.life > p.max) {
        resetParticle(p, false);
        continue;
      }
      const k = p.life / p.max;
      const s = (p.ang + Math.PI) / Math.PI;
      const pt = upperPoint(cx, cy, aw, ahT, Math.min(0.999, Math.max(0.001, s)));
      const wob = Math.sin(p.life * p.wobSpeed * 2 + p.wob) * 14;
      const x = pt.x + wob + p.vx * p.life;
      const y = pt.y - p.vy * p.life - p.life * p.life * 6;
      const a = Math.sin(k * Math.PI) * 0.85;
      const sz = p.size * (0.5 + k * 0.8);
      ctx.globalAlpha = a;
      ctx.drawImage(emberSprite, x - sz, y - sz, sz * 2, sz * 2);
    }
    ctx.globalAlpha = 1;
    ctx.restore();
  }


      function buildStatic() {
        const ER = Math.min(W * 0.36, H * 0.30);
        lctx.setTransform(DPR, 0, 0, DPR, 0, 0);
        lctx.clearRect(0, 0, W, H);
        const real = ctx;
        ctx = lctx;
        drawEye(0.6, W / 2, H * 0.46, ER);
        drawLids(0.6, W / 2, H * 0.46, ER);
        ctx = real;
      }

      function esizeEye() {
        const rect = eye.parentElement.getBoundingClientRect();
        DPR = 0.4;
        W = Math.max(320, rect.width);
        H = Math.max(320, rect.height);
        eye.width = Math.round(W * DPR);
        eye.height = Math.round(H * DPR);
        ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
        layer.width = eye.width;
        layer.height = eye.height;
        buildStatic();
      }

      function drawScene(t, dt) {
        px.x += (((pointer.tx / Math.max(1, window.innerWidth)) - 0.5) * 18 - px.x) * 0.05;
        px.y += (((pointer.ty / Math.max(1, window.innerHeight)) - 0.5) * 12 - px.y) * 0.05;
        const ER = Math.min(W * 0.36, H * 0.30);
        const bob = Math.sin(t * 0.7) * 4;
        const cx = W / 2 + px.x;
        const cy = H * 0.46 + px.y + bob;

        ctx.clearRect(0, 0, W, H);
        ctx.drawImage(layer, px.x, px.y + bob, W, H);
        drawFlames(t, cx, cy, ER);
        drawEmbers(t, dt, cx, cy, ER);
      }

      let last = performance.now();
      let start = last;
      let lastDraw = 0;
      let fpsEl = null, fpsAcc = 0, fpsCnt = 0;
      const lite = location.search.indexOf("lite") !== -1;
      if (location.search.indexOf("fps") !== -1) {
        fpsEl = document.createElement("div");
        fpsEl.style.cssText = "position:fixed;left:12px;bottom:12px;z-index:9999;font:600 14px monospace;color:#7dffa0;background:#000a;padding:6px 10px;border-radius:6px";
        document.body.appendChild(fpsEl);
      }

      function loop(now) {
        raf = 0;
        const dt = Math.min(0.05, (now - last) / 1000);
        last = now;
        if (!lite && now - lastDraw >= 32) {
          const drawDt = Math.min(0.12, (now - lastDraw) / 1000);
          lastDraw = now;
          drawScene((now - start) / 1000, drawDt);
        }
        if (fpsEl) {
          fpsAcc += dt;
          fpsCnt++;
          if (fpsCnt >= 20) {
            fpsEl.textContent = Math.round(fpsCnt / fpsAcc) + " fps / " + (fpsAcc * 1000 / fpsCnt).toFixed(1) + " ms";
            fpsAcc = 0;
            fpsCnt = 0;
          }
        }
        if (visible && !reduce) raf = requestAnimationFrame(loop);
      }

      function play() {
        if (reduce || raf) return;
        last = performance.now();
        raf = requestAnimationFrame(loop);
      }

      esizeEye();
      if (reduce) drawScene(0.6, 0);
      else play();

      window.addEventListener("resize", () => {
        clearTimeout(eye._t);
        eye._t = setTimeout(() => {
          esizeEye();
          if (reduce) drawScene(0.6, 0);
        }, 200);
      });

      const hero = eye.closest(".hero");
      if (hero && "IntersectionObserver" in window) {
        new IntersectionObserver((entries) => {
          visible = entries[0].isIntersecting;
          if (visible) play();
          else if (raf) { cancelAnimationFrame(raf); raf = 0; }
        }, { threshold: 0 }).observe(hero);
      }

      document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
          if (raf) { cancelAnimationFrame(raf); raf = 0; }
        } else if (visible) {
          play();
        }
      });
    }
  }
})();
