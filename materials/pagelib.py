"""Shared page kit for every session. Palette: clinic blue + mint, same as the earlier AWS courses (approved 2026-12-25).
Each session is materials/sNN.py. Build with: python3 materials/build.py 02   (or: all)
"""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
C = dict(p="#5A6BAF", deep="#27315C", mid="#4A5A9C", soft="#C3CCEA", t50="#F0F3FC", ink="#1B2038", muted="#4F5674", faint="#C9CEE0", hair="#E2E6F3", wink="#0F5E43", warm="#86DDB8", w50="#E6F8F0", paper="#FBFCFF")
base = "https://phoebefu6.github.io/"
SLUG = "learn-aws-data-engineer-with-phoebe"
PAGES = [('01-move-it-while-they-work.html', 'Move it while they work'), ('02-one-worker-does-all-the-work.html', 'One worker does all the work'), ('03-reports-before-the-coffee.html', 'Reports before the coffee is ready'), ('04-visits-that-arrive-all-day.html', 'Visits that arrive all day'), ('05-stop-the-bad-load.html', 'Stop the bad load'), ('06-who-may-see-it.html', 'Who may see it, then build it')]
N = len(PAGES)
LAB = ("aws-lab.html", "AWS lab: find the slow worker")
V="?v=1"
DASH = ' stroke-dasharray="7 6"'
esc = lambda s: s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def style(p): return f"""<style>.{p}H{{font:800 13px Inter,sans-serif;fill:{C['ink']}}}.{p}S{{font:400 12px Inter,sans-serif;fill:{C['ink']}}}.{p}A{{font:700 12px Inter,sans-serif;fill:{C['deep']}}}</style>"""
def sk(i, seed): return f'<filter id="{i}" x="-3%" y="-3%" width="106%" height="106%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="{seed}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter>'
def T(c, x, y, t): return f'<text class="{c}" x="{x}" y="{y}">{t}</text>'

def fig(p, h, aria, caption, shapes, texts, seed=11):
    """One hand-drawn figure, 880 wide. p = unique 2-letter prefix. Shapes sit in the wobble group,
    texts outside it. Text classes: pH heading 13px, pS note 12px, pA label 12px. Arrow: marker-end="url(#pAr)"."""
    return f'''<figure class="zoomable"><svg viewBox="0 0 880 {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{aria}">
<defs>{sk(p+"Sk",seed)}<marker id="{p}Ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M1 1 L9 5 L1 9" fill="none" stroke="{C['ink']}" stroke-width="1.6"/></marker></defs>{style(p)}
<g filter="url(#{p}Sk)" fill="none" stroke="{C['ink']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{shapes}</g>
{texts}</svg><figcaption>🔍 Click to zoom - {caption}</figcaption></figure>'''

lk=lambda s,t: f'<a href="{base}{s}/">{t} ↗</a>'
def card(mode,title,mins,body,o=""):
    return f'<details class="card"{o}><summary><span class="mode {mode}">{"Live" if mode=="live" else "Self-study"}</span>{title}<span class="mini">{mins} min</span><span class="caret">▶</span></summary><div class="body">{body}</div></details>'
def kick(l,h,tag=""): return f'<div class="section-kicker"><span class="klabel">{l}</span><h2>{h}</h2>{tag}</div>'
def step(p,label="",code=""):
    esc=code.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    return f'<div class="step"><p>{p}</p>'+(f'<div class="prompt-box good"><span class="label">{label}</span>{esc}</div>' if code else "")+'</div>'
def quiz(n,ans,q,opts,why):
    return f'<div class="quiz-q" data-answer="{ans}"><p class="qtext">{n} · {q}</p>'+"".join(f'<button class="qopt" type="button">{"ABCD"[i]} · {o}</button>' for i,o in enumerate(opts))+f'<p class="qwhy">{why}</p></div>'
def cov(s,n,d): return f'<div class="covered-row"><span class="status pill {"solid" if s else "light"}">{"✓" if s else "◐"}</span><span class="name">{n}</span><span class="note">{d}</span></div>'
def timer(n, mins=25): return f'<div class="lp-box" id="drill-timer" data-session="{n}" data-minutes="{mins}"></div>'
def solution(n, start="\ndef "):
    """The worked answer as shown on the page: solution.py from `start` (default: first def) to the main block."""
    s = (ROOT/f"starter/session-{n:02d}/solution.py").read_text()
    s = s[s.index(start):].lstrip()
    return esc((s[:s.index("if __name__")] if "if __name__" in s else s).rstrip())

