/* =========================================================================
   plot.js — the two bills, as a plane.

   x = attention score-pairs at T   (the compute bill, ~T^2)
   y = KV-cache bytes at T          (the memory bill, ~T)

   Both are computed in Python by src/build_data.py on a fixed grid of T and
   emitted into data.js. Nothing is recomputed here: there is one cost model,
   it lives in src/chronology.py, and the browser only draws what it is given.

   Points appear as you scroll forward through time, so the plane fills in in
   the order the field actually moved.
   ========================================================================= */
(function (global) {
  "use strict";
  var C = { cost: "#f0932b", position: "#a78bfa", infrastructure: "#4ade80" };

  function Plane(canvas, data) {
    this.cv = canvas; this.ctx = canvas.getContext("2d"); this.d = data;
    this.tIndex = 5; this.active = null; this.upTo = null;
    var self = this;
    window.addEventListener("resize", function () { self.draw(); });
  }

  Plane.prototype.setT = function (i) { this.tIndex = i; this.draw(); };
  Plane.prototype.setActive = function (slug, dateKey) {
    this.active = slug; this.upTo = dateKey; this.draw();
  };

  Plane.prototype.points = function () {
    var T = this.d.t_grid[this.tIndex], out = [], d = this.d;
    d.cards.forEach(function (c) {
      var curve = d.curves[c.slug];
      if (!curve) return;
      var row = null;
      for (var i = 0; i < curve.length; i++) if (curve[i].T === T) row = curve[i];
      if (!row) return;
      out.push({ slug: c.slug, short: c.short, date: c.date, axis: c.axis,
                 x: row.score_pairs, y: row.cache_bytes, T: T });
    });
    return out;
  };

  Plane.prototype.draw = function () {
    var cv = this.cv, ctx = this.ctx;
    var cssW = cv.clientWidth || 400, ratio = window.devicePixelRatio || 1;
    var cssH = Math.round(cssW * 0.8);
    cv.width = cssW * ratio; cv.height = cssH * ratio;
    cv.style.height = cssH + "px";
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, cssW, cssH);

    var pts = this.points();
    if (!pts.length) return;
    var pad = { l: 52, r: 14, t: 14, b: 40 };
    var W = cssW - pad.l - pad.r, H = cssH - pad.t - pad.b;

    var xs = pts.map(function (p) { return Math.log10(Math.max(p.x, 1)); });
    var ys = pts.map(function (p) { return Math.log10(Math.max(p.y, 1)); });
    var x0 = Math.floor(Math.min.apply(null, xs)) - 0.3, x1 = Math.ceil(Math.max.apply(null, xs)) + 0.3;
    var y0 = Math.floor(Math.min.apply(null, ys)) - 0.3, y1 = Math.ceil(Math.max.apply(null, ys)) + 0.3;
    var X = function (v) { return pad.l + (Math.log10(Math.max(v, 1)) - x0) / (x1 - x0) * W; };
    var Y = function (v) { return pad.t + H - (Math.log10(Math.max(v, 1)) - y0) / (y1 - y0) * H; };

    // grid
    ctx.strokeStyle = "#1b2331"; ctx.lineWidth = 1;
    ctx.font = "9px ui-monospace, Menlo, monospace"; ctx.fillStyle = "#5a6a80";
    for (var gx = Math.ceil(x0); gx <= x1; gx++) {
      var px = pad.l + (gx - x0) / (x1 - x0) * W;
      ctx.beginPath(); ctx.moveTo(px, pad.t); ctx.lineTo(px, pad.t + H); ctx.stroke();
      ctx.textAlign = "center"; ctx.fillText("1e" + gx, px, pad.t + H + 14);
    }
    for (var gy = Math.ceil(y0); gy <= y1; gy++) {
      var py = pad.t + H - (gy - y0) / (y1 - y0) * H;
      ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + W, py); ctx.stroke();
      ctx.textAlign = "right"; ctx.fillText(bytesTick(gy), pad.l - 7, py + 3);
    }
    ctx.textAlign = "center"; ctx.fillStyle = "#6d7d94";
    ctx.fillText("compute bill  →  query-key scores at T", pad.l + W / 2, cssH - 6);
    ctx.save(); ctx.translate(11, pad.t + H / 2); ctx.rotate(-Math.PI / 2);
    ctx.fillText("cache bill  →  bytes per sequence", 0, 0); ctx.restore();

    // points, revealed in date order up to the active card
    var self = this, act = null;
    pts.sort(function (a, b) { return a.date < b.date ? -1 : 1; });
    pts.forEach(function (p) {
      var future = self.upTo && p.date > self.upTo;
      if (future) return;
      var isAct = p.slug === self.active;
      if (isAct) { act = p; return; }
      ctx.globalAlpha = 0.42;
      ctx.fillStyle = C[p.axis] || C.cost;
      ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 3.4, 0, 6.2832); ctx.fill();
      ctx.globalAlpha = 0.5; ctx.fillStyle = "#8494ab";
      ctx.font = "9px ui-monospace, Menlo, monospace"; ctx.textAlign = "left";
      ctx.fillText(p.short, X(p.x) + 6, Y(p.y) + 3);
    });

    if (act) {
      ctx.globalAlpha = 1;
      var ax = X(act.x), ay = Y(act.y);
      ctx.strokeStyle = C[act.axis] || C.cost; ctx.lineWidth = 1; ctx.setLineDash([2, 3]);
      ctx.beginPath(); ctx.moveTo(pad.l, ay); ctx.lineTo(ax, ay);
      ctx.moveTo(ax, pad.t + H); ctx.lineTo(ax, ay); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = C[act.axis] || C.cost;
      ctx.beginPath(); ctx.arc(ax, ay, 6, 0, 6.2832); ctx.fill();
      ctx.fillStyle = "#0a0c10";
      ctx.beginPath(); ctx.arc(ax, ay, 2.4, 0, 6.2832); ctx.fill();
      ctx.fillStyle = "#e6ecf5"; ctx.font = "600 11px ui-monospace, Menlo, monospace";
      ctx.textAlign = ax > pad.l + W * 0.62 ? "right" : "left";
      ctx.fillText(act.short, ax + (ax > pad.l + W * 0.62 ? -10 : 10), ay - 9);
    }
    ctx.globalAlpha = 1;
  };

  function bytesTick(e) {
    var v = Math.pow(10, e);
    if (v >= 1e12) return (v / 1e12) + "TB";
    if (v >= 1e9) return (v / 1e9) + "GB";
    if (v >= 1e6) return (v / 1e6) + "MB";
    if (v >= 1e3) return (v / 1e3) + "KB";
    return v + "B";
  }

  global.Plane = Plane;
  global.fmtBytes = function (b) {
    if (b >= 1e12) return (b / 1e12).toFixed(2) + " TB";
    if (b >= 1e9) return (b / 1e9).toFixed(2) + " GB";
    if (b >= 1e6) return (b / 1e6).toFixed(1) + " MB";
    if (b >= 1e3) return (b / 1e3).toFixed(1) + " KB";
    return Math.round(b) + " B";
  };
  global.fmtNum = function (n) {
    if (n >= 1e12) return (n / 1e12).toFixed(2) + "T";
    if (n >= 1e9) return (n / 1e9).toFixed(2) + "B";
    if (n >= 1e6) return (n / 1e6).toFixed(1) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
    return String(Math.round(n));
  };
})(window);
