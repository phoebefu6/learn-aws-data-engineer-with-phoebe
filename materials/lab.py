"""The AWS lab guide. Uses the session page frame, with the session parts taken out."""
import re
import pagelib
from pagelib import *
code = lambda label, c: f'<div class="prompt-box good"><span class="label">★ {label}</span>{esc(c)}</div>'
f1 = fig("la", 330, "Two Glue jobs. The night report makes 200 million invented visits and writes a report for each plan. The load job reads a file from the waiting area, checks it and writes one day. Athena reads both results.",
 "two jobs, one bucket, and Athena to look at the results",
 R(30,76,140,60)+R(30,196,140,60)+R(240,76,170,60,C["warm"])+R(240,196,170,60,C["soft"])+R(470,76,150,60)+R(470,196,150,60)+R(700,136,150,60,C["soft"])
 +A("la","M174 106 L235 106")+A("la","M174 226 L235 226")+A("la","M414 106 L465 106")+A("la","M414 226 L465 226")+A("la","M624 112 L695 152")+A("la","M624 220 L695 180"),
 T("laH",46,102,"You")+T("laS",46,122,"choose a plan")+T("laH",46,222,"Waiting area")+T("laS",46,242,"files of the clinics")+T("laH",256,102,"Night report")+T("laS",256,122,"Spark, 3 workers")+T("laH",256,222,"Load one day")+T("laS",256,242,"checks, then replaces")
 +T("laH",486,102,"Reports")+T("laS",486,122,"one for each plan")+T("laH",486,222,"Visits")+T("laS",486,242,"one folder a day")+T("laH",716,162,"Athena")+T("laS",716,182,"compares, corrects")+T("laS",30,312,"The bad file stays in the waiting area. No arrow leads from there to Athena."),31)
SIGNIN = "aws --version\naws login\naws sts get-caller-identity"
DEPLOY = 'export AWS_DEFAULT_REGION=us-east-1\naws cloudformation deploy --stack-name brackenhall-night \\\n  --template-file template.yaml --capabilities CAPABILITY_IAM'
FILL = "BUCKET=$(aws cloudformation describe-stacks --stack-name brackenhall-night \\\n  --query 'Stacks[0].Outputs[0].OutputValue' --output text)\necho $BUCKET\naws s3 cp jobs/ s3://$BUCKET/jobs/ --recursive\naws s3 cp files/ s3://$BUCKET/waiting/ --recursive"
COMPARE = '''bash ask.sh "SELECT area,
  max(CASE plan WHEN 'plain' THEN fees END) AS plain,
  max(CASE plan WHEN 'spark' THEN fees END) AS spark,
  max(CASE plan WHEN 'split' THEN fees END) AS split
FROM reports GROUP BY area ORDER BY area"'''
DAYS = 'bash ask.sh "SELECT day, count(*) AS visits, sum(fee) AS fees FROM visits GROUP BY day ORDER BY day"'
LIVE = '''bash ask.sh "CREATE TABLE visits_live
WITH (table_type = 'ICEBERG', is_external = false, format = 'PARQUET',
      location = 's3://$BUCKET/live/')
AS SELECT * FROM visits"'''
FIX = '''bash ask.sh "UPDATE visits_live SET status = 'came' WHERE visit = 'V-8136'"
bash ask.sh "SELECT * FROM visits_live WHERE visit = 'V-8136'"'''
load = lambda day, f: f"bash run.sh brackenhall-load-day --day 2027-01-{day} --file {f}"
desc = "Start a slow Spark job on your own AWS account, find the long bar, repair it, and stop a file with a renamed column. About 90 minutes and about one dollar."
body = intro("In the drills, you imitated Spark in plain Python. Here you start a real Spark job that is slow for the same reason. You find the one long bar on the screen of AWS Glue, repair it, and check that the report is the same. Then you try to break the table with a bad file.",
 "Two times and two prices that you measured yourself, for a story that you can tell in an interview.")
