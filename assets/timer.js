/* Drill timer: 25 minutes, or data-minutes. Times are saved in this browser, per session. */
(function () {
  var t = document.getElementById("drill-timer");
  if (t) {
    var KEY = "lwp-drill:aws-data-engineer:" + (t.getAttribute("data-session") || "1"), LIMIT = Number(t.getAttribute("data-minutes") || 25) * 60, start = null, tick = null;
    var fmt = function (s) { return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); };
    var load = function () { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; } };
    t.innerHTML = '<div class="lp-row" style="margin:0"><span class="lp-clock">' + fmt(LIMIT) + '</span><button class="lp-btn main" type="button">Start the drill</button><span class="lp-log"></span></div>';
    var clock = t.querySelector(".lp-clock"), btn = t.querySelector("button"), log = t.querySelector(".lp-log");
    var show = function () {
      var a = load();
      log.textContent = a.length ? "Last time " + fmt(a[a.length - 1]) + ". Best " + fmt(Math.min.apply(null, a)) + "." : "Your times are saved in this browser.";
    };
    btn.addEventListener("click", function () {
      if (start === null) {
        start = Date.now(); btn.textContent = "Done, stop the clock";
        tick = setInterval(function () {
          var left = LIMIT - Math.floor((Date.now() - start) / 1000);
          clock.textContent = left >= 0 ? fmt(left) : "+" + fmt(-left);
        }, 250);
      } else {
        clearInterval(tick);
        var used = Math.max(1, Math.round((Date.now() - start) / 1000)), a = load();
        a.push(used); try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {}
        start = null; clock.textContent = fmt(used); btn.textContent = "Start again"; show();
      }
    });
    show();
  }
})();
