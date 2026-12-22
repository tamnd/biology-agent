/* The growth of bacteria from N0 cells in a millilitre. With no limit each cell divides once in the time T, and
   N(t) = N0 2^(t/T). With food for K cells, the logistic model gives N(t) = K / (1 + (K/N0 - 1) 2^(-t/T)), which
   reaches K/2 after T log2(K/N0 - 1). The slider changes T.
   free, logistic, half_time and growth_body in site/gen.py compute and draw the same; tests/test_interactive.py
   compares them. */
bhbFigure("growth", (function () {
  var N0 = 1e6, K = 1e9, X0 = 40, Y0 = 172, S = 38, U = 118, HOURS = 6, W = 300, H = 208, TOP = 1.28;
  var WORDS = {
    en: { time: "time (hours)", cells: "billion cells in 1 ml", free: "no limit", logistic: "food for one billion" },
    vi: { time: "thời gian (giờ)", cells: "tỉ tế bào trong 1 ml", free: "không giới hạn",
      logistic: "đủ thức ăn cho một tỉ" },
  };

  function free(t, T) { return N0 * Math.pow(2, t / T); }
  function logistic(t, T) { return K / (1 + (K / N0 - 1) * Math.pow(2, -t / T)); }
  function gx(t) { return X0 + S * t; }
  function gy(n) { return Y0 - U * n / 1e9; }
  function f1(x) { return x.toFixed(1); }

  function curve(model, T, end, steps) {
    var pts = [];
    for (var i = 0; i <= steps; i++) {
      var h = end * i / steps;
      pts.push(f1(gx(h)) + "," + f1(gy(model(h, T))));
    }
    return pts.join(" ");
  }

  function line(cls, x1, y1, x2, y2) {
    return '<line class="' + cls + '" x1="' + f1(x1) + '" y1="' + f1(y1) + '" x2="' + f1(x2) + '" y2="' + f1(y2) +
      '"/>';
  }

  function text(cls, x, y, anchor, s) {
    return '<text class="' + cls + '" x="' + f1(x) + '" y="' + f1(y) + '" text-anchor="' + anchor + '">' +
      s + "</text>";
  }

  return {
    view: "0 0 " + W + " " + H,
    model: function (v) {
      var T = v.T / 60, half = T * Math.log2(K / N0 - 1);
      return { T: v.T, half: half, end: logistic(HOURS, T) / 1e6, say: half < HOURS ? "half" : "later" };
    },
    draw: function (v, m, t) {
      var T = v.T / 60, w = WORDS[t.lang] || WORDS.en, right = gx(HOURS) + 8;
      var end = Math.min(HOURS, T * Math.log2(TOP * 1e9 / N0));      // the dashed curve leaves the figure here
      var out = [line("axis", X0, Y0, right, Y0), line("axis", X0, Y0, X0, gy(TOP * 1e9)),
        line("ref", X0, gy(K), right, gy(K))];
      for (var h = 0; h <= HOURS; h++) {
        out.push(line("tick", gx(h), Y0, gx(h), Y0 + 4), text("num", gx(h), Y0 + 16, "middle", h));
      }
      [0.5, 1].forEach(function (n) {
        var y = gy(n * 1e9);
        out.push(line("tick", X0 - 4, y, X0, y), text("num", X0 - 7, y + 4, "end", n < 1 ? t.num(n, 1) : n));
      });
      out.push(text("num", right, Y0 + 31, "end", w.time), text("num", X0 - 30, 10, "start", w.cells),
        '<polyline class="alt" points="' + curve(free, T, end, 60) + '"/>',
        '<polyline class="path" points="' + curve(logistic, T, HOURS, 72) + '"/>');
      // the labels stay clear of the curves: a slow curve ends at the right edge, with its label above it
      out.push(end < HOURS ? text("lab", gx(end) - 9, gy(TOP * 1e9) + 22, "end", w.free)
        : text("lab", right, gy(free(end, T)) - 6, "end", w.free));
      out.push(v.T <= 20 ? text("lab a", right, gy(K) + 74, "end", w.logistic)
        : text("lab a", X0 + 8, gy(K) + 14, "start", w.logistic));
      out.push('<circle class="dot-a" cx="' + X0 + '" cy="' + f1(gy(N0)) + '" r="3"/>');
      return out.join("\n");
    },
  };
})());
