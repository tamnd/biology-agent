/* The seeds of a sunflower head in the model of H. Vogel (1979): the seed i is at the distance c sqrt(i) from the
   centre, turned by the same angle from the seed before it. The slider changes this angle from the golden angle,
   180 (3 - sqrt 5) degrees. The seeds of one spiral in steps of 21 and one in steps of 34 are marked; the lines
   through them are drawn at the golden angle only.
   seed, seed_gap and seedhead_body in site/gen.py compute and draw the same; tests/test_interactive.py compares
   them. */
bhbFigure("seedhead", (function () {
  var N = 250, C = 8.2, W = 280, GOLDEN = Math.PI * (3 - Math.sqrt(5));
  var SPIRALS = [[21, 16, "one"], [34, 12, "two"]];     // the step, the first seed and the class

  function f1(x) { return x.toFixed(1); }

  function seed(i, a) {
    var r = C * Math.sqrt(i);
    return [W / 2 + r * Math.cos(i * a), W / 2 - r * Math.sin(i * a)];
  }

  function gap(a) {
    var p = [], best = Infinity;
    for (var i = 1; i <= N; i++) {
      var s = seed(i, a);
      for (var j = 0; j < p.length; j++) best = Math.min(best, Math.hypot(s[0] - p[j][0], s[1] - p[j][1]));
      p.push(s);
    }
    return best / C;
  }

  return {
    view: "0 0 " + W + " " + W,
    model: function (v) {
      var a = GOLDEN + v.d * Math.PI / 180;
      return { angle: a * 180 / Math.PI, gap: gap(a), say: Math.abs(v.d) < 1e-9 ? "golden" : "other" };
    },
    draw: function (v, m, t) {
      var a = GOLDEN + v.d * Math.PI / 180, marked = {}, out = [];
      SPIRALS.forEach(function (s) {
        var pts = [];
        for (var i = s[1]; i <= N; i += s[0]) {
          marked[i] = s[2];
          pts.push(seed(i, a).map(f1).join(","));
        }
        if (m.say === "golden") out.push('<polyline class="way ' + s[2] + '" points="' + pts.join(" ") + '"/>');
      });
      ["", "one", "two"].forEach(function (name) {
        out.push('<g class="' + (name ? "seed " + name : "seed") + '">');
        for (var i = 1; i <= N; i++) {
          if ((marked[i] || "") !== name) continue;
          var p = seed(i, a);
          out.push('<circle cx="' + f1(p[0]) + '" cy="' + f1(p[1]) + '" r="' + f1(2.7 + 2.5 * i / N) + '"/>');
        }
        out.push("</g>");
      });
      return out.join("\n");
    },
  };
})());
