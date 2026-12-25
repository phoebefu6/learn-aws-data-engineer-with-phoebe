/* Page exercises for sessions 2 to 6. Each LAB has groups of buttons and a pure run(choice), so node can test it. All of it is constructed. */
(function (root) {
  var good = function (tag, text) { return ["good", tag, text]; }, part = function (tag, text) { return ["part", tag, text]; }, bad = function (tag, text) { return ["bad", tag, text]; };
  var SERVICES = [["streams", "Kinesis Data Streams"], ["firehose", "Firehose"], ["msk", "Amazon MSK"], ["flink", "Managed Flink"], ["file", "A file each night"]];
  var JOBS = [
    ["a", "Screen in the waiting room", "streams", "The screen changes within seconds, and after a mistake you can read the morning again.",
      { firehose: "Firehose collects records first, and it does not keep them for a second reader. After a mistake, you cannot read them again from there.", msk: "It works. But now you run Kafka for one small screen.", flink: "Flink reads a stream and calculates. It still needs a stream to read from.", file: "Tomorrow, the screen will show who waited today." }],
    ["b", "All events in S3, 5 minutes late is fine", "firehose", "No program to write. It collects, changes the format to Parquet and writes to S3.",
      { streams: "It works, but you write and look after the program that makes the files.", msk: "It works, with a connector and a Kafka cluster. That is a lot for one copy.", flink: "It works, but there is nothing to calculate here.", file: "They asked for five minutes, not one day." }],
    ["c", "The lab partner's programs use Kafka", "msk", "Their programs keep working. Only the address and the sign-in change.",
      { streams: "Their programs speak Kafka. Somebody has to change all of them.", firehose: "It can read from MSK, but their programs cannot talk to it as if it were Kafka.", flink: "It can read Kafka, but it is not a place to send events to.", file: "Their programs send events, not files." }],
    ["d", "Average wait in the last 15 minutes, always", "flink", "It remembers the last 15 minutes, and it can use the time when things happened, also if events are late.",
      { streams: "It carries the events. Who calculates, remembers 15 minutes and waits for late ones?", firehose: "It carries events. It does not calculate across many of them.", msk: "It carries the events. The calculation is still missing.", file: "The last 15 minutes of yesterday." }],
    ["e", "The monthly bill", "file", "Simple, cheap, and easy to run again. Nobody pays a bill faster because the data was live.",
      { streams: "It works, and you pay every hour for something that is read once a month.", firehose: "It works. But the monthly numbers can come from the files that you already have.", msk: "A cluster for one report a month.", flink: "A program that never sleeps, for a report that is read once a month." }]
  ];
  var LABS = {
    "skew-lab": {
      groups: [["w", "Workers", [[10, "10"], [20, "20"], [40, "40"]]], ["by", "Share out rows", [["patient", "By patient"], ["clinic", "By clinic"], ["split", "By patient, heavy ones split"]]], ["files", "Files in S3", [["small", "1.2 million small ones"], ["big", "2,000 larger ones"]]]],
      start: { w: 10, by: "patient", files: "small" },
      run: function (c) { // 60 million rows, 100,000 rows a minute for each worker
        var top = c.by === "patient" ? 0.35 + 0.65 / c.w : c.by === "clinic" ? 5 / 12 : 1.1 / c.w, work = 600 * top, open = c.files === "small" ? 20 + 400 / c.w : 2;
        var min = work + open, cost = c.w * min / 60 * 0.44, idle = 1 - 1 / (top * c.w), ok = min < 60;
        var say = ok ? (c.files === "small" ? "Under one hour, but you pay a lot of it for opening tiny files. Make larger files, and look at the price again." : c.w === 40 ? "Under one hour. Now that the work is shared fairly, more workers really help, for nearly the same money." : "Under one hour, and much cheaper than at the start. The report did not change, only who does the work.")
          : c.by === "split" ? (c.files === "small" ? "The work is shared fairly now. But every tiny file has to be found and opened first." : "Very close. The work is fair, so now one more change will really help.")
            : c.by === "clinic" ? "There are only four clinics, so only four workers get any rows. The others are paid to wait." : c.w > 10 ? "You pay for more workers, and they wait for the same busy one. All walk-in visits still go to one worker." : "One worker has all the walk-in visits. The other nine wait for it.";
        return { ok: ok, stats: [[Math.round(min) + " min", "the job takes"], ["$" + cost.toFixed(2), "each night"], [Math.round(idle * 100) + "%", "of paid time is waiting"]], say: say };
      }
    },
    "place-lab": {
      groups: [["v", "Visits", [["even", "Evenly"], ["clinic", "By clinic"], ["patient", "By patient"]]], ["p", "Patients", [["even", "Evenly"], ["patient", "By patient"], ["all", "A copy on every node"]]], ["s", "Order of visits", [["none", "As loaded"], ["day", "By day"]]], ["m", "The report", [["ask", "Calculated each time"], ["save", "Saved before 7:00"]]]],
      start: { v: "clinic", p: "even", s: "none", m: "ask" },
      run: function (c) {
        var travel = c.p === "all" || (c.v === "patient" && c.p === "patient") ? 0 : c.v === c.p || c.p === "even" ? 24 : 15, read = c.s === "day" ? 1 : 22, top = c.v === "clinic" ? 2.3 : 1, sec = read + travel + 6 * top;
        var ok = !travel && c.s === "day" && top === 1, open = c.m === "save" ? 1 : sec;
        var say = c.m === "save" ? (ok ? "Fast for everybody, and quick to prepare. Remember the price: a saved report shows the data of the last refresh." : "It opens fast, because the slow work is now hidden before 7:00. The next question that nobody has saved is still slow.")
          : ok ? "Nothing travels, few blocks are read, and all slices work equally. This helps every question about one month, also the ones you did not expect."
            : top > 1 ? "Mill Lane has the most visits, so one slice does the most work. The others wait. You know this from session 2." : travel ? "Rows travel between machines for every join. Can matching rows live in the same place?" : "The join is good now. But to find one month, it still reads most of the table.";
        return { ok: ok, stats: [[Math.round(open) + " s", "until it opens"], [travel ? "Yes" : "No", "patient rows travel"], [read === 1 ? "3%" : "55%", "of the blocks are read"], [top.toFixed(1) + "x", "busiest slice"]], say: say };
      }
    },
    "pick-lab": {
      groups: JOBS.map(function (j) { return [j[0], j[1], SERVICES]; }),
      start: { a: "msk", b: "msk", c: "msk", d: "msk", e: "msk" },
      run: function (c) {
        var n = 0, lines = JOBS.map(function (j) { var hit = c[j[0]] === j[2]; if (hit) n++; return hit ? good("Fits", j[1] + ": " + j[3]) : part("Look again", j[1] + ": " + j[4][c[j[0]]]); });
        return { ok: n === 5, stats: [[n + " of 5", "fit well"]], lines: lines, say: n === 5 ? "All five fit. Notice that you never needed one service for everything." : "" };
      }
    },
    "night-lab": {
      groups: [["check", "Check the file", [["none", "Never"], ["after", "After loading"], ["before", "Before loading"]]], ["retry", "Try again", [["none", "Never"], ["all", "After every fault"], ["busy", "Only if it was busy"]]], ["again", "Run a day twice", [["add", "Add the rows"], ["replace", "Replace the day"]]]],
      start: { check: "none", retry: "none", again: "add" },
      run: function (c) {
        var lines = [
          c.check === "none" ? bad("Monday", "\"fee\" is now called \"amount\". The job is green, and the report shows income 0.") : c.check === "after" ? part("Monday", "\"fee\" is now called \"amount\". You get an alarm, but the wrong report is already on the manager's screen.") : good("Monday", "\"fee\" is now called \"amount\". The file waits outside. The report shows Sunday, and says so."),
          c.retry === "none" ? bad("Tuesday", "The service was busy for ten seconds. The job stops, and somebody has to start it by hand.") : good("Tuesday", "The service was busy for ten seconds. The second try works, and nobody notices."),
          c.retry === "all" ? part("Wednesday", "A password has changed. The job tries it three times, and you hear about it an hour later.") : good("Wednesday", "A password has changed. The job stops at once and tells you why."),
          c.again === "add" ? bad("Thursday", "Somebody ran Tuesday again, to be safe. Now Tuesday is there twice, and its income has doubled.") : good("Thursday", "Somebody ran Tuesday again, to be safe. Nothing changed.")
        ], n = lines.filter(function (l) { return l[0] === "good"; }).length;
        return { ok: n === 4, stats: [[n + " of 4", "quiet days"], [lines.filter(function (l) { return l[0] === "bad"; }).length, "days with trouble"]], lines: lines, say: n === 4 ? "Four quiet days. Bad files wait outside, short faults repair themselves, and running it again is safe." : "" };
      }
    },
    "access-lab": {
      groups: [["r", "Reception", [["all", "The whole table"], ["own", "Names, own clinic only"], ["codes", "Codes, no names"]]], ["f", "Finance", [["all", "The whole table"], ["fees", "Visit, clinic, fee"], ["none", "Nothing"]]], ["h", "Health office", [["names", "Visits with names"], ["codes", "Visits with codes"], ["totals", "Weekly totals"]]], ["l", "Log of who reads files", [["off", "Off, as AWS sets it"], ["on", "On"]]]],
      start: { r: "all", f: "all", h: "names", l: "off" },
      run: function (c) {
        var lines = [
          c.r === "own" ? good("Reception", "They can call the next patient, and they see no other clinic.") : c.r === "all" ? bad("Reception", "Somebody at Mill Lane looks up a neighbour who goes to Station View.") : part("Reception", "Safe, but nobody can call \"ab909c26d839\" in the waiting room."),
          c.f === "fees" ? good("Finance", "They can send the bills, and they never see why somebody came.") : c.f === "all" ? bad("Finance", "They can read every status and birth date. They never asked for that.") : part("Finance", "Safe, but the bills are not sent. On Friday somebody will send them the whole table by email."),
          c.h === "totals" ? good("Health office", "They get their answer. Groups with fewer than five patients are hidden.") : c.h === "names" ? bad("Health office", "They asked not to know who anybody is. Now you have sent health data with names.") : part("Health office", "Better. But one line with an age, a clinic and a time can still point to one person. They only asked for totals."),
          c.l === "on" ? good("The patient", "\"Who looked at my record?\" You have an answer. It costs a little for each request.") : bad("The patient", "\"Who looked at my record?\" You do not know, and you cannot find out afterwards.")
        ], n = lines.filter(function (l) { return l[0] === "good"; }).length;
        return { ok: n === 4, stats: [[n + " of 4", "are happy and safe"]], lines: lines, say: n === 4 ? "Everybody can do their work, and nobody sees more than that. This is what you build in the next hour." : "" };
      }
    }
  };
  if (typeof module !== "undefined") module.exports = LABS;
  if (typeof document === "undefined") return;
  Object.keys(LABS).forEach(function (id) {
    var box = document.getElementById(id), lab = LABS[id];
    if (!box) return;
    var c = Object.assign({}, lab.start);
    box.innerHTML = lab.groups.map(function (g, i) {
      return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o, k) { return '<button type="button" class="lp-btn" data-g="' + i + '" data-v="' + k + '">' + o[1] + "</button>"; }).join("") + "</div>";
    }).join("") + '<div class="lp-stats"></div><div class="lab-lines" aria-live="polite"></div><p class="lp-say" aria-live="polite"></p>';
    function draw() {
      var o = lab.run(c);
      box.querySelectorAll("[data-g]").forEach(function (b) { var g = lab.groups[b.getAttribute("data-g")], on = c[g[0]] === g[2][b.getAttribute("data-v")][0]; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
      box.querySelector(".lp-stats").innerHTML = o.stats.map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
      box.querySelector(".lab-lines").innerHTML = (o.lines || []).map(function (l) { return '<div class="lab-line ' + l[0] + '"><span class="lab-tag">' + l[1] + "</span><p>" + l[2] + "</p></div>"; }).join("");
      box.querySelector(".lp-say").textContent = o.say;
    }
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; var g = lab.groups[b.getAttribute("data-g")]; c[g[0]] = g[2][b.getAttribute("data-v")][0]; draw(); });
    draw();
  });
})(typeof window !== "undefined" ? window : globalThis);
