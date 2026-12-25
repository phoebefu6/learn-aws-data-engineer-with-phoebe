"""The night report: join visits with patients, and count visits and fees for each area. For AWS Glue (Spark).

--plan plain   one worker gets all walk-in visits
--plan spark   the same query, but Spark may split a part that is too big
--plan split   the walk-in visits are cut into 50 pieces, as in session 2

The rows are made inside Spark, so there is nothing to upload. 60% of the visits are walk-ins, more than in the drill,
so that you can see the effect on a very small cluster. All of it is invented.
"""
import argparse
import sys
import time

PIECES = 50


def queries(plan: str, patients: int) -> dict:
    """The SQL for one plan. `numbers` is a table with one column, id, from 0 up to the number of visits."""
    visits = f"""SELECT id, CASE WHEN id % 10 < 6 THEN 'P-0' ELSE concat('P-', CAST((id * 7919) % {patients} + 1 AS string)) END AS patient,
        20 + (id % 4) * 15 AS fee FROM numbers"""
    people = f"""SELECT concat('P-', CAST(id + 1 AS string)) AS patient, concat('Area ', CAST(CAST(floor(id / 10) AS int) % 5 + 1 AS string)) AS area
        FROM numbers WHERE id < {patients} UNION ALL SELECT 'P-0' AS patient, 'no address' AS area"""
    if plan == "split":
        visits = f"SELECT *, CASE WHEN patient = 'P-0' THEN CAST(floor(id / 10) AS int) % {PIECES} ELSE 0 END AS piece FROM ({visits}) AS v"
        people = f"""SELECT *, 0 AS piece FROM ({people}) AS p WHERE patient <> 'P-0'
            UNION ALL SELECT 'P-0' AS patient, 'no address' AS area, CAST(id AS int) AS piece FROM numbers WHERE id < {PIECES}"""
    keys = "v.patient = p.patient" + (" AND v.piece = p.piece" if plan == "split" else "")
    return {"visits": visits, "patients": people,
            "report": f"SELECT p.area AS area, count(*) AS visits, sum(v.fee) AS fees FROM visits v LEFT JOIN patients p ON {keys} GROUP BY p.area ORDER BY area"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--plan", choices=["plain", "spark", "split"], default="plain")
    parser.add_argument("--rows", type=int, default=200_000_000)
    args, _ = parser.parse_known_args(sys.argv[1:])  # Glue adds arguments of its own

    from pyspark.sql import SparkSession
    spark = SparkSession.builder.getOrCreate()
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)  # as if the patients were too many to copy to every worker
    spark.conf.set("spark.sql.adaptive.autoBroadcastJoinThreshold", -1)
    spark.conf.set("spark.sql.adaptive.skewJoin.enabled", str(args.plan == "spark").lower())

    # Spark normally packs small parts together. Here all 200 stay apart, so that the long one is easy to see.
    spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "false")

    spark.range(args.rows).createOrReplaceTempView("numbers")
    sql = queries(args.plan, args.rows // 100)
    for name in ("visits", "patients"):
        spark.sql(sql[name]).createOrReplaceTempView(name)
    start = time.time()
    spark.sql(sql["report"]).coalesce(1).write.mode("overwrite").parquet(f"s3://{args.bucket}/reports/plan={args.plan}/")
    print(f"NIGHT REPORT plan={args.plan} rows={args.rows} seconds={time.time() - start:.0f}")


if __name__ == "__main__":
    main()
