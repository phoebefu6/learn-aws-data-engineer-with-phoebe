"""Session 3: Redshift. Where rows live, in which order, how to load them, saved results, data that stays in S3."""
from pagelib import *
f1 = fig("fa", 300, "Two designs. On the left, visits are placed by clinic and patients by patient number, so patient rows have to travel between slices for a join. On the right, both tables are placed by patient number, so each slice already has what it needs.",
 "left: patient rows travel for every join. Right: they are already there",
 "".join(R(x+i*102,70,92,150) + R(x+i*102+10,84,72,h,C["soft"]) + R(x+i*102+10,180,72,28,C["w50"]) for x,hs in ((30,(84,40,30,22)),(460,(56,52,54,55))) for i,h in enumerate(hs))
 +A("fa","M96 226 C130 262 170 262 188 226")+A("fa","M290 226 C240 270 120 270 84 226")+A("fa","M372 226 C350 262 320 262 304 226"),
 T("faA",30,36,"VISITS BY CLINIC, PATIENTS BY NUMBER")+T("faA",460,36,"BOTH BY PATIENT NUMBER")
 +"".join(T("faS",x+i*102+14,60,f"Slice {i+1}")+T("faS",x+i*102+18,100,"visits")+T("faS",x+i*102+18,199,"patients") for x in (30,460) for i in range(4))
 +T("faS",30,284,"Slice 1 has the most visits, so the others wait for it")+T("faS",460,284,"Nothing travels, and all slices finish together"),9)
f2 = fig("fb", 250, "The top row shows ten blocks as loaded. Each block has visits from all ten years, so all of them may contain December 2026. The bottom row is sorted by day. Only the last block can contain December 2026.",
 "each block remembers its smallest and largest day",
 "".join(R(170+i*68,50,60,44,C["warm"])+R(170+i*68,140,60,44,C["warm"] if i==9 else "#FFFFFF") for i in range(10)),
 T("fbA",30,77,"AS LOADED")+T("fbA",30,167,"SORTED BY DAY")+"".join(T("fbS",184+i*68,77,"17-26")+T("fbS",184+i*68,167,f"20{17+i}") for i in range(10))
 +T("fbS",170,116,"Every block may have a visit of December 2026, so all of them are read")+T("fbS",170,208,"Only the last block is read. The others are skipped without opening them"),13)
DDL = '''CREATE TABLE visits (
  visit   varchar(12),
  day     date,
  patient varchar(12),
  clinic  varchar(40),
  fee     int
)
DISTSTYLE KEY DISTKEY (patient)
SORTKEY (day);

COPY visits FROM 's3://your-bucket/visits/'
IAM_ROLE default
FORMAT AS PARQUET;'''
MV = '''CREATE MATERIALIZED VIEW month_by_clinic
AUTO REFRESH YES AS
SELECT date_trunc('month', day) AS month, clinic,
       count(*) AS visits, sum(fee) AS fees
FROM visits
GROUP BY 1, 2;'''
desc = "Session 3 of 6. Where Amazon Redshift keeps each row, why the order of rows decides how much it reads, how to load without trouble, and when a saved result helps. Ends with a 25-minute Python drill."
body = intro("At eight o'clock the manager opens one report: visits and fees for each area, for December. It takes a minute. Forty people do the same between eight and nine. The data is in Amazon Redshift, the AWS data warehouse, and nobody ever chose how it is stored there.",
 "A design for two tables that you can defend with numbers, and a short list of what to check when a warehouse is slow.")
