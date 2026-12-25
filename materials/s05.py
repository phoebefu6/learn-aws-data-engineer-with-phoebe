"""Session 5: stop a bad file before the report, try again only when that helps, run a day twice, Step Functions or Airflow."""
from pagelib import *
f1 = fig("ha", 300, "A file arrives and waits in a waiting area. A check looks at it. A good file goes into the visits table and then the report. A bad file stays in the waiting area, and a person gets a message. The report keeps showing yesterday.",
 "the check stands before the table, not behind it",
 R(30,100,160,60,C["soft"])+R(250,100,150,60,"#FFFFFF",True)+R(460,100,140,60,C["w50"])+R(670,60,180,56,C["warm"])+R(670,170,180,56,"#FFFFFF")
 +A("ha","M194 130 L245 130")+A("ha","M404 130 L455 130")+A("ha","M604 122 L665 92")+A("ha","M530 164 L530 198 L665 198")+A("ha","M500 164 C480 226 360 226 332 166",True),
 T("haH",46,126,"File from a clinic")+T("haS",46,146,"&quot;fee&quot; is now &quot;amount&quot;")+T("haH",266,126,"Waiting area")+T("haS",266,146,"nobody reads here")+T("haH",476,126,"Check")+T("haS",476,146,"columns, rows, ids")
 +T("haH",686,86,"Table and report")+T("haS",686,104,"only good files")+T("haH",686,196,"Message to a person")+T("haS",686,214,"which file, what is wrong")
 +T("haA",612,82,"GOOD")+T("haA",546,186,"BAD")+T("haS",30,272,"A bad file stays outside. The report shows yesterday, and says so."),21)
f2 = fig("hb", 250, "On the left, running Friday twice adds the rows again, so Friday has 154 visits. On the right, running Friday twice replaces the day, so it still has 77 visits.",
 "from the drill: 22 January was loaded twice by mistake",
 "".join(R(x+i*82,130,72,56,C["soft"]) for x in (30,470) for i in range(4))+R(30+4*82,130,72,56,C["warm"])+R(30+4*82,66,72,56,C["warm"])+R(470+4*82,130,72,56,C["warm"])+A("hb","M834 70 L834 124"),
 T("hbA",30,44,"ADD THE ROWS")+T("hbA",470,44,"REPLACE THE DAY")+"".join(T("hbS",x+14+i*82,162,f"Jan {18+i}") for x in (30,470) for i in range(5))+T("hbS",372,98,"Jan 22")+T("hbS",758,90,"second run")
 +T("hbS",30,222,"154 visits on 22 January, and double income")+T("hbS",470,222,"77 visits, however often you run it"),17)
RULES = '''Rules = [
  ColumnExists "fee",
  IsComplete "visit",
  IsUnique "visit",
  ColumnValues "status" in ["booked", "came", "missed"],
  RowCount > 40
]'''
FLOW = '''"Load one day": {
  "Type": "Task",
  "Resource": "arn:aws:states:::glue:startJobRun.sync",
  "Parameters": {"JobName": "load-day", "Arguments": {"--day.$": "$.day"}},
  "Retry": [{"ErrorEquals": ["Glue.ConcurrentRunsExceededException"],
             "IntervalSeconds": 60, "MaxAttempts": 3, "BackoffRate": 2}],
  "Catch": [{"ErrorEquals": ["States.ALL"], "Next": "Tell a person"}],
  "Next": "Refresh the report"
}'''
desc = "Session 5 of 6. Stop a file with a renamed column before it reaches the report, try again only when that helps, make a job safe to run twice, and choose between Step Functions and Airflow. Ends with a 25-minute Python drill."
body = intro("On Wednesday morning, the report says that the four clinics earned nothing on 20 January. Every job was green. The clinics' program had an update, and the column &quot;fee&quot; is now called &quot;amount&quot;. The job did not find a fee, so it wrote 0.",
 "A night job that you do not have to watch: bad files wait outside, short faults repair themselves, and running it twice does no harm.")
