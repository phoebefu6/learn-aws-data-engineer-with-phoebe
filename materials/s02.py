"""Session 2: how Spark shares out rows, one group that is too big, how to split it, which service to run it on."""
import runpy
from pagelib import *
D = runpy.run_path(str(ROOT/"starter/session-02/solution.py"))
V = D["read"]("visits.csv"); K = D["heavy"](V, 10)
B, G = D["share"](V, 10), D["share"](D["split"](V, K, 50), 10)
def bars(x, sizes, p):
    top = max(range(10), key=lambda i: sizes[i]); s = t = ""
    for i, n in enumerate(sizes):
        w = round(n/2455*300); s += f'<rect x="{x+34}" y="{70+i*21}" width="{w}" height="14" rx="4" fill="{C["warm"] if i == top else C["soft"]}"/>'
        t += T("ebS", x, 82+i*21, str(i+1)) + (T("ebH", x+42+w, 82+i*21, f"{n*D['MINUTES_PER_LINE']:.0f} min") if i == top else "")
    return s, t
b1, b2 = bars(30, B, "eb"), bars(480, G, "eb")
f1 = fig("ea", 290, "Workers first read files. Then every row is sent to the worker that owns its key. This is called a shuffle. One worker gets all visits of walk-in patients, and the others wait for it.",
 "every row travels to the worker that owns its patient number",
 "".join(R(30,60+i*62,170,42,C["soft"])+R(560,60+i*62,290,42,C["warm"] if i==1 else "#FFFFFF") for i in range(3))
 +"".join(A("ea",f"M204 {81+i*62} L555 {81+j*62}") for i in range(3) for j in range(3)),
 T("eaA",30,40,"READ")+T("eaA",330,40,"SHUFFLE")+T("eaA",560,40,"JOIN")+"".join(T("eaH",46,86+i*62,f"Worker {i+1}")+T("eaH",576,86+i*62,t) for i,t in enumerate(("P-0002, P-0117, ...","P-0000: all walk-in visits","P-0031, P-0248, ...")))
 +T("eaS",30,270,"The same number always goes to the same worker. Without this, the worker could not join or count."),7)
f2 = fig("eb", 330, f"Two bar charts with ten workers each, from the drill. Before the split, worker 6 needs {B[5]/10:.0f} minutes and most others about 30. After it, the busiest worker needs {max(G)/10:.0f} minutes.",
 "the same rows and the same ten workers, calculated from the drill's data", b1[0]+b2[0], b1[1]+b2[1]
 +T("ebA",30,48,"BEFORE: THE JOB ENDS WITH WORKER 6")+T("ebA",480,48,"AFTER: THE TWO HEAVY GROUPS ARE SPLIT")+T("ebS",30,312,"One bar is one worker. You pay for all ten until the longest bar ends."),5)
SQL = '''SELECT patient, count(*) AS n
FROM visits
GROUP BY patient
ORDER BY n DESC
LIMIT 20'''
PY = '''from pyspark.sql import functions as F
heavy, pieces = ["P-0000", "P-0001"], 50

visits = visits.withColumn("piece",
    F.when(F.col("patient").isin(heavy), (F.rand(seed=1) * pieces).cast("int"))
     .otherwise(F.lit(0)))
numbers = spark.range(pieces).select(F.col("id").cast("int").alias("piece"))
patients = (patients.filter(F.col("patient").isin(heavy)).crossJoin(numbers)
    .unionByName(patients.filter(~F.col("patient").isin(heavy)).withColumn("piece", F.lit(0))))

joined = visits.join(patients, ["patient", "piece"], "left")'''
desc = "Session 2 of 6. Why a Spark job waits for one worker, how to find the group that is too big, how to split it without changing the report, and where to run the job. Ends with a 25-minute Python drill."
body = intro("The visits are in S3. Every night, a job joins 60 million visits with the patients and builds the reports. It takes four hours. Somebody doubled the number of workers. The bill doubled too, and the job became 18 minutes faster.",
 "A job that takes about one hour instead of four, a much smaller bill, and proof that the report is the same.")