body += part(1,"where the rows live","Keep together what you join",5,f'''<p class="lede">Redshift shares out each table over several slices, and each slice works on its own rows. If you join two tables and the matching rows are in different places, they have to travel first.</p>
{f1}
{card("live","Four ways to place a table",2,tbl(("Style","What it does","Good for"),[("KEY","The same value in one column always goes to the same slice","Two large tables that you often join on this column"),("ALL","A full copy on every node","Small tables that change slowly, such as clinics"),("EVEN","Deals the rows out like cards","A table that you do not join"),("AUTO","Redshift chooses, and can change its mind later","The start. This is the default")])+"<p>For KEY, choose a column with many different values and no giant group. With the walk-in number P-0000 from session 2, one slice would get a third of all visits.</p>"," open")}
{card("live","Ask Redshift what travels",1,"<p>Write <code>EXPLAIN</code> in front of a slow query. Look at the lines with a join.</p>"+tbl(("You read","It means"),[("<code>DS_DIST_NONE</code> or <code>DS_DIST_ALL_NONE</code>","Nothing travels"),("<code>DS_DIST_INNER</code>","One table is sent around"),("<code>DS_BCAST_INNER</code>, <code>DS_DIST_BOTH</code>","A whole table is copied to all nodes, or both are sent around. AWS calls these two not good")]))}''')
body += part(2,"order, loading and keys","Read one block, not forty",5,f'''<p class="lede">Redshift keeps each column in blocks of 1 MB, and it remembers the smallest and the largest value of each block. If the day you want cannot be in a block, it does not open it.</p>
{f2}
<p><strong>Try it.</strong> Make this report fast, also for questions that nobody has asked before.</p>
<div class="lp-box" id="place-lab"></div>
{card("live","Sort by what you filter",1,"<p>Most reports ask for a time, so sort by day. With two columns, the order matters: a key on clinic and then day helps if you ask for one clinic. If you ask only for a day, it helps less. In the drill, it reads 4 blocks instead of 1.</p>"," open")}
{card("live","Loading, and a surprise",2,"<p>Load with one <code>COPY</code> command for many files, not with many commands at once. AWS warns that Redshift would then load them one after another. Many single <code>INSERT</code> lines are slow too.</p><p>The surprise: you can write PRIMARY KEY, and Redshift will not check it. If you load the same file twice, every visit is there twice, and there is no error. Clean the data before you load it. The rule from session 1 works here too.</p>")}
{card("self","Both decisions in SQL",2,"<div class='prompt-box good'><span class='label'>★ Table and load</span>"+esc(DDL)+"</div><p>This was not run in a real warehouse. If you are not sure about the keys, leave both lines out. Redshift then uses AUTO for both, and looks at your queries.</p>")}''')
body += part(3,"saved results, and data that stays in S3","Do not calculate it twice",5,f'''<p class="lede">Forty people ask the same question every morning. The best design is still slower than an answer that is already there.</p>
{card("live","Two kinds of saved answers",2,tbl(("","Result cache","Materialized view"),[("What is it?","Redshift remembers the last answer to exactly the same query","A saved table with the result of a query that you chose"),("When does it stop?","When the data changes, or the query is written differently","Never, but it can be out of date until the next refresh"),("What do you do?","Nothing, it is on","Create it, and choose how it is refreshed")])+"<p>Redshift can use a materialized view even if a query does not name it, as long as the view is up to date. Always show the time of the last refresh on the report.</p>"," open")}
{card("live","Which door to the data?",2,tbl(("You need","Look at"),[("Ten years of old visits, asked for twice a year","Leave them in S3, and read them with Redshift Spectrum"),("A question now and then, and no warehouse at all","Athena on the files in S3"),("Forty people at eight o'clock","Concurrency scaling: more machines for a short time"),("The manager before the night job","Query priority in workload management (WLM)"),("Fresh data from a stream","Streaming ingestion into a materialized view"),("Changes from an Aurora database","Zero-ETL integration")]))}
{card("self","A saved report in SQL",1,"<div class='prompt-box good'><span class='label'>★ Months for each clinic</span>"+esc(MV)+"</div><p>Not run in a real warehouse. Sums and counts can often be refreshed by adding only what is new. Some queries have to be calculated again completely.</p>")}
{real("Is a warehouse needed?","For four clinics and a few reports, Athena on Parquet files may be enough. Redshift Serverless starts at 4 units for $0.375 each per hour (US East, December 2026), and you pay while it works. Ask how many people wait for an answer, and how often.")}''')
body += drill(3,"Place two tables on four slices","You get 4,000 visits and 600 patients. Try four designs, count what has to travel, and count how many blocks one month needs. Work without AI the first time.",[
 step("<strong>Guess first (2 min).</strong> Which column would you choose to place the visits: clinic, patient or day? Write down one reason."),
 fails(3),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (18 min).</strong> The first three are about the place of a row, the last two about the order.","★ The five functions","place(rows, style, column, slices)   KEY, EVEN or ALL\nbusiest(placed)                      largest slice / average\ntravel(visits, patients)             patient rows that are missing\nblocks(rows, column, size)           smallest and largest value\nto_read(ranges, first, last)         blocks you cannot skip"),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. Two designs have no travelling rows. What is the price of each?","★ What you should see",report(3)),
 step("<strong>Defend your design (3 min).</strong> Out loud: which design, why, and when would you change your mind? Then stop the timer.")],
 tip("One good answer.",'"I place both tables by patient, and I sort the visits by day. Then no row travels for this join, and the busiest slice has only 6% more than the average. For one month we read 1 block instead of 22. By clinic looks natural, but Mill Lane is so large that one slice does more than double the work. If patients stays small, a copy on every node is just as good. I would change my mind if most questions stop using the patient, or if one patient number gets very large."')
 +answer(3,"def place")
 +card("self","Stretch: a second question",10,"<p>The clinics ask a new question: all visits of one clinic, in ten years. Count the blocks for each of the three orders. Is there one order that is good for both questions? Then add 35% walk-in visits with the number P-0000, and look at your best design again.</p>"))
