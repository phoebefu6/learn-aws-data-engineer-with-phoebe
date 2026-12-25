#!/bin/bash
# Start a Glue job, wait for it, and print how it ended.   bash run.sh brackenhall-night-report --plan split
set -euo pipefail
job=$1; shift
args='{'; while [ $# -gt 1 ]; do args="$args\"$1\":\"$2\","; shift 2; done; args="${args%,}}"
run=$(aws glue start-job-run --job-name "$job" --arguments "$args" --query JobRunId --output text)
echo "started $run"
while true; do
  state=$(aws glue get-job-run --job-name "$job" --run-id "$run" --query JobRun.JobRunState --output text)
  case $state in SUCCEEDED|FAILED|STOPPED|TIMEOUT|ERROR|EXPIRED) break ;; esac
  sleep 10
done
aws glue get-job-run --job-name "$job" --run-id "$run" \
  --query 'JobRun.{state:JobRunState,seconds:ExecutionTime,workers:NumberOfWorkers,message:ErrorMessage}' --output table
