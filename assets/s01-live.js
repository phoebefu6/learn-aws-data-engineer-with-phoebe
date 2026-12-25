/* Move a database that is in use: three choices, one simulated night and morning. run() is pure, so node can test it.
   120 visits are read one a minute from 01:00. Changes come every few minutes. All of it is constructed. */
(function (root) {
  var ROWS = 120, NOON = 660, STOP = 10, LAG = 6, ASK = 30;
  var CHOICE = [
    ["copy", "First copy", [["stop", "Close the clinics"], ["work", "Copy while they work"]]],
    ["after", "Then", [["none", "Nothing more"], ["ask", "Ask for changed rows"], ["log", "Read the database log"]]],
    ["when", "Switch over", [["end", "When the copy ends"], ["noon", "At 12:00, at once"], ["wait", "At 12:00, after 10 closed minutes"]]]
  ];
  function events(from, to) { // the same changes every time
    var x = 7, list = [], next = ROWS, r = function () { x = (x * 1103 + 377) % 65536; return x / 65536; };
    for (var t = 2; t < to; t += 3) {
      var k = r(), pick = r();
      if (k < 0.3) list.push([t, "I", next++]); else list.push([t, k < 0.45 ? "D" : "U", Math.floor(pick * next)]);
    }
    return list.filter(function (e) { return e[0] >= from; });
  }
  function real(list) { // a database logs only what happened: no update of a visit that is already deleted
    var there = {}; for (var i = 0; i < ROWS; i++) there[i] = true;
    return list.filter(function (e) { if (e[1] !== "I" && !there[e[2]]) return false; there[e[2]] = e[1] !== "D"; return true; });
  }
  function run(c) {
    var end = c.when === "end" ? ROWS : NOON, ev = real(events(c.copy === "stop" ? ROWS : 0, end)), old = {}, copy = {}, i, at = 0;
    var act = function (db, e) { if (e[1] === "I") db[e[2]] = e[0]; else if (db[e[2]] !== undefined) { if (e[1] === "D") delete db[e[2]]; else db[e[2]] = e[0]; } };
    for (i = 0; i < ROWS; i++) old[i] = 0;
    for (i = 0; i < ROWS; i++) { while (at < ev.length && ev[at][0] <= i) act(old, ev[at++]); if (old[i] !== undefined) copy[i] = old[i]; }
    while (at < ev.length) act(old, ev[at++]);
    var done = c.when === "end", known = c.when === "wait" ? end : c.after === "log" ? end - LAG : Math.floor((end - 1) / ASK) * ASK;
    if (!done && c.after === "log") ev.forEach(function (e) { if (e[0] <= known) { if (e[1] === "D") delete copy[e[2]]; else if (copy[e[2]] === undefined || copy[e[2]] < e[0]) copy[e[2]] = e[0]; } });
    if (!done && c.after === "ask") { // asks "what changed since?", so it sees rows that still exist
      var seen = {}; for (i = 0; i < ROWS; i++) seen[i] = 0;
      var j = 0; for (var t = ASK; t <= known; t += ASK) { while (j < ev.length && ev[j][0] <= t) act(seen, ev[j++]); if (t >= ROWS) for (var k in seen) if (seen[k] > 0) copy[k] = seen[k]; }
    }
    var out = { closed: (c.copy === "stop" ? ROWS : 0) + (c.when === "wait" ? STOP : 0), missing: 0, extra: 0, wrong: 0, changes: ev.length };
    for (var a in old) { if (copy[a] === undefined) out.missing++; else if (copy[a] !== old[a]) out.wrong++; }
    for (var b in copy) if (old[b] === undefined) out.extra++;
    out.ok = !(out.missing + out.extra + out.wrong);
    return out;
  }
  function say(c, o) {
    if (o.ok) return c.copy === "stop" ? (c.when === "end" ? "Every visit is right. The price is two closed hours. If nobody works at night, choose this one: it is the simplest." : "Every visit is right, but the clinics were closed for two hours. You did not need that.") : "Every visit is right, and the clinics were closed for ten minutes. This is the usual plan when a database cannot stop.";
    if (c.when === "end") return c.after === "none" ? "The copy took two hours, and the old database did not wait for it." : "You switched too early. Nobody has applied the changes of the night yet.";
    if (c.after === "none") return "The copy shows the old database as it was in the night. Every change since then is lost.";
    if (c.after === "ask") return o.missing + o.wrong ? "New and changed visits arrive every half hour. Deleted ones are still there, because a deleted row cannot answer your question." : "Nearly. But " + o.extra + " deleted visits are still in the copy. You asked which rows changed, and a deleted row cannot answer.";
    return "Very close. The copy is a few minutes behind, and those last changes are lost. Stop writing for a moment, and let it catch up.";
  }
  if (typeof module !== "undefined") module.exports = { run: run, say: say, CHOICE: CHOICE };
  if (typeof document === "undefined") return;
  var box = document.getElementById("copy-lab");
  if (!box) return;
  var c = { copy: "work", after: "none", when: "end" };
  box.innerHTML = CHOICE.map(function (g) {
    return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o) { return '<button type="button" class="lp-btn" data-g="' + g[0] + '" data-v="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>";
  }).join("") + '<div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
  function draw() {
    var o = run(c);
    box.querySelectorAll("[data-g]").forEach(function (b) { var on = c[b.getAttribute("data-g")] === b.getAttribute("data-v"); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    box.querySelector(".lp-stats").innerHTML = [[o.closed + " min", "clinics closed"], [o.missing, "new visits missing"], [o.extra, "deleted visits still there"], [o.wrong, "visits with old details"]].map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
    box.querySelector(".lp-say").textContent = say(c, o);
  }
  box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; c[b.getAttribute("data-g")] = b.getAttribute("data-v"); draw(); });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
