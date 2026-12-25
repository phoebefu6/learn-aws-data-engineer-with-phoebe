"""Landing page."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pagelib import *
style_css = "<style>" + (ROOT/"materials/landing.css").read_text() + "</style>"
G,Y,O,R = "#34D399","#FBBF24","#FB923C","#F87171"
S = [
 ("🚚",Y,"core","Copy a database while people use it, apply changes that arrive late or twice, and prove that both sides match.","Apply a day of changes, and find 33 hidden mistakes",["Copy, then changes","Late and twice","Same count?"]),
 ("⚖️",O,"stretch","Find the group that blocks a Spark job, split it, and prove that the report did not change.","From four hours to about 70 minutes, with the same workers",["One long bar","Cut the group","Where to run"]),
 ("☕",O,"stretch","Decide where Amazon Redshift keeps each row, and in which order, so that a report reads less.","Read 1 block instead of 22",["Where rows live","Which order","Saved answers"]),
 ("📡",O,"stretch","Send events that fail, arrive twice or arrive late, and still show the right number on the screen.","A waiting-room screen that you can trust",["The key decides","Quiet failures","Which service"]),
 ("🚧",O,"stretch","Stop a file with a renamed column, try again only when that helps, and make a job safe to run twice.","Eight nights, four problems, one correct table",["Check first","Try again","Who starts it"]),
 ("🔐",R,"capstone","Give each reader just enough, use codes instead of names, and answer who looked at a record.","A 60-minute live build from one paragraph",["Just enough","Codes, not names","Who opened it"]),
]
cards = "".join(f'''<a class="course-card" href="courses/{PAGES[i][0]}" style="--diff:{d}"><span class="cicon">{ic}</span><span class="cnum">Session {i+1} · {lv}</span><h3>{PAGES[i][1]}</h3><p>{p}</p><p><strong>Drill:</strong> {dr}.</p>{'<span class="meta"><span class="pill amber">▶ Start here</span></span>' if i==0 else ''}</a>
''' for i,(ic,d,lv,p,dr,_) in enumerate(S))
cards = cards.strip() + f'''
<a class="course-card" href="courses/{LAB[0]}" style="--diff:{R}"><span class="cicon">☁️</span><span class="cnum">AWS lab · after session 6</span><h3>Find the slow worker</h3><p>Start a slow Spark job in AWS Glue, find the long bar, repair it, stop a bad file, and correct one record.</p><p><strong>You need:</strong> an AWS account, about 90 minutes and about $1.</p><span class="meta"><span class="pill amber">☁️ real AWS</span></span></a>
'''
mm = {"title":"AWS Data\nEngineer","centerColor":C["deep"],"sessions":[{"label":lab,"href":"courses/"+PAGES[i][0],"color":s[1],"concepts":[{"label":c,"href":"courses/"+PAGES[i][0]+f"#part-{k+1}"} for k,c in enumerate(s[5])]} for i,(s,lab) in enumerate(zip(S,["Move it while\nthey work","One worker\ndoes it all","Before the\ncoffee","All day\nlong","Stop the\nbad load","Who may\nsee it"]))]}
def path(name, ns, why):
    a = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{PAGES[n-1][0]}">{n}</a>' for n in ns)
    return f'<div class="path"><b>{name}</b>{a}<span style="font-size:.82rem;color:var(--muted)">{why}</span></div>'
desc = "Six sessions and one AWS lab: move ten years of data while people work, make slow jobs fast, stop bad files, and decide who may see what. Practice for the AWS Data Engineer exam. Free, by Phoebe Fu."
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Learn AWS Data Engineer with Phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/">
<meta property="og:image" content="{base}{SLUG}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<!-- social:end -->
<title>Learn AWS Data Engineer with Phoebe</title>
<link rel="stylesheet" href="assets/style.css{V}">
{style_css}
</head>
<body>
<header class="masthead"><div class="wrap">
<div class="eyebrow">Learn with Phoebe · Data engineering on AWS</div>
<h1>Learn <span class="accent">AWS Data Engineer</span> with Phoebe</h1>
<p class="sub">The job finished. But are the numbers right, and why did it take four hours? With a small file, everything works. Practise what happens when the data is large, late, uneven or wrong.</p>
<div class="stats-row"><div class="stat"><b data-count="6">6</b><span>sessions</span></div><div class="stat"><b data-count="6">6</b><span>Python drills</span></div><div class="stat"><b data-count="1">1</b><span>AWS lab</span></div><div class="stat"><b data-count="60">60</b><span>minute live build</span></div></div>
</div></header>
<main class="wrap">
<section class="section"><div class="paths" style="margin-top:0"><h2>The six sessions 🎯</h2>
<p class="plede"><strong>Brackenhall Clinics</strong>, a constructed group of four clinics, wants ten years of visits in one place for its reports. The clinics stay open while you work. Each session takes 45 minutes: 15 of ideas, a 25-minute drill and a short quiz. The last drill takes an hour. You need basic Python and a little SQL. You need an AWS account only for the lab.</p></div>
<div class="course-grid">
{cards}</div>
<div class="diff-legend"><span><i style="background:{G}"></i>foundations</span><span><i style="background:{Y}"></i>core</span><span><i style="background:{O}"></i>stretch</span><span><i style="background:{R}"></i>capstone</span></div></section>
<section class="section"><div class="paths"><h2>Choose your path 🗺️</h2><p class="plede">New to this? Go in order. Short of time? Choose the row that fits.</p>
{path("🧭 The whole way",[1,2,3,4,5,6],"in order, with the AWS lab at the end")}
{path("🐢 A job that is too slow",[2,3],"uneven work first, then the warehouse")}
{path("🔢 Numbers that nobody trusts",[1,4,5],"moving, streaming and checking")}
{path("🎤 An interview next week",[2,5,6],"one slow job, one bad file, one live build")}
</div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>Your passport 🎫</h2><p class="plede">Answer all three quiz questions in a session to stamp it. Stamps are saved in this browser only.</p></div><div class="pp-strip"></div></section>
<section class="section"><div class="not-this"><h3>Looking for something else? 🧭</h3><table class="clean">
<tr><th>If you want to</th><th>Go here</th></tr>
<tr><td>Build a lake on AWS from the start</td><td>{lk("learn-medallion-lake-aws-with-phoebe","Medallion Lake on AWS")}</td></tr>
<tr><td>Understand streams, windows and late events</td><td>{lk("learn-streaming-data-with-phoebe","Streaming Data")}</td></tr>
<tr><td>Plan a whole move, with a rehearsal and a way back</td><td>{lk("learn-ship-platform-migration-with-phoebe","Ship a Platform Migration")}</td></tr>
<tr><td>Set permissions on tables, step by step</td><td>{lk("learn-lake-formation-athena-with-phoebe","Lake Formation and Athena")}</td></tr>
<tr><td>Build small apps from Lambda, queues and tables</td><td>{lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}</td></tr></table></div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>What is real here 🧾</h2></div><table class="clean">
<tr><th>What</th><th>Status</th></tr>
<tr><td>AWS facts and prices</td><td><strong>Read on AWS's own pages</strong> on 25 December 2026. They change often</td></tr>
<tr><td>Brackenhall Clinics</td><td><strong>Constructed</strong> for teaching. No real clinic or patient, and nothing here is medical or legal advice</td></tr>
<tr><td>The numbers in the drills</td><td><strong>Really computed</strong> from that data. The minutes for each row are invented. Every drill comes with tests and a worked answer</td></tr>
<tr><td>The AWS lab</td><td><strong>Not run on a real account yet.</strong> The queries and checks were tested on a laptop, without Spark</td></tr>
<tr><td>The exam (DEA-C01)</td><td><strong>These sessions are not enough to pass.</strong> The exam covers many more services. Use AWS's exam guide and its official practice questions too. This is not a product of AWS</td></tr></table></section>
<section class="section mm-section"><h2>The knowledge map 🧠</h2><p class="mm-lede">Point at a session to highlight its ideas. Click any box to go there.</p><div class="mm-wrap"><div id="mindmap"></div></div></section>
<footer class="pagefoot"><span>{SLUG} · by Phoebe Fu</span><span>📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span></footer>
</main>
<script>window.MINDMAP_DATA = {json.dumps(mm)};</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js{V}"></script>
</body>
</html>
'''
(ROOT/"index.html").write_text(html); print("index")