body += sec("prepare","Before the lab","Prepare your account","",f'''<p class="lede">If you did the lab in {lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}, use the same account. If not, do its section "Prepare your account" first. Plan about 90 minutes. This guide has not been timed yet.</p>
<div class="callout tip"><p><strong>Which AWS sign-up do you have?</strong> This lab uses the region <code>us-east-1</code>. AWS now has two ways to sign up, and the simple one, &quot;Sign up for AWS (new)&quot;, does not offer this region. For a new account, choose <a href="https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html">Sign up for AWS (advanced) ↗</a>. If you already have the simple one, you can <a href="https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html">activate the advanced features ↗</a>. But this needs the Paid plan, and it removes your spend limit, so set a budget alert first. Or write the name of your own region in the commands, in place of <code>us-east-1</code>. Nobody has tested that yet.</p></div>
{card("live","1. What it costs",2,tbl(("Part","Price","This lab"),[("Glue, night report","$0.44 for one DPU hour, 3 DPU","About 11 cents for a run of 5 minutes"),("Glue, load one day","The same price, 2 DPU, at least 1 minute","About 2 to 5 cents for each run"),("Athena","$5 for 1 TB, at least 10 MB for each query","Far below one cent"),("S3","Paid for each request and each GB","Small files, and they are deleted after 7 days")])+"<p>Together about $1, if you do not repeat the runs too often. Prices for US East (N. Virginia), read in December 2026. A run stops by itself after 20 minutes. Check that your budget alert is still there.</p>"," open")}
{card("live","2. May your account use Glue?",1,"<p>AWS offers a Free plan and a Paid plan. AWS lists the Glue catalog for both. I found no clear answer for Glue <strong>jobs</strong> on the Free plan. If step 1 or 2 says that you are not allowed to use Glue, that is probably the reason. On the Paid plan, everything above your credits is charged to you, so decide with care.</p>")}
{card("live","3. Your tools",1,"<p>You need the AWS CLI, version 2.32 or later. Use your own user, not root.</p>"+code("In the lab folder: check, and sign in",SIGNIN))}''').replace("I found no clear answer","There is no clear answer on its pages")
body += sec("deploy","Step 1","Put it on AWS","",'<p class="lede">One file, <code>lab/template.yaml</code>, describes everything. Read it before you deploy it.</p>'+f1+'<div class="steps">'
 +step("<strong>Find three things in the file.</strong> How many workers does each job get? What may the jobs read? What stops a run that never ends?")
 +step("<strong>Deploy it.</strong>","★ In the lab folder",DEPLOY)
 +step("<strong>Copy the two programs and the three files.</strong> If you open a new window later, run the <code>export</code> line and the <code>BUCKET=</code> command again.","★ Fill the bucket",FILL)+'</div>')
body += sec("slow","Step 2","The slow run","",'<p class="lede">The job makes 200 million invented visits. 60% of them are walk-ins with the number P-0. That is more than in the drill, so that you can see the effect with only two workers.</p><div class="steps">'
 +step("<strong>Guess first.</strong> Two workers do the work, and each can do four tasks at once. If one task has 60% of the rows, how many of the eight places are busy at the end?")
 +step("<strong>Start it, and wait.</strong> Write down the seconds.","★ As it is","bash run.sh brackenhall-night-report --plan plain")
 +step("<strong>Find the long bar.</strong> In the Glue console, open the job, then the run, then the Spark UI. Choose the slowest stage, and open the event timeline. Take a picture of it. In the table with the task times, compare the middle value with the largest one. In a test on one Mac, the middle was 0.2 seconds and the longest was about 38. Your times will be different, but the picture should be the same.")
 +step("<strong>Let Spark try.</strong> In this run, Spark may split a part that is too big. Look at the timeline again. The long bar should still be there.","★ Let Spark try","bash run.sh brackenhall-night-report --plan spark")+'</div>'+tip("Why does Spark leave it alone?","By default, Spark only splits a part that is larger than 256 MB. It looks at the size after compression. The walk-in rows are almost all the same, so 120 million of them need only about 37 MB. For Spark this is a small part, but it is still 120 million rows of work. So look at the time of a task and its number of rows, not only at its size."))
body += sec("repair","Step 3","The repair","",'<p class="lede">Now with 50 pieces, as in session 2.</p><div class="steps">'
 +step("<strong>Read the query first.</strong> Open <code>jobs/night_report.py</code>, and find both sides of the split: the pieces of the visits, and the copies of the patient.")
 +step("<strong>Run it, and look at the timeline.</strong> The long bar should be gone. On the same Mac, the longest task went from about 38 seconds to 2 or 3, and the job from 54 seconds to 35.","★ Split","bash run.sh brackenhall-night-report --plan split")
 +step("<strong>Compare the reports.</strong> The three columns must be the same in every line. If not, the repair is wrong, however fast it is.","★ Same report?",COMPARE)
 +step("<strong>Calculate the prices.</strong> Seconds / 3600 x 3 workers x $0.44. Write both numbers next to your pictures.")
 +'</div>'+tip("Compare the right times.","The whole run also contains the start of the machines and the making of the rows. The program prints its own seconds for the join and the report. You find them in the output log of the run. Use both numbers, and say which is which. The whole run gets shorter by less than the long bar does, because making the rows takes the same time as before."))
body += sec("break","Step 4","Break it on purpose","",'<p class="lede">One good file, one with a renamed column. The job takes a file from the waiting area, checks it, and replaces that day.</p><div class="steps">'
 +step("<strong>Load a good day.</strong> Then ask Athena. You should see 88 visits on 19 January.","★ A good file",load(19,"jan-19.csv")+"\n"+DAYS)
 +step("<strong>Load the file with &quot;amount&quot;.</strong> The run should end as <code>FAILED</code>, with a message that names the column. Ask Athena again. Nothing should have changed.","★ A bad file",load(20,"jan-20.csv")+"\n"+DAYS)
 +step("<strong>Load the repaired file. Then load it again.</strong> You should see 91 visits and 4,010 in fees on 20 January, also after the second time.","★ The repaired file, twice",load(20,"jan-20-again.csv")+"\n"+load(20,"jan-20-again.csv")+"\n"+DAYS)+'</div>')