body += ending(3,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Give it only the two table definitions and ask for keys. Does it ask how the tables are used?","<strong>Choose one slow report at work.</strong> Which column does it filter, and which column does it join? Is the data stored that way?"],
 [(2,"Two large tables are often joined on the customer number. How do you place them?",["Both evenly","The larger one by day, the smaller one evenly","Both by customer number","Both as a copy on every node"],"Rows with the same customer number then live on the same slice, and nothing travels. Check that no single customer is huge. Copies of a large table cost a lot of space and time."),
  (0,"You load the same file into Redshift twice. The table has a PRIMARY KEY. What happens?",["Every row is there twice","The second load fails","The rows are replaced","Redshift ignores the second file"],"In Redshift, a primary key is only information for the planner. It is not checked. Remove double rows before you load, or replace the whole day."),
  (1,"The table is sorted by clinic and then by day. Which question gets the most help?",["All visits in December","Mill Lane in December","All visits of patient P-0117","The total of all fees"],"The first column of the sort key matters most. If you name the clinic and the day, Redshift can skip almost everything.")],
 [(1,"Amazon Redshift Database Developer Guide","Distribution styles, sort keys, EXPLAIN words, COPY, materialized views, result cache; read 2026-12-25"),(1,"AWS Certified Data Engineer - Associate exam guide","Tasks 2.1 and 2.4 in part: choosing a store, designing tables"),(0,"Spectrum, concurrency scaling, workload management, streaming ingestion, zero-ETL","Named, so that you know when to look. Not practised here"),(0,"The seconds in the exercise","Invented for teaching. Only the counts in the drill are calculated from data"),(1,"Brackenhall Clinics","Constructed example. The visits, patients and fees are invented")],
 [("KEY","Two large tables, one join column."),("ALL","Small tables that change slowly."),("Sort key","The column that you filter, usually a day."),("EXPLAIN","Look for BCAST and DIST_BOTH."),("Primary key","Not checked. Clean before you load."),("Saved report","Show when it was last refreshed.")],
 "Visits that arrive all day. The reports are ready before the coffee. Now reception wants a screen in the waiting room that changes while people walk in. A night job cannot do that.")
shell(3,'Reports before the <span class="accent">coffee is ready</span>',"One report, forty people, and a minute of waiting. This session shows how to choose where rows live in Amazon Redshift, and in which order, so that it reads less.",desc,CHIPS,"Place, sort, save",body,scripts=("labs.js",))
