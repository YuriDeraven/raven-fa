/* Raven Football Academy: site behaviour (no dependencies, works from file:// too) */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;
  var CFG = window.RFA_CFG || {};

  /* ---------- nav ---------- */
  var nav = $("#nav"), toggle = $("#navToggle");
  function solid() { nav && nav.classList.toggle("is-solid", window.scrollY > 40); }
  solid(); window.addEventListener("scroll", solid, { passive: true });
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      doc.body.style.overflow = open ? "hidden" : "";
    });
    $$("#menu a").forEach(function (a) { a.addEventListener("click", function () { nav.classList.remove("is-open"); doc.body.style.overflow = ""; toggle.setAttribute("aria-expanded", "false"); }); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) toggle.click(); });
  }

  /* ---------- reveal on scroll ---------- */
  var rev = $$(".reveal");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: .12, rootMargin: "0px 0px -6% 0px" });
    rev.forEach(function (el) { io.observe(el); });
    setTimeout(function () { rev.forEach(function (el) { el.classList.add("in"); }); }, 4500); // safety net
  } else { rev.forEach(function (el) { el.classList.add("in"); }); }

  /* ---------- counters ---------- */
  $$("[data-count]").forEach(function (el) {
    var to = parseFloat(el.getAttribute("data-count")), suf = el.getAttribute("data-suffix") || "";
    if (reduce || !("IntersectionObserver" in window)) { el.textContent = to + suf; return; }
    var seen = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return; seen.disconnect();
      var t0 = performance.now(), dur = 1400;
      (function tick(t) { var p = Math.min(1, (t - t0) / dur); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))) + suf; if (p < 1) requestAnimationFrame(tick); })(t0);
    }, { threshold: .4 });
    seen.observe(el);
  });

  /* ---------- dark / light theme toggle ---------- */
  (function () {
    var root = document.documentElement, btn = document.getElementById("themeToggle");
    function cur() { return root.getAttribute("data-theme") === "light" ? "light" : "dark"; }
    function paint() { var m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute("content", cur() === "light" ? "#fdfaf5" : "#12041b"); if (btn) btn.setAttribute("aria-pressed", cur() === "light" ? "true" : "false"); }
    paint();
    if (btn) btn.addEventListener("click", function () {
      var next = cur() === "light" ? "dark" : "light";
      root.classList.add("theme-anim"); root.setAttribute("data-theme", next);
      try { localStorage.setItem("rfa-theme", next); } catch (e) {}
      paint(); setTimeout(function () { root.classList.remove("theme-anim"); }, 600);
    });
  })();

  /* ---------- hero depth + letters that react to mouse / touch ---------- */
  var hero = $(".hero");
  if (hero && !reduce) {
    var bg = $(".hero__bg", hero), ppl = $(".hero__people", hero), wd = $(".hero__word", hero), ltrs = $$(".ltr", hero);
    var tx = 0, ty = 0, cx = 0, cy = 0, sy = 0, running = false;
    function frame() {
      cx += (tx - cx) * .07; cy += (ty - cy) * .07;
      if (bg) bg.style.transform = "translate3d(" + (cx * -8) + "px," + (cy * -5 + sy * .06) + "px,0) scale(1.04)";
      if (wd) wd.style.transform = "translate3d(" + (cx * 22) + "px," + (cy * 12 + sy * .14) + "px,0)";
      if (ppl && ppl.dataset.live) ppl.style.transform = "translate3d(" + (cx * 12) + "px," + (cy * 7 + sy * -.03) + "px,0) scale(1.04)";
      if (Math.abs(tx - cx) > .001 || Math.abs(ty - cy) > .001) requestAnimationFrame(frame); else running = false;
    }
    function kick() { if (!running) { running = true; requestAnimationFrame(frame); } }
    function react(x, y) {
      var r = hero.getBoundingClientRect();
      tx = (x - r.left) / r.width - .5; ty = (y - r.top) / r.height - .5; kick();
      ltrs.forEach(function (l) {
        var b = l.getBoundingClientRect(), mx = b.left + b.width / 2, my = b.top + b.height / 2;
        var dx = (x - mx) / (b.width * 1.5), dy = (y - my) / (b.height * 1.1);
        var inf = Math.exp(-(dx * dx + dy * dy));
        l.style.setProperty("--h", inf.toFixed(3));
        l.style.setProperty("--y", inf.toFixed(3));
        l.style.setProperty("--r", (-dx * inf * 5).toFixed(2));
      });
    }
    function calm() {
      tx = 0; ty = 0; kick();
      ltrs.forEach(function (l) { l.style.setProperty("--h", 0); l.style.setProperty("--y", 0); l.style.setProperty("--r", 0); });
    }
    var burstT;
    function burst() { hero.classList.remove("is-burst"); void hero.offsetWidth; hero.classList.add("is-burst"); clearTimeout(burstT); burstT = setTimeout(function () { hero.classList.remove("is-burst"); }, 1100); }
    hero.addEventListener("mousemove", function (e) { react(e.clientX, e.clientY); });
    hero.addEventListener("mouseleave", calm);
    hero.addEventListener("touchstart", function (e) { var t = e.touches[0]; react(t.clientX, t.clientY); if (!e.target.closest("a,button")) burst(); }, { passive: true });
    hero.addEventListener("touchmove", function (e) { var t = e.touches[0]; react(t.clientX, t.clientY); }, { passive: true });
    hero.addEventListener("touchend", function () { setTimeout(calm, 700); }, { passive: true });
    hero.addEventListener("click", function (e) { if (!e.target.closest("a,button")) burst(); });
    window.addEventListener("scroll", function () { if (window.scrollY < window.innerHeight * 1.2) { sy = window.scrollY; kick(); } }, { passive: true });
    window.addEventListener("deviceorientation", function (e) { if (e.gamma == null) return; tx = Math.max(-.5, Math.min(.5, e.gamma / 60)); ty = Math.max(-.5, Math.min(.5, (e.beta - 45) / 90)); kick(); });
    // let the CSS intro finish, then hand the transforms to JS
    setTimeout(function () { hero.classList.add("is-in"); }, 1700);
    if (ppl) ppl.addEventListener("animationend", function () { ppl.style.animation = "none"; ppl.style.opacity = 1; ppl.style.transform = "scale(1.04)"; ppl.dataset.live = 1; kick(); });
  }

  /* ---------- magnetic buttons ---------- */
  if (fine && !reduce) {
    $$(".btn").forEach(function (b) {
      b.addEventListener("mousemove", function (e) { var r = b.getBoundingClientRect(); b.style.transform = "translate(" + ((e.clientX - r.left - r.width / 2) * .12) + "px," + ((e.clientY - r.top - r.height / 2) * .22) + "px)"; });
      b.addEventListener("mouseleave", function () { b.style.transform = ""; });
    });
  }

  /* ---------- filters ---------- */
  $$("[data-filter-group]").forEach(function (group) {
    var target = $(group.getAttribute("data-filter-group"));
    if (!target) return;
    var key = group.getAttribute("data-key") || "cat";
    var items = $$("[data-" + key + "]", target);
    var more = $(group.getAttribute("data-more") || "#none");
    var step = parseInt(group.getAttribute("data-step") || "0", 10), shown = step;
    var cur = "all";
    function apply() {
      var n = 0, hidden = 0;
      items.forEach(function (it) {
        var ok = cur === "all" || it.getAttribute("data-" + key) === cur;
        var lim = step && ok && n >= shown;
        if (ok) n++;
        it.classList.toggle("is-gone", !ok || lim);
        if (ok && lim) hidden++;
      });
      if (more) more.hidden = hidden === 0;
    }
    $$(".fchip", group).forEach(function (b) {
      b.addEventListener("click", function () {
        $$(".fchip", group).forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", "true"); cur = b.getAttribute("data-v"); shown = step; apply();
      });
    });
    if (more) more.addEventListener("click", function () { shown += step; apply(); });
    apply();
  });

  /* ---------- lightbox ---------- */
  var lb = $("#lb");
  if (lb) {
    var lbImg = $("#lbImg"), lbCap = $("#lbCap"), lbC = $("#lbCount"), list = [], idx = 0, last = null;
    function show(i) {
      idx = (i + list.length) % list.length; var it = list[idx];
      lbImg.src = it.src; lbImg.alt = it.alt || ""; lbCap.textContent = it.alt || ""; lbC.textContent = (idx + 1) + " / " + list.length;
      var one = list.length < 2; $("#lbPrev").hidden = one; $("#lbNext").hidden = one;
    }
    function open(items, i) { list = items; last = doc.activeElement; lb.classList.add("is-open"); doc.body.style.overflow = "hidden"; show(i); $("#lbClose").focus(); }
    function close() { lb.classList.remove("is-open"); doc.body.style.overflow = ""; lbImg.src = ""; if (last && last.focus) last.focus(); }
    $$("[data-lb]").forEach(function (grp) {
      var figs = $$("[data-full]", grp);
      var items = figs.map(function (f) { return { src: f.getAttribute("data-full"), alt: f.getAttribute("data-alt") }; });
      figs.forEach(function (f, i) { f.addEventListener("click", function (e) { e.preventDefault(); open(items, i); }); });
    });
    $$("[data-lb-open]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.preventDefault(); e.stopPropagation();
        var arr = JSON.parse(b.getAttribute("data-lb-open")); open(arr.map(function (a) { return { src: a[0], alt: a[1] }; }), 0);
      });
    });
    $("#lbClose").addEventListener("click", close); $("#lbPrev").addEventListener("click", function () { show(idx - 1); }); $("#lbNext").addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    doc.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") close(); else if (e.key === "ArrowLeft") show(idx - 1); else if (e.key === "ArrowRight") show(idx + 1);
    });
    var sx = null; lb.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) { if (sx == null) return; var d = e.changedTouches[0].clientX - sx; if (Math.abs(d) > 50) show(idx + (d < 0 ? 1 : -1)); sx = null; });
  }

  /* ---------- upcoming trial dates (always the next real weekend) ---------- */
  function nextDays(count) {
    var out = [], d = new Date(); d.setHours(12, 0, 0, 0);
    var b0 = new Date(2026, 11, 20, 0, 0, 0).getTime(), b1 = new Date(2027, 0, 9, 0, 0, 0).getTime(); /* break: 20 Dec 2026 to 8 Jan 2027 */
    for (var i = 0; i < 70 && out.length < count; i++) { d.setDate(d.getDate() + (i ? 1 : 0)); var w = d.getDay(), t = d.getTime(); if ((w === 6 || w === 0) && !(t >= b0 && t < b1) && (i > 0 || new Date().getHours() < 18)) out.push(new Date(d)); }
    return out;
  }
  var fmtL = function (d) { return d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }); };
  var fmtS = function (d) { return d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }); };
  var days = nextDays(6);
  $$("[data-next-trial]").forEach(function (el) { if (days[0]) el.textContent = fmtS(days[0]); });
  $$("[data-next-trial-long]").forEach(function (el) { if (days[0]) el.textContent = fmtL(days[0]); });

  /* ---------- trial form ---------- */
  var form = $("#trialForm");
  if (form) {
    var slot = $("#slot"), brk = $("#bracket"), age = $("#age");
    days.forEach(function (d) { var o = doc.createElement("option"); o.value = fmtL(d); o.textContent = fmtL(d); slot.appendChild(o); });
    (CFG.brackets || []).forEach(function (b) { var o = doc.createElement("option"); o.value = b; o.textContent = b; brk.appendChild(o); });
    var pre = new URLSearchParams(location.search).get("bracket"); if (pre) brk.value = pre;
    function bracketFor(a) { return a <= 8 ? "U-5s – 8s" : a <= 10 ? "U-10" : a <= 13 ? "U-13" : a <= 17 ? "U-16" : ""; }
    age.addEventListener("input", function () { var a = parseInt(age.value, 10); if (a >= 4 && a <= 17 && !brk.dataset.touched) brk.value = bracketFor(a); });
    brk.addEventListener("change", function () { brk.dataset.touched = "1"; });
    var rules = {
      playerName: function (v) { return v.trim().length < 3 ? "Enter the player's full name." : ""; },
      age: function (v) { var n = parseInt(v, 10); return !(n >= 4 && n <= 17) ? "Age must be between 4 and 17." : ""; },
      bracket: function (v) { return !v ? "Choose an age bracket." : ""; },
      gender: function (v) { return !v ? "Select one." : ""; },
      foot: function (v) { return !v ? "Select one." : ""; },
      position: function () { return form.querySelector('input[name="position"]:checked') ? "" : "Pick a position."; },
      guardian: function (v) { return v.trim().length < 3 ? "Enter the parent or guardian's name." : ""; },
      phone: function (v) { return /^(\+?234|0)[789][01]\d{8}$/.test(v.replace(/[\s-]/g, "")) ? "" : "Enter a valid Nigerian phone number."; },
      email: function (v) { return v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? "Enter a valid email address." : ""; },
      slot: function (v) { return !v ? "Choose a date." : ""; }
    };
    function check(name) {
      var f = form.elements[name], v = name === "position" ? "" : (f.value || ""), msg = rules[name] ? rules[name](v) : "";
      var e = form.querySelector('[data-err="' + name + '"]'); if (e) e.textContent = msg;
      if (f && f.setAttribute && f.length === undefined) f.setAttribute("aria-invalid", msg ? "true" : "false");
      return !msg;
    }
    Object.keys(rules).forEach(function (n) { var f = form.elements[n]; if (!f) return; (f.length && !f.tagName ? Array.prototype.slice.call(f) : [f]).forEach(function (x) { x.addEventListener("blur", function () { check(n); }); x.addEventListener("change", function () { check(n); }); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault(); var bad = null;
      Object.keys(rules).forEach(function (n) { if (!check(n) && !bad) bad = n; });
      if (bad) { var el = form.elements[bad]; (el.length && !el.tagName ? el[0] : el).focus(); return; }
      var d = {}; ["playerName", "age", "bracket", "gender", "foot", "guardian", "phone", "email", "slot", "club"].forEach(function (k) { d[k] = (form.elements[k].value || "").trim(); });
      d.position = form.querySelector('input[name="position"]:checked').value;
      var ref = "RFA-" + Math.random().toString(36).slice(2, 8).toUpperCase();
      var sum = [["Player", d.playerName], ["Age · bracket", d.age + " · " + d.bracket], ["Position", d.position], ["Parent / guardian", d.guardian], ["Phone", d.phone], ["Trial date", d.slot]];
      $("#doneRef").textContent = ref;
      $("#doneSum").innerHTML = sum.map(function (r) { return "<div><dt>" + r[0] + "</dt><dd></dd></div>"; }).join("");
      $$("#doneSum dd").forEach(function (dd, i) { dd.textContent = sum[i][1]; });
      var msg = "Hello Raven Football Academy, I would like to book a trial.\n\nReference: " + ref + "\nPlayer: " + d.playerName + "\nAge: " + d.age + " (" + d.bracket + ")\nGender: " + d.gender + "\nPreferred foot: " + d.foot + "\nPosition: " + d.position + (d.club ? "\nPrevious club: " + d.club : "") + "\nParent/guardian: " + d.guardian + "\nPhone: " + d.phone + (d.email ? "\nEmail: " + d.email : "") + "\nTrial date: " + d.slot;
      $("#waBtn").href = "https://wa.me/" + CFG.whatsapp + "?text=" + encodeURIComponent(msg);
      form.hidden = true; $("#done").hidden = false; $("#done").focus(); $("#formCard").scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    });
    $("#againBtn").addEventListener("click", function () { form.reset(); delete brk.dataset.touched; $$("[data-err]", form).forEach(function (x) { x.textContent = ""; }); form.hidden = false; $("#done").hidden = true; $("#playerName").focus(); });
  }

  /* ---------- contact quick message -> WhatsApp ---------- */
  var cf = $("#quickForm");
  if (cf) cf.addEventListener("submit", function (e) {
    e.preventDefault(); var n = cf.elements.name.value.trim(), m = cf.elements.message.value.trim(), ok = true;
    [["name", n.length < 2 ? "Enter your name." : ""], ["message", m.length < 5 ? "Write a short message." : ""]].forEach(function (p) {
      var el = cf.querySelector('[data-err="' + p[0] + '"]'); el.textContent = p[1]; cf.elements[p[0]].setAttribute("aria-invalid", p[1] ? "true" : "false"); if (p[1]) ok = false;
    });
    if (!ok) return;
    window.open("https://wa.me/" + CFG.whatsapp + "?text=" + encodeURIComponent("Hello Raven Football Academy, this is " + n + ".\n\n" + m), "_blank", "noopener");
  });

  /* ---------- map: real OpenStreetMap tiles (Leaflet); the drawn preview stays underneath as a fallback ---------- */
  var mf = $("#mapFrame");
  if (mf) {
    var gok = true;
    doc.addEventListener("securitypolicyviolation", function (e) { if (/frame/i.test(e.violatedDirective || "") && gok) { gok = false; mf.remove(); } });
    mf.addEventListener("load", function () { if (gok) mf.classList.add("is-ready"); });
    mf.src = mf.getAttribute("data-src");
  }
  var lm = $("#leafMap");
  if (lm && window.L) {
    try {
      var lat = parseFloat(lm.getAttribute("data-lat")), lng = parseFloat(lm.getAttribute("data-lng"));
      var map = L.map(lm, { center: [lat, lng], zoom: 17, scrollWheelZoom: false, attributionControl: true });
      var tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "&copy; <a href='https://www.openstreetmap.org/copyright' target='_blank' rel='noopener'>OpenStreetMap</a>" }).addTo(map);
      var pin = L.divIcon({ className: "rfa-pin", html: "<span></span><b>Raven FA training ground</b>", iconSize: [0, 0] });
      L.marker([lat, lng], { icon: pin, keyboard: false }).addTo(map);
      var bad = 0;
      tiles.on("tileload", function () { lm.classList.add("is-ready"); });
      tiles.on("tileerror", function () { if (++bad > 4 && !lm.classList.contains("is-ready")) { lm.classList.remove("is-ready"); } });
      map.on("click", function () { map.scrollWheelZoom.enable(); });
      setTimeout(function () { map.invalidateSize(); }, 400);
    } catch (err) { /* keep the drawn preview */ }
  }
})();
