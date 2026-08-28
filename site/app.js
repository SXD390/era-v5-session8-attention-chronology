/* app.js — wiring. Everything rendered here comes from data.js, which is
   generated from the verified record. Nothing about a mechanism is written in
   this file or in index.html. */
(function () {
  "use strict";
  var D = window.S8, E = window.Engine;
  var $ = function (s) { return document.querySelector(s); };
  var el = function (t, c, h) {
    var n = document.createElement(t);
    if (c) n.className = c;
    if (h !== undefined) n.innerHTML = h;
    return n;
  };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  };
  // The record writes emphasis as *word*. Escape first so record text can never
  // inject markup, then promote the asterisk pairs. Doing it in the other order
  // would either eat the tags or open an injection hole.
  var em = function (s) {
    return esc(s).replace(/\*([^*\n]{1,80})\*/g, "<em>$1</em>");
  };

  /* -------- masthead provenance (prose, still generated) --------------
     Same four numbers the gates enforce, written as a sentence. They are read
     out of the verified record, never typed — if one could not be generated it
     would not appear (D19). */
  (function () {
    var v = D.verification_summary, ds = v.date_status;
    var noPaper = (ds.manual || 0) + (ds.course_record_unverifiable || 0);
    $("#provenance").innerHTML =
      "<b>" + v.n_records + " mechanisms</b>, ordered by the date each was actually launched. " +
      "<b>" + (ds.verified || 0) + "</b> of those dates were fetched from the arXiv API and " +
      "compared against this page's own record on the last build; the " +
      (noPaper === 1 ? "one that has" : noPaper + " that have") + " no paper say so and cite an " +
      "archived primary source instead. All <b>" + v.n_required + "</b> mechanisms the assignment " +
      "requires are covered, and the build refuses to produce a page if one is missing.";
  })();

  /* ---------------- the live layer ---------------- */
  var STEPS = [
    { id: "raw", label: "1 · score  QKᵀ",
      cap: "Every query dotted with every key. One number per pair — how similar are they. " +
           "Six tokens gives 36 numbers; ten thousand tokens gives one hundred million." },
    { id: "scaled", label: "2 · scale  ÷√d",
      cap: "Divide by √d_k. As the query/key width grows, raw dot products grow with it; " +
           "scaling keeps them in a range where softmax is not saturated." },
    { id: "biased", label: "3 · position",
      cap: "Where a position scheme acts. RoPE rotates q and k before this step, so the score " +
           "already depends on distance. ALiBi subtracts a linear penalty here. Sinusoidal and " +
           "learned tables acted much earlier, back on the input — which is why they have further " +
           "to travel to reach the score." },
    { id: "allowed", label: "4 · mask",
      cap: "Forbidden positions are set to -infinity before softmax, so they come out at exactly " +
           "zero weight. Switch the mask off and watch weight land on the future — that is the " +
           "problem the causal mask solves, and every sparsity pattern on this page is a different " +
           "answer to the question of which keys a query is allowed to read." },
    { id: "weights", label: "5 · softmax",
      cap: "Scores become positive weights that sum to one, so they compete: more for one key is " +
           "less for the others. That shared denominator is exactly what stops the past being " +
           "folded into a fixed-size state — turn softmax off and watch the numbers stop being a " +
           "distribution." },
    { id: "out", label: "6 · weighted sum of V",
      cap: "Each value scaled by its weight and added. One new vector per token — the token, " +
           "rewritten in the light of what it chose to read." }
  ];
  var cfg = { posScheme: "none", maskKind: "causal", kvHeads: 8, softmax: true, w: 3, k: 3, m: 2, sinks: 1 };
  var step = 0;

  function colour(v, lo, hi, hue) {
    var t = hi === lo ? 0.5 : (v - lo) / (hi - lo);
    t = Math.max(0, Math.min(1, t));
    return "hsl(" + hue + " " + (55 + t * 35) + "% " + (16 + t * 62) + "%)";
  }

  function renderMatrix() {
    var r = E.run(cfg), key = STEPS[step].id, host = $("#matrix");
    host.innerHTML = "";
    if (key === "out") {
      var t = el("table", "mat"), hd = el("tr");
      hd.appendChild(el("th", "row", "token"));
      for (var d = 0; d < E.D; d++) hd.appendChild(el("th", "", "d" + d));
      t.appendChild(hd);
      var flat = [].concat.apply([], r.out);
      var lo = Math.min.apply(null, flat), hi = Math.max.apply(null, flat);
      r.out.forEach(function (row, i) {
        var tr = el("tr");
        tr.appendChild(el("th", "row", esc(r.tokens[i])));
        row.forEach(function (v) {
          var td = el("td", "", v.toFixed(2));
          td.style.background = colour(v, lo, hi, 28);
          tr.appendChild(td);
        });
        t.appendChild(tr);
      });
      host.appendChild(t);
    } else {
      var M = key === "allowed"
        ? r.allowed.map(function (row) { return row.map(function (b) { return b ? 1 : 0; }); })
        : r[key];
      var vals = [].concat.apply([], M).filter(function (v) { return v !== 0; });
      var mn = vals.length ? Math.min.apply(null, vals) : 0;
      var mx = vals.length ? Math.max.apply(null, vals) : 1;
      var tb = el("table", "mat"), h = el("tr");
      h.appendChild(el("th", "row", "query \\ key"));
      r.tokens.forEach(function (tk) { h.appendChild(el("th", "", esc(tk))); });
      tb.appendChild(h);
      r.tokens.forEach(function (tk, i) {
        var tr = el("tr");
        tr.appendChild(el("th", "row", esc(tk)));
        for (var j = 0; j < E.T; j++) {
          var v = M[i][j], off = (key === "allowed" || key === "weights") && !v;
          var td = el("td", off ? "off" : "", key === "allowed"
            ? (v ? "read" : "—")
            : (Math.abs(v) < 1e-9 ? "—" : v.toFixed(2)));
          if (!off) td.style.background = colour(v, mn, mx, key === "weights" ? 190 : 28);
          tr.appendChild(td);
        }
        tb.appendChild(tr);
      });
      host.appendChild(tb);
    }
    $("#stepcap").textContent = STEPS[step].cap;
    var last = r.out[E.T - 1].map(function (v) { return v.toFixed(3); }).join("  ");
    $("#outvec").innerHTML = "output for &ldquo;" + esc(r.tokens[E.T - 1]) + "&rdquo; &nbsp;[ " +
      esc(last) + " ]";
  }

  (function initEngineUI() {
    var host = $("#steps");
    STEPS.forEach(function (s, i) {
      var b = el("button", "step", s.label);
      b.setAttribute("role", "tab");
      b.setAttribute("aria-selected", i === 0 ? "true" : "false");
      b.onclick = function () {
        step = i;
        [].forEach.call(host.children, function (c, j) {
          c.setAttribute("aria-selected", j === i ? "true" : "false");
        });
        renderMatrix();
      };
      host.appendChild(b);
    });
    function bind(sel, fn, out, fmt) {
      var n = $(sel);
      n.addEventListener("input", function () {
        fn(n.value);
        if (out) $(out).textContent = fmt ? fmt(n.value) : n.value;
        renderMatrix();
      });
    }
    bind("#k-pos", function (v) { cfg.posScheme = v; }, "#v-pos");
    bind("#k-mask", function (v) { cfg.maskKind = v; }, "#v-mask");
    bind("#k-kv", function (v) { cfg.kvHeads = +v; }, "#v-kv");
    bind("#k-sm", function (v) { cfg.softmax = v === "1"; }, "#v-sm",
         function (v) { return v === "1" ? "on" : "off"; });
    bind("#k-w", function (v) { cfg.w = +v; cfg.k = +v; }, "#v-w");
    renderMatrix();
  })();

  /* ---------------- assertions ---------------- */
  (function () {
    var host = $("#asserts");
    E.assertions().forEach(function (a) {
      var n = el("div", "assert" + (a.pass ? "" : " fail"));
      n.innerHTML =
        '<div><div class="verdict">' + (a.pass ? "PASS" : "FAIL") + '</div>' +
        '<div class="tag">' + esc(a.id) + "</div></div>" +
        '<div><div class="claim">' + esc(a.claim) + "</div>" +
        '<div class="detail">' + esc(a.detail) + '  ·  lesson ' + esc(a.lesson) + "</div></div>";
      host.appendChild(n);
    });
  })();

  /* ---------------- timeline ---------------- */
  var plane = new window.Plane($("#plane"), D);

  function statusBadge(v) {
    if (v.status === "verified")
      return '<span class="badge ver">arXiv v1 · verified</span>';
    if (v.status === "manual")
      return '<span class="badge man">no paper · primary source cited</span>';
    if (v.status === "course_record_unverifiable")
      return '<span class="badge rec">course record · unverifiable</span>';
    return '<span class="badge">' + esc(v.status) + "</span>";
  }

  function prettyDate(c) {
    var p = c.date.split("-");
    var M = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    if (c.date_precision === "month" || p.length === 2) return M[+p[1]] + " " + p[0];
    if (p.length === 3) return p[2].replace(/^0/, "") + " " + M[+p[1]] + " " + p[0];
    return c.date;
  }

  var reqLabel = {};
  D.required.forEach(function (r) { reqLabel[r.slug] = r.label; });
  var cardBy = {};
  D.cards.forEach(function (c) { cardBy[c.slug] = c; });

  (function renderCards() {
    var host = $("#cards"), era = null;
    D.cards.forEach(function (c) {
      if (c.era !== era) {
        era = c.era;
        var years = D.cards.filter(function (x) { return x.era === era; });
        var band = el("div", "era");
        band.innerHTML = "<h3>" + esc(era) + '</h3><span class="yrs">' +
          years[0].date.slice(0, 4) + "–" + years[years.length - 1].date.slice(0, 4) +
          " · " + years.length + " entries</span>";
        host.appendChild(band);
      }
      var n = el("article", "card axis-" + c.axis);
      n.id = "c-" + c.slug;
      n.dataset.slug = c.slug;
      n.dataset.date = c.date;

      var badges = c.covers.map(function (s) {
        return '<span class="badge req">required · ' + esc(reqLabel[s] || s) + "</span>";
      }).join("");
      badges += statusBadge(c.verification);

      var chain = (c.responds_to || []).map(function (s2) {
        var t = cardBy[s2];
        if (!t) return "";
        return '<a href="#c-' + s2 + '">' + esc(t.short) + " <span style='color:#6d7d94'>" +
               esc(t.date.slice(0, 4)) + "</span></a>";
      }).filter(Boolean).join(" · ");

      var rows = [
        ["answers", chain || "nothing — this is where the story starts", "chain"],
        ["the problem", c.problem, ""],
        ["mechanism", c.mechanism, ""],
        ["what it buys", c.buys, "buys"],
        ["what it gives up", c.gives_up, "gives"],
        ["when to choose it", c.choose_when, ""],
        ["what it left open", c.next_problem, ""]
      ].map(function (r) {
        return '<div class="q ' + r[2] + '"><div class="k">' + r[0] + '</div>' +
               '<div class="v">' + (r[2] === "chain" ? r[1] : em(r[1])) + "</div></div>";
      }).join("");

      var srcTxt = esc(c.paper) + " · " + esc(c.authors);
      if (c.addition) srcTxt += ' · <span class="addition">not covered in class</span>';
      if (c.arxiv_id) srcTxt += ' · <a href="https://arxiv.org/abs/' + esc(c.arxiv_id) +
        '" target="_blank" rel="noopener">arXiv:' + esc(c.arxiv_id) + "</a>";
      else if (c.primary_url) srcTxt += ' · <a href="' + esc(c.primary_url) +
        '" target="_blank" rel="noopener">primary source</a>';

      n.innerHTML =
        '<div class="card-top"><span class="date">' + esc(prettyDate(c)) + "</span>" +
        "<h4>" + esc(c.name) + '</h4><div class="badges">' + badges + "</div></div>" +
        '<div class="src">' + srcTxt + (c.lesson ? " · lesson " + esc(c.lesson) : "") + "</div>" +
        '<div class="qa">' + rows + "</div>" +
        (c.note ? '<div class="note' +
          (/CORRECTION/.test(c.note) ? " correction" : "") + '"><span class="nk">' +
          (/CORRECTION/.test(c.note) ? "chronology correction" : "worth noticing") +
          "</span>" + em(c.note) + "</div>" : "") +
        (c.evidence_note ? '<div class="note correction"><span class="nk">evidence boundary</span>' +
          em(c.evidence_note) + "</div>" : "");

      if (c.engine) {
        var act = el("div", "card-act");
        var b = el("button", "act", "▸ run this in the layer above");
        b.onclick = function () {
          Object.keys(c.engine).forEach(function (k) { cfg[k] = c.engine[k]; });
          syncKnobs();
          renderMatrix();
          document.getElementById("standard").scrollIntoView({ block: "start" });
        };
        act.appendChild(b);
        n.appendChild(act);
      }
      host.appendChild(n);
    });
  })();

  function syncKnobs() {
    $("#k-pos").value = cfg.posScheme; $("#v-pos").textContent = cfg.posScheme;
    $("#k-mask").value = cfg.maskKind; $("#v-mask").textContent = cfg.maskKind;
    $("#k-kv").value = cfg.kvHeads; $("#v-kv").textContent = cfg.kvHeads;
    $("#k-sm").value = cfg.softmax ? "1" : "0";
    $("#v-sm").textContent = cfg.softmax ? "on" : "off";
    $("#k-w").value = cfg.w; $("#v-w").textContent = cfg.w;
  }

  /* ---------------- plane: scroll is the time scrubber ---------------- */
  (function () {
    var cards = [].slice.call(document.querySelectorAll(".card"));
    function readout(slug) {
      var c = null;
      D.cards.forEach(function (x) { if (x.slug === slug) c = x; });
      if (!c) return;
      var host = $("#readout");
      if (!D.curves[c.slug]) {
        host.innerHTML = "<b>" + esc(c.short) + "</b> — " +
          (c.axis === "position"
            ? "a position scheme. It changes what length the model can address, not what attention costs, so it has no coordinate here. See <a href='#reach'>the reach table</a>."
            : "no cost coordinate.");
        return;
      }
      var T = D.t_grid[+$("#k-T").value], row = null, base = null;
      D.curves[c.slug].forEach(function (r) { if (r.T === T) row = r; });
      (D.curves["mha_2017"] || []).forEach(function (r) { if (r.T === T) base = r; });
      var cx = base ? (row.score_pairs / base.score_pairs) : 1;
      var cy = base ? (row.cache_bytes / base.cache_bytes) : 1;
      host.innerHTML =
        "<b>" + esc(c.short) + "</b> at T=" + window.fmtNum(T) + "<br>" +
        'compute <span class="num">' + window.fmtNum(row.score_pairs) + "</span> scores " +
        "(" + fmtX(cx) + " vs 2017)<br>" +
        'cache <span class="num cache">' + window.fmtBytes(row.cache_bytes) + "</span> " +
        "(" + fmtX(cy) + " vs 2017)";
    }
    function fmtX(r) {
      if (r >= 0.98 && r <= 1.02) return "same";
      return r < 1 ? (1 / r).toFixed(1) + "× less" : r.toFixed(1) + "× more";
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        cards.forEach(function (c) { c.classList.remove("on"); });
        e.target.classList.add("on");
        plane.setActive(e.target.dataset.slug, e.target.dataset.date);
        readout(e.target.dataset.slug);
      });
    }, { rootMargin: "-30% 0px -55% 0px", threshold: 0 });
    cards.forEach(function (c) { io.observe(c); });

    $("#k-T").addEventListener("input", function () {
      var T = D.t_grid[+this.value];
      $("#v-T").textContent = T.toLocaleString();
      plane.setT(+this.value);
      var on = document.querySelector(".card.on");
      if (on) readout(on.dataset.slug);
    });
    $("#v-T").textContent = D.t_grid[5].toLocaleString();
    plane.setT(5);
    if (cards.length) {
      plane.setActive(cards[0].dataset.slug, cards[0].dataset.date);
      readout(cards[0].dataset.slug);
    }
  })();

  /* ---------------- the left time rail --------------------------------
     Ticks are placed at the true scroll position of each year's first card,
     so the rail is the chronology's own axis rather than a generic progress
     bar: reading down the page is moving forward through time. */
  (function () {
    var rail = $("#timerail"), fill = $("#tr-fill"), head = $("#tr-head");
    var dateEl = $("#tr-date"), whereEl = $("#tr-where"), ticks = $("#tr-ticks");
    if (!rail) return;
    var cards = [].slice.call(document.querySelectorAll(".card"));
    var sections = [].slice.call(document.querySelectorAll("section"));

    function docSpan() { return Math.max(1, document.body.scrollHeight - window.innerHeight); }

    function layoutTicks() {
      ticks.innerHTML = "";
      var seen = {}, span = docSpan();
      cards.forEach(function (c) {
        if (!c.offsetParent) return;          // a hidden card has no position to mark
        var yr = c.dataset.date.slice(0, 4);
        if (seen[yr]) return;
        seen[yr] = true;
        var top = c.getBoundingClientRect().top + window.scrollY;
        var frac = Math.min(1, Math.max(0, top / span));
        var t = el("div", "tr-tick", "<i></i><span>" + yr + "</span>");
        t.style.top = (frac * 100) + "%";
        t.dataset.frac = frac;
        ticks.appendChild(t);
      });
    }

    var MONTH = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    function update() {
      var span = docSpan();
      var p = Math.min(1, Math.max(0, window.scrollY / span));
      fill.style.height = (p * 100) + "%";
      head.style.top = "calc(30px + " + (p * 100) + "% - " + (p * 60) + "px)";
      [].forEach.call(ticks.children, function (t) {
        t.classList.toggle("past", parseFloat(t.dataset.frac) <= p + 0.001);
      });

      // what is at the reading line: a dated card if we are in the timeline,
      // otherwise the section, so the rail never shows a date it cannot justify
      var line = window.scrollY + window.innerHeight * 0.38, cur = null;
      cards.forEach(function (c) {
        if (!c.offsetParent) return;
        var top = c.getBoundingClientRect().top + window.scrollY;
        if (top <= line) cur = c;
      });
      var inTimeline = false, tl = document.getElementById("timeline");
      if (tl) {
        var r = tl.getBoundingClientRect();
        inTimeline = r.top < window.innerHeight * 0.5 && r.bottom > window.innerHeight * 0.2;
      }
      if (inTimeline && cur) {
        var d = cur.dataset.date.split("-");
        dateEl.textContent = d.length === 3
          ? d[2].replace(/^0/, "") + " " + MONTH[+d[1]] + " " + d[0]
          : (d.length === 2 ? MONTH[+d[1]] + " " + d[0] : d[0]);
        var h = cur.querySelector("h4");
        whereEl.textContent = h ? h.textContent : "";
      } else {
        var sec = null;
        sections.forEach(function (s2) {
          if (!s2.offsetParent) return;
          if (s2.getBoundingClientRect().top + window.scrollY <= line) sec = s2;
        });
        dateEl.textContent = Math.round(p * 100) + "%";
        var hh = sec && sec.querySelector(".sec-h");
        whereEl.textContent = hh ? hh.textContent : "";
      }
    }

    layoutTicks();
    update();
    var queued = false;
    window.addEventListener("scroll", function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; update(); });
    }, { passive: true });
    window.addEventListener("resize", function () { layoutTicks(); update(); });
    window.addEventListener("load", function () { layoutTicks(); update(); });
  })();

  /* ---------------- reach table ---------------- */
  (function () {
    var t = $("#reach-tbl");
    t.innerHTML = "<thead><tr><th>date</th><th>scheme</th><th>defined past training length?</th>" +
      "<th>usable there?</th><th>what actually limits it</th></tr></thead>";
    var tb = el("tbody");
    D.cards.filter(function (c) { return c.reach; }).forEach(function (c) {
      var r = c.reach;
      tb.appendChild(el("tr", "",
        '<td class="mono">' + esc(prettyDate(c)) + "</td>" +
        "<td><strong>" + esc(c.short) + "</strong></td>" +
        '<td class="mono ' + (r.defined_beyond_training ? "v-explained" : "v-absent") + '">' +
          (r.defined_beyond_training ? "yes" : "no — hard wall") + "</td>" +
        '<td class="mono ' + (r.earned_beyond_training ? "v-explained" : "v-named_only") + '">' +
          (r.earned_beyond_training === undefined ? "—"
            : r.earned_beyond_training ? "with repair / by design" : "not without repair") + "</td>" +
        "<td>" + em(r.note) + "</td>"));
    });
    t.appendChild(tb);
  })();

  /* ---------------- lesson-coverage audit ---------------- */
  (function () {
    var t = $("#audit-tbl");
    t.innerHTML = "<thead><tr><th>required mechanism</th><th>in the lesson?</th>" +
      "<th>covered here by</th><th>what matched in the lesson text</th></tr></thead>";
    var tb = el("tbody");
    var label = { explained: "explained", named_only: "named only", absent: "not in the lesson" };
    D.required.forEach(function (r) {
      var ev = (r.lesson_evidence || []).slice(0, 2).map(function (s) {
        return '<span class="ev">' + esc(s) + "</span>";
      }).join("");
      tb.appendChild(el("tr", "",
        "<td><strong>" + esc(r.label) + "</strong></td>" +
        '<td class="mono v-' + r.lesson_coverage + '">' + label[r.lesson_coverage] +
          '<br><span style="color:#6d7d94">' + r.lesson_teach_hits + " explaining · " +
          r.lesson_name_hits + " mentions</span></td>" +
        '<td class="mono">' + r.covered_by.join("<br>") + "</td>" +
        "<td>" + (ev || '<span class="ev">nothing matched</span>') + "</td>"));
    });
    t.appendChild(tb);
  })();

  /* ---------------- corrections, retractions, confirmations ------------- */
  (function () {
    var host = $("#corrections-list");

    D.corrections.forEach(function (f) {
      var n = el("div", "callout");
      n.innerHTML = "<h5>" + esc(f.severity) + " &middot; " + esc(f.id) + "</h5>" +
        "<p><strong>The claim:</strong> " + em(f.claim) + " <em>(" + esc(f.where) + ")</em></p>" +
        "<p><strong>What the sources say:</strong> " + em(f.finding) + "</p>" +
        "<p><strong>Why it matters:</strong> " + em(f.why_it_matters) + "</p>" +
        '<p class="mono src-line"><strong>Source:</strong> ' + esc(f.source) + "</p>";
      host.appendChild(n);
    });

    if (D.retractions && D.retractions.length) {
      var r = el("div", "callout retracted");
      r.innerHTML = '<h5>retracted &mdash; things this page claimed and then withdrew</h5>' +
        "<p>An independent model was pointed at every correction above and told to refute it, not " +
        "confirm it. It killed the following. They are kept here because a page that lists only " +
        "the checks that found something is not reporting a check.</p>" +
        D.retractions.map(function (f) {
          return '<div class="retr"><p><strong>' + esc(f.id) + " &mdash; what was claimed:</strong> " +
            em(f.claimed) + "</p><p><strong>What refuted it:</strong> " + em(f.refuted_by) +
            "</p><p><strong>Why it was withdrawn:</strong> " + em(f.why_retracted) +
            '</p><p class="mono src-line"><strong>Source:</strong> ' + esc(f.source) + "</p></div>";
        }).join("");
      host.appendChild(r);
    }

    var ok = el("div", "callout confirmed");
    ok.innerHTML = "<h5>checked and confirmed</h5>" +
      "<p>These were verified too, and they hold.</p>" +
      D.confirmations.map(function (f) {
        return "<p><strong>" + em(f.claim) + "</strong><br>" + em(f.result) +
          '<br><span class="mono src-line">' + esc(f.source) + "</span></p>";
      }).join("");
    host.appendChild(ok);
  })();

  /* ---------------- sources ---------------- */
  (function () {
    var t = $("#sources-tbl");
    t.innerHTML = "<thead><tr><th>date</th><th>mechanism</th><th>source</th>" +
      "<th>how the date was established</th></tr></thead>";
    var tb = el("tbody");
    D.cards.forEach(function (c) {
      var v = c.verification, how;
      if (v.status === "verified")
        how = 'arXiv API <code>&lt;published&gt;</code> = <strong>' + esc(v.api_published) +
              "</strong>, matches the value in the record";
      else if (v.status === "manual")
        how = "no paper — " + esc(c.date_kind).replace("_", " ") + ". " + esc(c.quoted_evidence);
      else
        how = "no public source. " + esc(c.quoted_evidence);
      var link = c.arxiv_id
        ? '<a href="https://arxiv.org/abs/' + esc(c.arxiv_id) + '" target="_blank" rel="noopener">arXiv:' + esc(c.arxiv_id) + "</a>"
        : (c.primary_url ? '<a href="' + esc(c.primary_url) + '" target="_blank" rel="noopener">link</a>' : "—");
      tb.appendChild(el("tr", "",
        '<td class="mono">' + esc(c.date) + "</td>" +
        "<td><strong>" + esc(c.short) + "</strong><br><span style='color:#6d7d94;font-size:12px'>" +
          esc(c.paper) + "</span></td>" +
        '<td class="mono">' + link + "</td>" +
        "<td>" + how + "</td>"));
    });
    t.appendChild(tb);

    $("#foot").innerHTML =
      "Timeline spans " + esc(D.cards[0].date) + " to " + esc(D.cards[D.cards.length - 1].date) +
      ". " + D.cards.length + " mechanisms, " + D.required.length +
      " of them required by the assignment. Cost curves computed from §10's formula on the lesson's " +
      "own reference model (" + D.reference_model.layers + " layers, head_dim " +
      D.reference_model.head_dim + ", bf16), which reproduces its worked answer of " +
      D.lesson_cache_check.expect_gb + " GB at T=" + D.lesson_cache_check.T.toLocaleString() +
      " as " + D.lesson_cache_check.computed_gb + " GB.";
  })();
})();
