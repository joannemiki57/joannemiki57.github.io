// Theme toggle, mobile nav, abstract/bibtex toggles, life graph, and the image viewer.
(function () {
  var root = document.documentElement;

  function storedTheme() {
    try { return localStorage.getItem("theme"); } catch (e) { return null; }
  }
  function setTheme(t) {
    root.setAttribute("data-theme", t);
    try { localStorage.setItem("theme", t); } catch (e) {}
  }
  var initial = storedTheme();
  if (initial) root.setAttribute("data-theme", initial);

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.querySelector(".theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        var current = root.getAttribute("data-theme");
        if (!current) {
          current = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
        }
        setTheme(current === "dark" ? "light" : "dark");
      });
    }

    var navBtn = document.querySelector(".nav-toggle");
    var nav = document.querySelector(".nav-links");
    if (navBtn && nav) {
      navBtn.addEventListener("click", function () {
        var open = nav.classList.toggle("open");
        navBtn.setAttribute("aria-expanded", open ? "true" : "false");
      });
    }

    document.querySelectorAll("[data-toggle]").forEach(function (b) {
      b.addEventListener("click", function () {
        var target = document.getElementById(b.getAttribute("data-toggle"));
        if (!target) return;
        var li = b.closest("li");
        if (li) {
          li.querySelectorAll(".abstract, .bibtex").forEach(function (el) {
            if (el !== target) el.classList.remove("open");
          });
        }
        target.classList.toggle("open");
      });
    });

    // Life graph on the about page.
    document.querySelectorAll(".journey").forEach(function (box) {
      var data = JSON.parse(box.querySelector(".jg-data").textContent);
      var pts = box.querySelectorAll(".jg-pt");
      var card = box.querySelector(".jg-card");
      var el = function (c) { return card.querySelector(c); };
      var cur = parseInt(box.getAttribute("data-start"), 10) || 0;
      function show(i) {
        cur = (i + data.length) % data.length;
        var d = data[cur];
        el(".jg-date").textContent = d.date + (d.place && d.place !== "?" ? " · " + d.place : "");
        el(".jg-title").textContent = d.title;
        el(".jg-text").textContent = d.text;
        var a = el(".jg-link");
        if (d.link) {
          a.href = d.link;
          a.querySelector("span").textContent = d.linkLabel;
          a.querySelector("i").className = d.link.indexOf("linkedin.com") > -1 ? "fa-brands fa-linkedin"
            : d.link.indexOf("youtube.com") > -1 ? "fa-brands fa-youtube" : "fa-solid fa-globe";
          a.hidden = false;
        }
        else { a.hidden = true; a.removeAttribute("href"); }
        el(".jg-count").textContent = (cur + 1) + " / " + data.length;
        pts.forEach(function (p, k) { p.classList.toggle("active", k === cur); });
      }
      pts.forEach(function (p, k) {
        p.addEventListener("click", function () { show(k); });
        p.addEventListener("mouseenter", function () { if (window.matchMedia("(hover: hover)").matches) show(k); });
      });
      el(".jg-prev").addEventListener("click", function () { show(cur - 1); });
      el(".jg-next-btn").addEventListener("click", function () { show(cur + 1); });
      box.addEventListener("keydown", function (e) {
        if (e.key === "ArrowLeft") { show(cur - 1); e.preventDefault(); }
        if (e.key === "ArrowRight") { show(cur + 1); e.preventDefault(); }
      });
      show(cur);

      // Draw the curve once it scrolls into view.
      var line = box.querySelector(".jg-line");
      var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (line && line.getTotalLength && !still && "IntersectionObserver" in window) {
        var len = line.getTotalLength();
        line.style.strokeDasharray = len;
        line.style.strokeDashoffset = len;
        var io = new IntersectionObserver(function (entries) {
          if (!entries[0].isIntersecting) return;
          line.style.transition = "stroke-dashoffset 1.6s ease-out";
          line.style.strokeDashoffset = 0;
          io.disconnect();
        }, { threshold: 0.35 });
        io.observe(box);
      }
    });

    // "Your visit": time on this page.
    var vt = document.getElementById("v-time");
    if (vt) {
      var t0 = Date.now();
      var fmt = function (s) { var m = Math.floor(s / 60); return m ? m + "m " + (s % 60) + "s" : s + "s"; };
      setInterval(function () { vt.textContent = fmt(Math.floor((Date.now() - t0) / 1000)); }, 1000);
    }
    // Visitor graph, drawn like a GitHub contribution calendar.
    // Each browser is counted once a day and once a month (free counter at abacus.jasoncameron.dev).
    var graph = document.querySelector(".vgraph");
    if (graph && window.fetch) {
      var API = "https://abacus.jasoncameron.dev/", NS = "joannemiki57-site";
      var LAUNCH = "2026-12-03";
      var DAY = 864e5;
      var iso = function (d) { return d.toISOString().slice(0, 10); };
      var today = new Date(); today = new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), today.getUTCDate()));
      var todayKey = iso(today), monthKey = todayKey.slice(0, 7);
      var store = {
        get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
        set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
      };
      var count = function (verb, key) {
        return fetch(API + verb + "/" + NS + "/" + key)
          .then(function (r) { return r.ok ? r.json() : { value: 0 }; })
          .then(function (d) { return typeof d.value === "number" && d.value > 0 ? d.value : 0; })
          .catch(function () { return 0; });
      };

      // Squares: 53 weeks ending this week, rows Sunday to Saturday.
      var start = new Date(today.getTime() - (52 * 7 + today.getUTCDay()) * DAY);
      var grid = graph.querySelector(".vg-grid"), monthsRow = graph.querySelector(".vg-months");
      var cells = {}, names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
      var lastMonth = -1;
      for (var w = 0; w < 53; w++) {
        var col = document.createElement("div"); col.className = "vg-week";
        for (var d = 0; d < 7; d++) {
          var day = new Date(start.getTime() + (w * 7 + d) * DAY);
          var cell = document.createElement("i");
          if (day > today) { cell.className = "vg-future"; }
          else { cell.className = "vl0"; cells[iso(day)] = cell; cell.title = "No visitors on " + names[day.getUTCMonth()] + " " + day.getUTCDate(); }
          col.appendChild(cell);
          if (d === 0 && day.getUTCMonth() !== lastMonth && day.getUTCDate() <= 7) {
            var m = document.createElement("span"); m.textContent = names[day.getUTCMonth()];
            m.style.gridColumnStart = w + 1; monthsRow.appendChild(m); lastMonth = day.getUTCMonth();
          }
        }
        grid.appendChild(col);
      }

      // Today and this month are hit once per browser; earlier days are read (and cached once over).
      var jobs = [];
      var hitDay = store.get("counted-day") !== todayKey, hitMonth = store.get("counted") !== monthKey;
      jobs.push(count(hitDay ? "hit" : "get", "day-" + todayKey).then(function (v) { if (hitDay && v) store.set("counted-day", todayKey); return [todayKey, v]; }));
      var monthJob = count(hitMonth ? "hit" : "get", "visitors-" + monthKey).then(function (v) { if (hitMonth && v) store.set("counted", monthKey); return v; });
      var past = [];
      for (var t = Math.max(start.getTime(), Date.parse(LAUNCH)); t < today.getTime(); t += DAY) past.push(iso(new Date(t)));
      var i = 0, results = [];
      var worker = function () {
        if (i >= past.length) return Promise.resolve();
        var k = past[i++], cached = store.get("vday:" + k);
        var p = cached !== null ? Promise.resolve(+cached) : count("get", "day-" + k).then(function (v) { store.set("vday:" + k, v); return v; });
        return p.then(function (v) { results.push([k, v]); return worker(); });
      };
      var pool = [];
      for (var n = 0; n < 6; n++) pool.push(worker());
      Promise.all([Promise.all(jobs), monthJob, Promise.all(pool)]).then(function (out) {
        var all = results.concat(out[0]), total = 0, max = 0;
        all.forEach(function (r) { total += r[1]; if (r[1] > max) max = r[1]; });
        all.forEach(function (r) {
          var c = cells[r[0]]; if (!c || !r[1]) return;
          c.className = "vl" + Math.min(4, Math.ceil(4 * r[1] / max));
          var dt = new Date(r[0] + "T00:00:00Z");
          c.title = r[1] + (r[1] === 1 ? " visitor on " : " visitors on ") + names[dt.getUTCMonth()] + " " + dt.getUTCDate();
        });
        if (!total && !out[1]) return;
        graph.querySelector("#vg-total").textContent = total.toLocaleString("en-US");
        graph.querySelector("#vg-word").textContent = total === 1 ? "visitor" : "visitors";
        graph.querySelector("#v-count").textContent = out[1].toLocaleString("en-US");
        graph.hidden = false;
        var sc = graph.querySelector(".vg-scroll"); sc.scrollLeft = sc.scrollWidth;
      });
    }

    // Click a figure, poster, or photo to see it full size.
    var images = document.querySelectorAll(".figure img, .pub-thumb, .gallery img");
    if (images.length) {
      var box = document.createElement("div");
      box.className = "lightbox";
      box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      box.innerHTML = '<button class="lb-close" aria-label="Close">&times;</button><img alt=""><div class="lb-caption"></div>';
      document.body.appendChild(box);
      var boxImg = box.querySelector("img");
      var boxCap = box.querySelector(".lb-caption");
      var close = function () {
        box.classList.remove("open");
        document.body.style.overflow = "";
      };
      box.addEventListener("click", function (e) {
        if (e.target.tagName !== "A") close();
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") close();
      });
      images.forEach(function (img) {
        img.classList.add("zoomable");
        img.addEventListener("click", function () {
          var fig = img.closest("figure, .figure");
          var cap = fig && fig.querySelector("figcaption");
          boxImg.src = img.currentSrc || img.src;
          boxImg.alt = img.alt;
          boxCap.innerHTML = cap ? cap.innerHTML : img.alt;
          box.classList.add("open");
          document.body.style.overflow = "hidden";
        });
      });
    }
  });
})();