body += part(1,"how Spark shares out work","The same key, the same worker",5,f'''<p class="lede">Spark cuts a job into tasks and gives them to many workers. To join or to count, all rows with the same key must meet in one place. So Spark sends them there. This step is called a <strong>shuffle</strong>.</p>
{f1}
<p>Reception gives every walk-in visit the patient number P-0000. That is 35% of all visits, with one key, so they all go to one worker. This is called <strong>data skew</strong>.</p>
<p><strong>Try it.</strong> The reports must be ready in less than one hour. What do you change first?</p>
<div class="lp-box" id="skew-lab"></div>
{card("live","Find it in two minutes",2,"<p>In the Spark screen of the Glue console, open the slowest stage. Look at the table with the smallest, middle and largest task. If the largest task is many times longer than the middle one, a group is too big. If all tasks are slow, you have a different problem.</p><p>Then ask the data which group it is:</p><div class='prompt-box good'><span class='label'>★ The twenty largest groups</span>"+esc(SQL)+"</div>"," open")}''')
body += part(2,"splitting a heavy group","Cut the big group into pieces",5,f'''<p class="lede">Give the heavy key a second part: P-0000 becomes P-0000#0, P-0000#1, and so on. Now the pieces go to different workers. This is called <strong>salting</strong>.</p>
{f2}
{card("live","Do not forget the other side",2,"<p>The visits now look for patient P-0000#7. There is only P-0000 in the patients table, so nothing matches. Copy that one patient row, once for each piece.</p><p>In a left join, you get no error if you forget it. The area is simply empty. In the drill, 2,820 of 6,000 lines lose their area this way.</p>"," open")}
{card("live","Try the easy ways first",2,tbl(("Situation","Do this"),[("The key means nothing, like &quot;unknown&quot;","Do not join these rows. Take them out, and add them again at the end"),("The other table is small","Send a copy to every worker (broadcast join). Then no visit has to travel. By default, Spark does this by itself below 10 MB"),("A join of two large tables","Let Spark split the heavy part. This is on by default in Glue 4.0 and later"),("Spark does not do it, or the heavy step is not a join","Split it yourself")])+"<p>Spark calls this adaptive query execution. By default it splits a part only if it is larger than 256 MB, and more than five times the middle size. It does this for sort-merge joins. For other steps, look at the Spark screen.</p>")}
{card("self","The same split in PySpark",3,"<div class='prompt-box good'><span class='label'>★ Heavy keys only</span>"+esc(PY)+"</div><p>Splitting changes sums that you calculate for each patient: you get one sum for each piece. Add the pieces together in a second step. This works for sums and counts. It does not work for an average or a middle value, so keep the sum and the count, and divide at the end.</p><p>"+lk("learn-google-data-cloud-with-phoebe","Google Data Cloud")+" shows the case with a small table.</p>")}''')
body += part(3,"files, workers and services","Where to run it",5,f'''<p class="lede">When the work is shared fairly, the number of workers matters again. Now you can choose: twice the workers, half the time, nearly the same price.</p>
{card("live","Small files cost time too",1,"<p>A million tiny files have to be listed and opened, one by one. In AWS Glue, <code>groupFiles</code> reads many of them together. Better: write larger files. Files of 128 MB to 1 GB are a common goal. Then a reader opens fewer files, and it can still work in parallel.</p>"," open")}
{card("live","Glue or EMR Serverless?",2,tbl(("Question","AWS Glue","Amazon EMR Serverless"),[("What is it?","Spark jobs, with a data catalog, crawlers and quality rules","Spark and Hive jobs, with more choice of versions and settings"),("You pay for","DPU hours. One DPU is 4 vCPU and 16 GB","vCPU and memory, each by the hour"),("Good when","A small team wants jobs and nothing to look after","You already have Spark jobs, or you need full control of the settings"),("Example price","$0.44 for one DPU hour","About $0.30 for 4 vCPU and 16 GB for one hour")])+"<p>Prices for US East, read in December 2026. The cheaper hour is not always the cheaper job. Run your job on both, once, and compare the bills.</p>")}
{card("self","When nobody waits for the job",1,"<p>Glue has a cheaper kind of run, called Flex: $0.29 instead of $0.44. It may start later, and it can lose workers while it runs. Good for tests and weekly jobs. Not good for reports that must be ready at seven.</p>")}
{real("Why did it get slower this month?","The walk-in group grows with every new clinic. Write the size of the largest group in your log each night. Then you see it before the job is late.")}''')
body += drill(2,"Find the heavy group and split it","6,000 lines stand for 60 million visits. Find out who blocks the job, split that group, and prove that the report is still the same. Work without AI the first time.",[
 step("<strong>Guess first (2 min).</strong> Open <code>starter/session-02/visits.csv</code>. Which patient number do you see again and again? How long would the job take with 40 workers instead of 10? Write down your guess."),
 fails(2),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (18 min).</strong> Start with <code>share</code> and <code>clock</code>, and you can see the problem. Then repair it.","★ The five functions","share(rows, workers)             rows for each worker\nclock(sizes)                     minutes and dollars\nheavy(rows, workers)             keys above one fair share\nsplit(visits, keys, pieces)      P-0000#0, P-0000#1, ...\ncopies(patients, keys, pieces)   the same pieces on the other side"),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. Compare your guess with the third line of the table.","★ What you should see",report(2)),
 step("<strong>Tell the manager (3 min).</strong> Out loud, in under a minute: why did more workers not help, and what did you do? Do not say &quot;shuffle&quot; or &quot;salt&quot;. Then stop the timer.")],
 tip("One good answer.",'"The job was slow because one worker did a third of the work, and the others waited. All walk-in patients share one number, so they always landed on the same worker. More workers just meant more waiting. I cut that group into pieces. The job now takes about 70 minutes instead of four hours, and costs about 5 dollars a night instead of 18. The numbers in the report are exactly the same. I compared them for every area."')
 +tip("Why 50 pieces for 10 workers?","With only 10 pieces, chance puts several of them on the same worker. The table shows it: 126 minutes. Many small pieces even out better. But do not take 10,000: the patient row is copied for each one.")
 +answer(2,"def share")
 +card("self","Stretch: sums for each patient",10,"<p>The manager wants the total fees for each patient. After the split, P-0000 has 50 totals. Write <code>add_up(rows)</code>, which first adds up each piece, and then puts the pieces together. Then try the average fee for each patient. Which two numbers do you have to keep for each piece?</p>"))