def shell(n, h1, sub, desc, chips, agenda, body, scripts=(), mins=25):
    f, title = PAGES[n-1]; t = 15 + mins
    prev = f'<a href="{PAGES[n-2][0]}">← Prev: {PAGES[n-2][1]}</a>' if n > 1 else '<a href="../index.html">← Course home</a>'
    nxt = f'<a href="{PAGES[n][0]}">Next: {PAGES[n][1]} →</a>' if n < N else f'<a href="{LAB[0]}">Next: {LAB[1]} →</a>'
    js = "".join(f'<script src="../assets/{x}{V}"></script>\n' for x in ("timer.js", *scripts, "app.js"))
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="{title} - learn aws data engineer with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/courses/{f}">
<!-- social:end -->
<title>Session {n} · {title} - learn aws data engineer with phoebe</title>
<link rel="stylesheet" href="../assets/style.css{V}">
</head>
<body>
<div class="toolbar"><div class="wrap">
<span class="crumb"><a href="../index.html">{SLUG}</a> / Session {n} of {N}</span>
<button class="btn" id="toggle-all" type="button">Expand all</button>
<button class="btn primary" id="zoom-toggle" type="button">Projector zoom: off</button>
</div></div>
<header class="masthead"><div class="wrap">
<div class="eyebrow">AWS Data Engineer with Phoebe · Session {n} of {N}</div>
<h1>{h1}</h1>
<p class="sub">{sub}</p>
<div class="chip-row">{chips}<span class="chip time">{t + 5} min</span></div>
<div class="agenda"><span class="a2" style="flex:3">0-15 · {agenda}</span><span class="a3" style="flex:{mins/5}">15-{t} · {"Coding drill" if mins == 25 else "Live build"}</span><span class="a4" style="flex:1.2">{t}-{t + 5} · Quiz</span></div>
</div></header>
<main class="wrap">
{body}
<footer class="pagefoot"><span>Session {n} of {N} · {SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span><span>{prev} &nbsp;·&nbsp; {nxt}</span></footer>
</main>
{js}</body>
</html>
'''
    out = ROOT/"courses"/f; out.write_text(html); print(out)

LEVEL = '<span class="chip level">🟠 Advanced level</span>'
CHIPS = LEVEL + '<span class="chip audience">Python basics needed for the drill</span><span class="chip audience">No AWS account needed</span>'

def report(n):
    """What solution.py prints, run now, so the page always shows the real output."""
    import subprocess, sys
    return subprocess.run([sys.executable, "-B", "solution.py"], cwd=ROOT/f"starter/session-{n:02d}", capture_output=True, text=True, check=True).stdout.rstrip()

# ---- sections shared by sessions 2 to 6 ----
def R(x, y, w, h, f="#FFFFFF", dash=False): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}"{DASH if dash else ""}/>'
def A(p, d, dash=False): return f'<path d="{d}" marker-end="url(#{p}Ar)"{DASH if dash else ""}/>'
def sec(i, label, title, tag, body): return f'<section class="section" id="{i}">{kick(label, title, tag)}\n{body}</section>\n'
def part(n, covers, title, mins, body): return sec(f"part-{n}", f"Part {n} · covers {covers}", title, f'<span class="tag concept">{mins} min live</span>', body)
def intro(lede, win): return sec("intro", "Part 0", "Where we start", "", f'<p class="lede">{lede}</p><div class="callout win"><p><strong>★ What you walk out with.</strong> {win}</p></div>')
def drill(n, title, lede, steps, after, mins=25): return sec("demo-1", "Coding drill", title, '<span class="tag demo">★ ' + str(mins) + ' min · build it yourself</span>', f'<p class="lede">{lede}</p>\n{timer(n, mins)}\n<div class="steps">{"".join(steps)}</div>\n{after}')
def fails(n): return step("<strong>Run the tests and watch them fail (1 min).</strong> All seven should fail, because the functions are empty.", "★ In the terminal", f"cd starter/session-{n:02d}\npython3 -m unittest -v")
def answer(n, start): return card("self", "Compare with a worked answer", 5, '<p>Look only after your tests pass, or when the 25 minutes are up. Yours can look different and still be right.</p><div class="prompt-box good"><span class="label">★ solution.py</span>' + solution(n, start) + '</div>')
def real(t, b): return f'<div class="callout example"><span class="ex-pill">Real world</span><p><strong>{t}</strong> {b}</p></div>'
def tip(t, b): return f'<div class="callout tip"><p><strong>{t}</strong> {b}</p></div>'
def tbl(head, rows): return '<table class="clean"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{'<strong>' + c + '</strong>' if i == 0 else c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows) + "</table>"
def ending(n, homework, quizzes, sources, cheat, nxt):
    hw = sec("exercise", "Homework", f"Before session {n+1}" if n < N else "Keep going", '<span class="tag exercise">30 min</span>', "<ol>" + "".join(f"<li>{h}</li>" for h in homework) + "</ol>")
    qz = sec("quiz", "Check yourself", "Three questions", "", f"<p>Clear all three to stamp session {n} in your passport.</p>" + "".join(quiz(i+1, *q) for i, q in enumerate(quizzes)) + '<p class="quiz-score"></p>')
    so = sec("official", "Sources covered", "What this session teaches, and where it came from", "", '<div class="covered">' + "".join(cov(*s) for s in sources) + "</div>")
    ch = f'<section class="cheat" id="cheatsheet"><h3>Session {n} cheat sheet <span>· pin this</span></h3><div class="grid-2">' + "".join(f'<div class="cheat-item"><b>{b}</b><span>{s}</span></div>' for b, s in cheat) + "</div></section>\n"
    return hw + qz + so + ch + f'<div class="callout next"><span class="nx-pill">{"Next session" if n < N else "What next"}</span><p>{nxt}</p></div>'
