# AWS Data Engineer: course map

Exam: DEA-C01 (guide version 1.2, read 2026-12-25). Outline approved 2026-12-25: Glue and Athena lab, no Redshift in the lab, 60-minute live build in session 6.
Case: Brackenhall Clinics, constructed. Ten years of visits move to AWS while the clinics stay open.

| Session | Exam areas | Status |
|---|---|---|
| 1 Move it while they work | 1, 2 | Built |
| 2 One worker does all the work | 1, 3 | Built |
| 3 Reports before the coffee is ready | 2, 3 | Built |
| 4 Visits that arrive all day | 1, 2 | Built |
| 5 Stop the bad load | 1, 3 | Built |
| 6 Who may see it, then build it | 4, 3 | Built |
| AWS lab, after session 6 | 1, 3 | Built |

## Session 1 notes
- Drill data from `make_visits.py`: 1,198 copied, 457 changes, 497 lines (40 twice, 36 late), 1,279 visits in the evening. In arrival order 33 visits are wrong while every clinic count matches. Sorting by time gives the same 33.
- `AR_H_CHANGE_SEQ`: DMS user guide, transformation rule expressions. Unordered by default, and duplicates: DMS user guide, S3 as a target.
- The SQL MERGE was run on the drill files in DuckDB 1.5.3 and gave 0 differences. Not run in Athena.
- Exercise: 120 visits, one a minute from 01:00, changes every 3 minutes. Only reading the log with a short stop gives no errors and 10 closed minutes.
- Not covered: DMS task settings, replication instance size, full LOB mode in depth.

## Sessions 2 to 6 and the lab (built 2026-12-25)
- Data and `drill.py` for sessions 2 to 6: `make_drills.py`. Page exercises: `assets/labs.js` (pure `run`, tested in node).
- 2: P-0000 has 2,100 of 6,000 lines, P-0001 has 720. 246 min and $18.00 become 71 min and $5.19 with 50 pieces.
- 2: the PySpark example was run on the drill files with Spark 3.5.6: same report before and after the split.
- 3: distribution and blocks imitated with crc32 on four slices. DDL and materialized view not run in Redshift.
- 4: shard choice is Kinesis's real MD5 rule. The stream itself is an imitation with tiny limits.
- 5: Glue rules and Step Functions JSON not deployed.
- 6: least group size 5 is an example, not a legal limit.
- Lab: cfn-lint clean; SQL and checks tested in DuckDB with 2 million rows; run.sh and ask.sh tested with a stand-in for the AWS CLI.
  Both jobs run with Spark 3.5.6 (the Glue 5.1 version) and Java 17 on one Mac, four places, 2026-12-25. 200 million rows: longest task
  36 to 38 s before the split and 2 to 3 s after (two runs each). Join and report: 54 s, then 35 s, in the final version. Spark's own skew repair does nothing at its default limits, because the walk-in part is 37 MB compressed;
  with skewedPartitionThresholdInBytes and advisoryPartitionSizeInBytes at 1 MB it does split (tested with 60 million rows).
  NOT run: Glue, Athena, the timings there. Glue jobs on AWS's Free plan: no clear answer found.
- Re-verify prices and service status before delivery.