body += ending(2,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Show it the first line of the report, and ask how to make the job faster. Does it say &quot;more workers&quot;?","<strong>Look at one table at work.</strong> Count the rows for each customer or product. Is there an &quot;unknown&quot; with far too many?"],
 [(1,"One task of a stage takes 40 minutes. The other 199 take 20 seconds. What do you do first?",["Double the workers","Find out which key that task has","Give each worker more memory","Run the job again"],"The work cannot be shared, because it belongs to one key. First find the key. Then decide whether to take it out, copy the other side, or split it."),
  (3,"You split the heavy key of the visits into 50 pieces. The job is fast, and a third of the visits have no area. Why?",["50 pieces are too many","The visits were counted twice","Spark lost some rows","The patient row was not copied for each piece"],"The visits now look for P-0000#7, and only P-0000 exists. A left join gives no error. It leaves the area empty."),
  (0,"The patients table has 4 MB, and the visits have 500 GB. What is the simplest repair for the heavy key?",["Send a copy of the patients to every worker","Split the heavy key","Sort both tables","Use larger workers"],"With a broadcast join, the visits stay where they are. So it does not matter how many of them have the same patient.")],
 [(1,"AWS Prescriptive Guidance: tuning AWS Glue for Apache Spark","Finding skew, shuffles, broadcast joins, small files; read 2026-12-25"),(1,"Apache Spark: SQL performance tuning","Default values: 200 shuffle parts, 10 MB, 256 MB and five times the middle size"),(1,"AWS Glue and EMR Serverless price pages","US East examples. Check your Region"),(0,"File sizes","128 MB to 1 GB is common advice, not a limit from AWS. Splitting by hand is general Spark practice"),(1,"Brackenhall Clinics","Constructed example. The time for each row is invented, so your job will have other minutes")],
 [("One long bar","Find the key before you add workers."),("Same key, same worker","That is how a shuffle works."),("Unknown key","Take it out, and add it at the end."),("Small table","Copy it to every worker."),("Split both sides","Pieces on one side, copies on the other."),("Prove it","Same totals before and after.")],
 "Reports before the coffee is ready. The night job is fast now. But when the manager opens the report at eight, it takes a minute, because the warehouse reads ten years to show one month. Next, you decide where each row should live.")
shell(2,'One worker does <span class="accent">all the work</span>',"More workers, a larger bill, and the job is still slow. This session shows how to find the group that blocks a Spark job, and how to split it without changing the result.",desc,CHIPS,"Share, split, choose",body,scripts=("labs.js",))