body += part(1,"checks before the table","A green job can be wrong",5,f'''<p class="lede">A job is green if the program did not crash. That says nothing about the data. So check the data, and do it <strong>before</strong> anybody can see it.</p>
{f1}
{card("live","Five checks that find most problems",2,tbl(("Check","It finds"),[("Are all agreed columns there?","A renamed or missing column"),("Is the number of rows near the usual number?","Half a file, or an empty one"),("Is each id there, and only once?","Double rows"),("Are all values on the list?","A new status that nobody told you about"),("Is the newest row from today?","Yesterday's file, sent again")])+"<p>Keep it short. Twenty checks that ring every day are soon ignored.</p>"," open")}
{card("live","The same in AWS Glue Data Quality",2,"<div class='prompt-box good'><span class='label'>★ Rules in Glue's own language</span>"+esc(RULES)+"</div><p>In a Glue job, choose what happens when a rule fails. The option you want is &quot;Fail job without loading to target data&quot;. The other one, &quot;Fail job after loading data to target&quot;, tells you when it is too late.</p><p>Rules can also look back: <code>RowCount &gt; avg(last(5)) * 0.5</code> compares with the last five runs.</p>")}
{card("self","What a crawler does with a renamed column",1,"<p>A Glue crawler looks at new files and can change the table in the catalog by itself. After a rename, your table may have both columns, one of them empty. For tables that reports use, let the crawler only write a log, or do without one. Change the table on purpose, together with the people who read it.</p>")}''')
body += part(2,"trying again, and running twice","Some faults go away",5,f'''<p class="lede">Every night, something small goes wrong. If a service was busy, try again. If a password is wrong, trying again only costs time.</p>
<p><strong>Try it.</strong> Four nights, four problems. Which settings let you sleep?</p>
<div class="lp-box" id="night-lab"></div>
{card("live","Wait longer each time",1,"<p>If a service is busy, do not ask again at once, and not all together. Wait one minute, then two, then four. Step Functions does this with <code>IntervalSeconds</code> and <code>BackoffRate</code>. Set <code>JitterStrategy</code> to <code>FULL</code>, so that many jobs do not come back at the same second.</p>"," open")}
{f2}
{card("live","Safe to run twice",2,"<p>Somebody will run the job twice: you, a retry, or a colleague who wants to be sure. So a run must not <strong>add</strong> a day. It must <strong>replace</strong> it.</p>"+tbl(("Where","How"),[("Files in S3, one folder for each day","Replace the folder. In Spark, set <code>partitionOverwriteMode</code> to <code>dynamic</code>. The default, static, can remove the other days too"),("Iceberg table","<code>MERGE</code> by visit, or replace the day"),("Redshift","Delete the day and load it again, in one transaction")])+"<p>Give the day to the job as a value. A job that always uses &quot;today&quot; cannot repair last Tuesday.</p>")}''')
body += part(3,"who starts what","Step Functions or Airflow",5,f'''<p class="lede">Load, check, refresh, tell somebody. Something has to start these steps in the right order. This is called <strong>orchestration</strong>.</p>
{card("live","Three ways on AWS",2,tbl(("","Step Functions","Amazon MWAA (Airflow)","Glue workflows"),[("You write","A plan in JSON, or draw it","Python","Triggers between Glue jobs"),("Good when","Your steps are AWS services","Your team knows Airflow, or needs its many connectors","There are only Glue jobs and crawlers"),("You pay","For each step: $0.025 for 1,000","For the environment, every hour, also when nothing runs","Nothing extra")])+"<p>For one night job with six steps, Step Functions costs less than one cent a month. The first 4,000 steps each month are free. A small Airflow environment is $0.49 an hour, about $350 a month, before anything runs. There is also a serverless kind of MWAA, which is paid for each task.</p><p>US East, read in December 2026.</p>"," open")}
{card("live","Start again in the middle",1,"<p>Step 5 of 6 failed. With <strong>redrive</strong>, Step Functions starts again at the step that failed, for up to 14 days. This works for standard workflows. It is only safe if each step can run twice.</p>")}
{card("self","One step in Step Functions",2,"<div class='prompt-box good'><span class='label'>★ Start a Glue job, and wait for it</span>"+esc(FLOW)+"</div><p>The word <code>.sync</code> means: wait until the job has finished. Without it, the next step starts at once, while the job is still running. This example was not deployed.</p>")}
{card("self","Go deeper",1,"<p>"+lk("learn-data-orchestration-with-phoebe","Data Orchestration")+" is about Airflow and its relatives. "+lk("learn-medallion-lake-aws-with-phoebe","Medallion Lake on AWS")+" has more on Glue quality rules. "+lk("learn-data-observability-with-phoebe","Data Observability")+" watches many tables at once.</p>")}
{real("Who may change the file?","Write down the columns, the time and the person to call, and agree on it with the clinic. This is a data contract. It does not stop mistakes, but on the next Wednesday you know whom to call.")}''')
body += drill(5,"A night job that you do not have to watch","Five days, eight runs. One file has a renamed column, one is only a third of the day, one night the service is busy, and one day is loaded twice. Work without AI the first time.",[
 step("<strong>Look before you code (3 min).</strong> Open <code>starter/session-05/nights.csv</code>. Then compare the first lines of <code>files/jan-19.csv</code> and <code>files/jan-20.csv</code>. What would a report show for 20 January?"),
 fails(5),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (17 min).</strong> Do <code>night</code> last. It only puts the others together. A wrong file is not a crash: return the old table and a message.","★ The five functions","check(rows, usual)                 a list of problems, or []\nreplace_day(table, day, rows)      safe to run twice\nretry(task, tries)                 only if it was busy\nnight(table, day, fetch, usual)    fetch, check, replace\nusual_rows(table)                  the average day"),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. In the middle column, 20 January has the right income. Why is it still wrong?","★ What you should see",report(5)),
 step("<strong>Write to the clinic (3 min).</strong> Three sentences: what you found in the file, what the report shows until it is repaired, and what you need from them. Then stop the timer.")],
 tip("One good message.",'"Good morning. In your file of 20 January, the column \'fee\' is now called \'amount\'. We did not load it, so the report still shows 19 January, and says so. Could you send the file again with the old name today, and tell us before the next change?"')
 +tip("Why not just accept both names?","You could, and sometimes you should. But today it is a new name, and tomorrow it is a new meaning, such as a fee without tax. Ask first. Then change the check on purpose.")
 +answer(5,"def check")
 +card("self","Stretch: the slow change",10,"<p>Each day, 5% fewer rows arrive. No day is below half of the usual number, because the usual number falls too. After a month, most of the rows are gone. Write a check that finds this. What do you compare with?</p>"))
