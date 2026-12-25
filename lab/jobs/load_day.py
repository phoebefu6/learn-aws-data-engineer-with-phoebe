"""Load one day: read the file from the waiting area, check it, and replace that day. For AWS Glue (Spark).

If the check fails, the job fails, and nothing is written. The rules are the ones from session 5.
"""
import argparse
import sys

COLUMNS = ["visit", "day", "patient", "clinic", "status", "fee"]
LEAST = 40


def problems(columns: list, rows: int, visits: int, days: list, day: str) -> list:
    """What is wrong with this file. `visits` is the number of different visit ids."""
    missing = [f"missing column: {c}" for c in COLUMNS if c not in columns]
    if missing:
        return missing
    found = [f"too few rows: {rows}"] if rows < LEAST else []
    found += [f"visits that are there twice: {rows - visits}"] if visits < rows else []
    return found + ([f"wrong day in the file: {days}"] if days != [day] else [])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--day", required=True)
    parser.add_argument("--file", required=True)
    args, _ = parser.parse_known_args(sys.argv[1:])

    from pyspark.sql import SparkSession
    spark = SparkSession.builder.getOrCreate()
    rows = spark.read.option("header", True).csv(f"s3://{args.bucket}/waiting/{args.file}")
    whole = all(c in rows.columns for c in COLUMNS)
    found = problems(rows.columns, rows.count(), rows.select("visit").distinct().count() if whole else 0,
                     sorted(r[0] for r in rows.select("day").distinct().collect()) if whole else [], args.day)
    if found:
        raise SystemExit("HELD " + args.file + ": " + ", ".join(found))
    # The folder of this day is replaced. Running it twice changes nothing.
    (rows.select("visit", "patient", "clinic", "status", rows["fee"].cast("int").alias("fee"))
         .coalesce(1).write.mode("overwrite").parquet(f"s3://{args.bucket}/visits/day={args.day}/"))
    print(f"LOADED {args.file} for {args.day}")


if __name__ == "__main__":
    main()
