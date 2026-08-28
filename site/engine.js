/* =========================================================================
   engine.js — one attention implementation, configured many ways.

   Every mechanism on the page is a CONFIG of this engine, not a bespoke
   drawing of it. So when a card says "top-k keeps the best k keys", the page
   is showing you the actual weights that survive, computed here.

   It also runs four ASSERTIONS. Each one is a claim the lesson itself makes,
   checked numerically in your browser rather than animated. If one fails, the
   page says FAIL — it does not quietly keep drawing.
   ========================================================================= */
(function (global) {
  "use strict";

  var TOKENS = ["The", "cat", "sat", "on", "the", "mat", "by", "dawn"];
  var T = TOKENS.length;
  var D = 8;          // head dimension, small enough to print
  var NHEADS = 4;

  /* Deterministic PRNG so every reader sees identical numbers and any result
     quoted about this page is reproducible. */
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function randn(rng) {
    var u = 1 - rng(), v = rng();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }
  function matrix(rows, cols, rng, scale) {
    var M = [];
    for (var i = 0; i < rows; i++) {
      M[i] = [];
      for (var j = 0; j < cols; j++) M[i][j] = randn(rng) * (scale || 1);
    }
    return M;
  }

  var rng = mulberry32(8);                       // session 8
  var EMB = matrix(T, D, rng, 1.0);
  var WQ = matrix(D, D, rng, 1 / Math.sqrt(D));
  var WK = matrix(D, D, rng, 1 / Math.sqrt(D));
  var WV = matrix(D, D, rng, 1 / Math.sqrt(D));
  var POS_LEARNED = matrix(T, D, mulberry32(99), 0.5);

  /* ---- linear algebra ------------------------------------------------- */
  function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function vecMat(v, M) {                        // row vector x matrix
    var out = new Array(M[0].length).fill(0);
    for (var i = 0; i < v.length; i++)
      for (var j = 0; j < M[0].length; j++) out[j] += v[i] * M[i][j];
    return out;
  }
  function add(a, b) { return a.map(function (x, i) { return x + b[i]; }); }
  function scale(a, s) { return a.map(function (x) { return x * s; }); }
  function outer(u, v) {                          // u v^T  ->  |u| x |v|
    return u.map(function (x) { return v.map(function (y) { return x * y; }); });
  }
  function matVec(M, v) {                         // M v
    return M.map(function (row) { return dot(row, v); });
  }
  function addMat(A, B) {
    return A.map(function (r, i) { return r.map(function (x, j) { return x + B[i][j]; }); });
  }
  function zeros(n, m) {
    var Z = []; for (var i = 0; i < n; i++) Z.push(new Array(m).fill(0)); return Z;
  }

  /* ---- position schemes ------------------------------------------------ */
  /* RoPE: treat consecutive dimension pairs as 2D vectors and rotate each by
     pos * theta_k, with theta_k = base^(-2k/D). §8. */
  function applyRope(v, pos, base) {
    base = base || 10000;
    var out = v.slice();
    for (var k = 0; k < v.length; k += 2) {
      var theta = Math.pow(base, -k / v.length);
      var a = pos * theta, c = Math.cos(a), s = Math.sin(a);
      out[k] = v[k] * c - v[k + 1] * s;
      out[k + 1] = v[k] * s + v[k + 1] * c;
    }
    return out;
  }
  /* Sinusoidal: added to the INPUT, unlike RoPE which acts on q and k. */
  function sinusoidal(pos, d) {
    var p = [];
    for (var i = 0; i < d; i += 2) {
      var w = Math.pow(10000, -i / d);
      p.push(Math.sin(pos * w)); p.push(Math.cos(pos * w));
    }
    return p.slice(0, d);
  }
  /* ALiBi: no embedding at all — a fixed slope times distance, subtracted
     from the score. Slopes are a geometric sequence, one per head. */
  function alibiSlope(head, nheads) { return Math.pow(2, -(8 / nheads) * (head + 1)); }

  /* ---- the layer ------------------------------------------------------- */
  var DEFAULTS = {
    posScheme: "none",     // none | learned | sinusoidal | rope | alibi
    maskKind: "causal",    // causal | none | sliding | sliding_sink | topk | strided | block_topk
    w: 3, sinks: 1, k: 3, m: 2,
    kvHeads: 8,            // 8 = one per query position group; 1 = MQA-like sharing
    softmax: true,
    head: 0,
    temperature: 1.0
  };

  function run(cfg) {
    cfg = Object.assign({}, DEFAULTS, cfg || {});
    var i, j;

    // 1. inputs, with any ADDITIVE position scheme applied here
    var X = [];
    for (i = 0; i < T; i++) {
      var x = EMB[i].slice();
      if (cfg.posScheme === "learned") x = add(x, POS_LEARNED[i]);
      if (cfg.posScheme === "sinusoidal") x = add(x, sinusoidal(i, D));
      X.push(x);
    }

    // 2. the three projections
    var Q = X.map(function (x) { return vecMat(x, WQ); });
    var K = X.map(function (x) { return vecMat(x, WK); });
    var V = X.map(function (x) { return vecMat(x, WV); });

    // 3. RoPE acts on q and k AFTER projection — that is why it composes with
    //    a fused attention kernel, and why it is not an input embedding.
    if (cfg.posScheme === "rope") {
      Q = Q.map(function (q, p) { return applyRope(q, p); });
      K = K.map(function (k, p) { return applyRope(k, p); });
    }

    // 4. GQA/MQA: query heads share KV. Modelled here by quantising the key and
    //    value vectors into cfg.kvHeads groups along the feature axis — the
    //    point being visible, not the production kernel.
    if (cfg.kvHeads < 8) {
      var g = Math.max(1, Math.floor(D / cfg.kvHeads));
      K = K.map(function (k) { return groupShare(k, g); });
      V = V.map(function (v) { return groupShare(v, g); });
    }

    // 5. scores, scaled
    var raw = zeros(T, T), scaled = zeros(T, T);
    for (i = 0; i < T; i++) for (j = 0; j < T; j++) {
      raw[i][j] = dot(Q[i], K[j]);
      scaled[i][j] = raw[i][j] / Math.sqrt(D);
    }

    // 6. ALiBi's linear bias is added to the score, not to the input
    var biased = scaled.map(function (r) { return r.slice(); });
    if (cfg.posScheme === "alibi") {
      var slope = alibiSlope(cfg.head, NHEADS);
      for (i = 0; i < T; i++) for (j = 0; j < T; j++) biased[i][j] -= slope * Math.abs(i - j);
    }

    // 7. the mask — every sparsity pattern on the page is one of these
    var allowed = buildMask(cfg, biased);

    // 8. softmax (or not — §4 removes it)
    var weights = zeros(T, T);
    for (i = 0; i < T; i++) {
      var row = [], idx = [];
      for (j = 0; j < T; j++) if (allowed[i][j]) { row.push(biased[i][j] / cfg.temperature); idx.push(j); }
      if (cfg.softmax) {
        var mx = Math.max.apply(null, row.length ? row : [0]);
        var ex = row.map(function (s) { return Math.exp(s - mx); });
        var tot = ex.reduce(function (a, b) { return a + b; }, 0) || 1;
        idx.forEach(function (jj, t) { weights[i][jj] = ex[t] / tot; });
      } else {
        idx.forEach(function (jj, t) { weights[i][jj] = row[t]; });
      }
    }

    // 9. weighted sum of values
    var out = [];
    for (i = 0; i < T; i++) {
      var acc = new Array(D).fill(0);
      for (j = 0; j < T; j++) if (weights[i][j]) acc = add(acc, scale(V[j], weights[i][j]));
      out.push(acc);
    }

    return {
      tokens: TOKENS, cfg: cfg, X: X, Q: Q, K: K, V: V,
      raw: raw, scaled: scaled, biased: biased,
      allowed: allowed, weights: weights, out: out
    };
  }

  function groupShare(v, g) {                     // average within each group
    var out = v.slice();
    for (var s = 0; s < v.length; s += g) {
      var m = 0, n = 0;
      for (var i = s; i < Math.min(s + g, v.length); i++) { m += v[i]; n++; }
      for (i = s; i < Math.min(s + g, v.length); i++) out[i] = m / n;
    }
    return out;
  }

  function buildMask(cfg, scores) {
    var A = [], i, j;
    for (i = 0; i < T; i++) { A.push([]); for (j = 0; j < T; j++) A[i][j] = false; }
    for (i = 0; i < T; i++) {
      var causal = (cfg.maskKind !== "none");
      for (j = 0; j < T; j++) {
        if (causal && j > i) continue;             // §2: the future gets -inf
        switch (cfg.maskKind) {
          case "sliding":      A[i][j] = (i - j) < cfg.w; break;
          case "sliding_sink": A[i][j] = ((i - j) < cfg.w) || (j < cfg.sinks); break;
          case "strided":      A[i][j] = ((i - j) < 2) || (j % 3 === 0); break;
          default:             A[i][j] = true;
        }
      }
      if (cfg.maskKind === "topk" || cfg.maskKind === "block_topk") {
        // §7: score everything, keep the best k. The cost of SCORING is not
        // avoided by this — that is the catch the section spends its length on.
        var cand = [];
        for (j = 0; j <= i; j++) cand.push([j, scores[i][j]]);
        if (cfg.maskKind === "block_topk") {       // §12: rank blocks, not tokens
          var blocks = {};
          cand.forEach(function (c) {
            var b = Math.floor(c[0] / cfg.m);
            blocks[b] = Math.max(blocks[b] === undefined ? -1e9 : blocks[b], c[1]);
          });
          var best = Object.keys(blocks).sort(function (a, b) { return blocks[b] - blocks[a]; })
                          .slice(0, cfg.k).map(Number);
          for (j = 0; j <= i; j++) A[i][j] = best.indexOf(Math.floor(j / cfg.m)) !== -1;
        } else {
          cand.sort(function (a, b) { return b[1] - a[1]; });
          for (j = 0; j <= i; j++) A[i][j] = false;
          cand.slice(0, cfg.k).forEach(function (c) { A[i][c[0]] = true; });
        }
      }
    }
    return A;
  }

  /* ---- recurrent state rules (§5, §6) ---------------------------------- */
  /* Scalar version of the lesson's own worked example: key A returns 40 and
     should now return 55. Additive gives 95; the delta rule gives 55. */
  function stateDemo(rule, beta, gate) {
    beta = beta === undefined ? 1 : beta;
    gate = gate === undefined ? 1 : gate;
    var k = 1, S = 0, steps = [];
    S = S + 40 * k;  steps.push({ label: "write 40", state: S, read: S * k });
    var read = S * k;
    if (rule === "additive") {
      S = S + 55 * k;
      steps.push({ label: "write 55 (add whole answer)", state: S, read: S * k });
    } else if (rule === "delta") {
      var delta = 55 - read;
      S = S + beta * delta * k;
      steps.push({ label: "read " + read + ", write correction +" + delta, state: S, read: S * k });
    } else if (rule === "gated") {
      S = gate * S + 55 * k;
      steps.push({ label: "decay by " + gate + ", then write 55", state: S, read: S * k });
    } else if (rule === "gated_delta") {
      var decayed = gate * S, r2 = decayed * k, d2 = 55 - r2;
      S = decayed + beta * d2 * k;
      steps.push({ label: "decay by " + gate + ", read " + r2.toFixed(1) + ", correct +" + d2.toFixed(1),
                   state: S, read: S * k });
    }
    return steps;
  }

  /* =======================================================================
     ASSERTIONS. Claims the lesson makes, checked numerically.
     ======================================================================= */
  function assertions() {
    var out = [];

    /* A1 — §4. With softmax OFF, visiting every key and reading one
       pre-built state give the same answer. With softmax ON they do not,
       because the shared denominator ties the scores together. */
    (function () {
      var r = run({ softmax: false, maskKind: "none" });
      var q = r.Q[T - 1], maxDiff = 0;
      var direct = new Array(D).fill(0);
      for (var j = 0; j < T; j++) direct = add(direct, scale(r.V[j], dot(q, r.K[j])));
      var S = zeros(D, D);
      for (j = 0; j < T; j++) S = addMat(S, outer(r.V[j], r.K[j]));
      var regrouped = matVec(S, q);
      for (var d = 0; d < D; d++) maxDiff = Math.max(maxDiff, Math.abs(direct[d] - regrouped[d]));

      var rs = run({ softmax: true, maskKind: "none" });
      var qs = rs.Q[T - 1], softDirect = new Array(D).fill(0);
      for (j = 0; j < T; j++) softDirect = add(softDirect, scale(rs.V[j], rs.weights[T - 1][j]));
      var softRegrouped = matVec(S, qs), softDiff = 0;
      for (d = 0; d < D; d++) softDiff = Math.max(softDiff, Math.abs(softDirect[d] - softRegrouped[d]));

      out.push({
        id: "A1", lesson: "§4",
        claim: "Softmax off: visiting every key and reading one fixed state agree exactly. " +
               "Softmax on: they do not.",
        detail: "max |direct - regrouped|, softmax OFF = " + maxDiff.toExponential(2) +
                "   |   softmax ON = " + softDiff.toFixed(3),
        pass: maxDiff < 1e-9 && softDiff > 1e-3
      });
    })();

    /* A2 — §2. The causal mask puts exactly zero weight on the future; turn it
       off and weight moves onto tokens that have not happened yet. */
    (function () {
      var on = run({ maskKind: "causal" }), off = run({ maskKind: "none" });
      var leakOn = 0, leakOff = 0;
      for (var i = 0; i < T; i++) for (var j = i + 1; j < T; j++) {
        leakOn += on.weights[i][j]; leakOff += off.weights[i][j];
      }
      out.push({
        id: "A2", lesson: "§2",
        claim: "With the causal mask on, the future receives exactly zero weight. " +
               "With it off, weight lands on tokens that have not happened yet.",
        detail: "future weight, mask ON = " + leakOn.toFixed(12) +
                "   |   mask OFF = " + leakOff.toFixed(3),
        pass: leakOn === 0 && leakOff > 0.1
      });
    })();

    /* A3 — §8. Move a query and a key the same distance forward and the score
       does not change, because only their difference survives the rotation. */
    (function () {
      var r = run({ posScheme: "none" });
      var q = r.Q[0], k = r.K[0], worst = 0, shifted = [];
      for (var d = 0; d < 5; d++) {
        var a = dot(applyRope(q, 2 + d), applyRope(k, 5 + d));
        shifted.push(a);
        worst = Math.max(worst, Math.abs(a - shifted[0]));
      }
      var diffGap = Math.abs(dot(applyRope(q, 2), applyRope(k, 5)) -
                             dot(applyRope(q, 2), applyRope(k, 9)));
      out.push({
        id: "A3", lesson: "§8",
        claim: "Under RoPE the score depends only on the distance between two tokens. " +
               "Shift both by the same amount and it is unchanged; change the gap and it moves.",
        detail: "max drift over 5 equal shifts (gap 3) = " + worst.toExponential(2) +
                "   |   change caused by changing the gap = " + diffGap.toFixed(3),
        pass: worst < 1e-9 && diffGap > 1e-3
      });
    })();

    /* A4 — §5 into §6. Add-only writes carry the old answer forward; the delta
       rule writes only the difference. */
    (function () {
      var addv = stateDemo("additive"), del = stateDemo("delta");
      var got_add = addv[addv.length - 1].read, got_del = del[del.length - 1].read;
      out.push({
        id: "A4", lesson: "§5 -> §6",
        claim: "Key A returns 40 and should now return 55. An add-only state returns 95. " +
               "The delta rule returns 55.",
        detail: "additive read = " + got_add + "   |   delta read = " + got_del,
        pass: got_add === 95 && got_del === 55
      });
    })();

    return out;
  }

  global.Engine = {
    run: run, assertions: assertions, stateDemo: stateDemo,
    applyRope: applyRope, alibiSlope: alibiSlope,
    TOKENS: TOKENS, T: T, D: D, DEFAULTS: DEFAULTS
  };
})(window);
