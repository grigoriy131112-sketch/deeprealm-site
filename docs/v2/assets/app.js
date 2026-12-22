(function () {
  const cfg = window.DR_CONFIG || {};
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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

  window.addEventListener(
    "pointermove",
    (e) => {
      if (spot) {
        spot.style.opacity = "1";
        spot.style.transform = "translate3d(" + e.clientX + "px," + e.clientY + "px,0)";
      }
    },
    { passive: true }
  );

  document.addEventListener("pointerleave", () => {
    if (spot) spot.style.opacity = "0";
  });

  document.querySelectorAll(".card, .member, .tier, .rule-block, .spec").forEach((el) => {
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", e.clientX - r.left + "px");
      el.style.setProperty("--my", e.clientY - r.top + "px");
    });
  });

  /* seal parallax */

  const hero = document.querySelector(".hero");
  const seal = document.querySelector(".seal");
  if (hero && seal && !reduce) {
    hero.addEventListener(
      "pointermove",
      (e) => {
        const r = hero.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        seal.style.setProperty("--sx", (x * 20).toFixed(2) + "px");
        seal.style.setProperty("--sy", (y * 16).toFixed(2) + "px");
      },
      { passive: true }
    );
    hero.addEventListener("pointerleave", () => {
      seal.style.setProperty("--sx", "0px");
      seal.style.setProperty("--sy", "0px");
    });
  }

  /* embers */

  const embers = document.getElementById("embers");
  if (embers && !reduce) {
    const ectx = embers.getContext("2d");
    let ew = 0,
      eh = 0,
      parts = [],
      raf = 0,
      visible = true;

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
      const n = Math.max(36, Math.min(130, Math.round((ew * eh) / 15000)));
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

    function eframe() {
      ectx.clearRect(0, 0, ew, eh);
      ectx.globalCompositeOperation = "lighter";
      for (let i = 0; i < parts.length; i++) {
        const p = parts[i];
        p.y += p.vy;
        p.sway += 0.01;
        p.x += Math.sin(p.sway) * 0.16;
        if (p.y < -10) {
          p.y = eh + 10;
          p.x = Math.random() * ew;
        }
        const alpha = p.a * (0.6 + 0.4 * Math.sin(p.sway * 1.6));
        ectx.fillStyle = p.ember
          ? "rgba(212, 105, 63," + alpha.toFixed(3) + ")"
          : "rgba(147, 166, 168," + alpha.toFixed(3) + ")";
        ectx.beginPath();
        ectx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ectx.fill();
      }
      ectx.globalCompositeOperation = "source-over";
      if (visible) raf = requestAnimationFrame(eframe);
    }

    esize();
    eseed();
    raf = requestAnimationFrame(eframe);
    window.addEventListener("resize", () => {
      clearTimeout(embers._t);
      embers._t = setTimeout(() => {
        esize();
        eseed();
      }, 180);
    });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        cancelAnimationFrame(raf);
        visible = false;
      } else if (!visible) {
        visible = true;
        raf = requestAnimationFrame(eframe);
      }
    });
  }

  /* copy character template */

  const copyBtn = document.querySelector("[data-copy-template]");
  const templateSrc = document.getElementById("template-text");
  if (copyBtn && templateSrc) {
    const label = copyBtn.textContent;
    copyBtn.addEventListener("click", async () => {
      const text = templateSrc.textContent.trim();
      try {
        await navigator.clipboard.writeText(text);
      } catch (err) {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); } catch (e) {}
        ta.remove();
      }
      copyBtn.textContent = "Скопировано";
      setTimeout(() => (copyBtn.textContent = label), 1600);
    });
  }
  /* game formats: filters and pick */

  const copyText = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (err) {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); } catch (e) {}
      ta.remove();
      return false;
    }
  };

  const formatCards = document.querySelectorAll(".format-card");
  const formatFilters = document.querySelectorAll("[data-format-filter]");
  const formatEmpty = document.querySelector(".format-empty");

  if (formatCards.length && formatFilters.length) {
    const activeFilters = new Set();

    const applyFormatFilter = () => {
      let shown = 0;
      formatCards.forEach((card) => {
        const gm = card.dataset.gm;
        const dice = card.dataset.dice;
        const fight = card.dataset.fight;
        const ok =
          (!activeFilters.has("gm") || gm !== "none") &&
          (!activeFilters.has("nogm") || gm === "none") &&
          (!activeFilters.has("dice") || dice !== "none") &&
          (!activeFilters.has("nodice") || dice === "none") &&
          (!activeFilters.has("nofight") || fight === "no");
        card.hidden = !ok;
        if (ok) shown += 1;
      });
      if (formatEmpty) formatEmpty.hidden = shown !== 0;
    };

    formatFilters.forEach((btn) => {
      btn.addEventListener("click", () => {
        const filter = btn.dataset.formatFilter;
        if (filter === "all") activeFilters.clear();
        else if (activeFilters.has(filter)) activeFilters.delete(filter);
        else activeFilters.add(filter);

        formatFilters.forEach((b) => {
          const isAll = b.dataset.formatFilter === "all";
          const on = isAll ? activeFilters.size === 0 : activeFilters.has(b.dataset.formatFilter);
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", String(on));
        });
        applyFormatFilter();
      });
    });
  }

  const pickNote = document.getElementById("formatPickNote");

  document.querySelectorAll("[data-pick]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const name = btn.dataset.pick;
      const text = "Хочу играть в формате «" + name + "».";
      await copyText(text);

      document.querySelectorAll(".format-card.is-picked").forEach((card) => card.classList.remove("is-picked"));
      const card = btn.closest(".format-card");
      if (card) card.classList.add("is-picked");
      if (pickNote) pickNote.textContent = "Скопировано: " + text + " Вставь это сообщение Анкетологу, совладельцу или владельцу.";

      const label = btn.textContent;
      btn.textContent = "Скопировано";
      setTimeout(() => { btn.textContent = label; }, 1600);
    });
  });

})();