body += sec("correct","Step 5","Correct one record","",'<p class="lede">Patient P-0017 calls. The table says that they missed their visit V-8136, but they were there.</p><div class="steps">'
 +step("<strong>Try to change it.</strong> This should fail, because the table is only a folder of files.","★ Not possible here","bash ask.sh \"UPDATE visits SET status = 'came' WHERE visit = 'V-8136'\"")
 +step("<strong>Make an Iceberg table.</strong> It keeps a list of its files, so it can change single rows.","★ A table that can change",LIVE)
 +step("<strong>Correct the record, and look at it.</strong>","★ One row",FIX)
 +step("<strong>Is the old value really gone?</strong> Look at the versions of the table. The first one still has &quot;missed&quot;. If a patient asks you to delete their data, what else do you have to do?","★ The versions","bash ask.sh 'SELECT committed_at, operation FROM \"visits_live$snapshots\"'")+'</div>')
body += sec("remove","Step 6","Remove everything","",'<p class="lede">This deletes all practice data, and it cannot be undone. Check the name of the bucket before you run the line that deletes.</p><div class="steps">'
 +step("<strong>Remove the extra table, and empty the bucket.</strong>","★ The name first",'bash ask.sh "DROP TABLE visits_live"\necho $BUCKET\naws s3 rm s3://$BUCKET --recursive')
 +step("<strong>Delete the stack, and wait.</strong>","★ The rest","aws cloudformation delete-stack --stack-name brackenhall-night\naws cloudformation wait stack-delete-complete --stack-name brackenhall-night")
 +step("<strong>Remove the logs.</strong> Glue makes these two groups, and the stack does not know them. If you use Glue for other work too, leave this step out: the groups are shared by all jobs.","★ Only if Glue has no other jobs here","aws logs delete-log-group --log-group-name /aws-glue/jobs/output\naws logs delete-log-group --log-group-name /aws-glue/jobs/error")
 +step("<strong>Check that it is gone.</strong> AWS should answer that the stack does not exist. Look at Billing again tomorrow, because costs appear with a delay.","★ Check","aws cloudformation describe-stacks --stack-name brackenhall-night")
 +'</div>'+card("live","Write it down for an interview",10,"<ol><li>What was slow, and which number showed you why?</li><li>What did you try first, and what happened?</li><li>What was the time and the price before and after?</li><li>How did you prove that the report did not change?</li></ol><p>Say that the data was invented. The times are real.</p>"))
body += sec("official","Sources covered","What this lab uses, and where it came from","",'<div class="covered">'+"".join(cov(*s) for s in [
 (1,"AWS Glue Developer Guide","Versions, workers, Spark UI, job arguments, logs; read 2026-12-25"),
 (1,"Athena User Guide","Iceberg tables, changing rows, the limit for each query; read 2026-12-25"),
 (1,"AWS price pages for Glue and Athena","US East, read 2026-12-25. The price of an S3 request was not checked"),
 (1,"The queries and checks in the lab folder","Tested in DuckDB and in Spark: the same report with and without the split. The template passed AWS's template checker"),
 (0,"The Spark jobs and the times","Both jobs were run with Spark 3.5.6 on one Mac, on 2026-12-25. They have not been run in AWS Glue yet, so the times and prices there are for you to measure"),
 (1,"Brackenhall Clinics","Constructed example. Never use real patient data")])+'</div>')
body += '<div class="callout next"><span class="nx-pill">Next</span><p>You have done the whole course. Tell the story of the slow job to a friend, in two minutes, with both numbers. Then go back to the <a href="../index.html">course home</a> and repeat the drill that you liked least.</p></div>'
def frame(page, h1, sub, body, chips, label, time, back, scripts=()):
    """A page outside the six sessions, in the same frame."""
    pagelib.PAGES.append(page)
    shell(7, h1, sub, body[0], chips, "x", body[1], scripts=scripts)
    pagelib.PAGES.pop()
    p = ROOT/"courses"/page[0]; h = p.read_text()
    for a, b in [("Session 7 · ", ""), ("Session 7 of 6", label), ('<span class="chip time">45 min</span>', f'<span class="chip time">{time}</span>'), (f'<a href="{LAB[0]}">Next: {LAB[1]} →</a>', back)]:
        assert a in h, a
        h = h.replace(a, b)
    h, k = re.subn(r'<div class="agenda">.*?</div>\n', "", h, count=1, flags=re.S); assert k
    p.write_text(h.replace(f'<script src="../assets/timer.js{V}"></script>\n', ""))
if __name__ in ("__main__", "<run_path>"):
    frame(LAB, 'AWS lab: <span class="accent">find the slow worker</span>', "A real Spark job, one long bar, and a file with a renamed column. Find it, repair it, prove it, and remove everything.", (desc, body), LEVEL+'<span class="chip audience">Needs your own AWS account</span><span class="chip audience">About $1</span>', "AWS lab", "About 90 min", '<a href="../index.html">Course home →</a>')