body += ending(5,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Ask for a job that loads <code>jan-20.csv</code> into a table. Does it stop at the renamed column, or does it write 0?","<strong>Ask about one job at work:</strong> what happens if somebody runs it twice today?"],
 [(1,"A column was renamed. All jobs are green, and the report shows 0. What was missing?",["More memory","A check before the data reaches the report","A second try","A faster crawler"],"The program did not crash, so the job was green. Only a look at the data can find this, and it has to happen before anybody sees the report."),
  (2,"Which fault should your job try again by itself?",["A column is missing","The password is wrong","The service answers &quot;too many requests&quot;","The file has twice as many rows as usual"],"A busy service is free again after a short time. The others stay wrong until a person does something."),
  (0,"In Step Functions, the report starts while the Glue job is still running. What do you check first?",["Whether the step uses startJobRun.sync","The number of workers","Whether the workflow is an express workflow","The size of the files"],"Without .sync, Step Functions only starts the job and goes on. With .sync, it waits for the end. Express workflows do not support .sync at all.")],
 [(1,"AWS Glue Data Quality and its rule language","Rules, looking back at earlier runs, what happens after a failure; read 2026-12-25"),(1,"AWS Step Functions Developer Guide and price page","Standard and express, trying again, redrive, waiting for Glue"),(1,"Amazon MWAA price page and questions","Hourly price, the serverless kind, and AWS's own advice on when to choose it"),(1,"Apache Spark configuration","partitionOverwriteMode: static is the default"),(0,"Glue workflows and data contracts","Named, not practised here"),(1,"Brackenhall Clinics","Constructed example. The files and faults are invented")],
 [("Green is not right","Check the data, not only the job."),("Check first","Then load. Bad files wait outside."),("Try again","Only if the fault can go away."),("Replace the day","Never just add rows."),(".sync","Wait until the job has finished."),("Tell a person","Which file, what is wrong, what you need.")],
 "Who may see it, then build it. The data is complete, fast and checked. Now the health office wants some of it. Reception and finance do too. And a patient asks who has looked at her record.")
shell(5,'Stop the <span class="accent">bad load</span>',"Every job was green, and the report said 0. This session shows how to keep a bad file outside, how to try again without harm, and what should start your jobs.",desc,CHIPS,"Check, repeat, start",body,scripts=("labs.js",))
