#!/bin/bash
# Ask Athena one question and print the answer.   bash ask.sh "SELECT count(*) FROM visits"
set -euo pipefail
id=$(aws athena start-query-execution --work-group brackenhall-night --query-execution-context Database=brackenhall_night \
  --query-string "$1" --query QueryExecutionId --output text)
while true; do
  state=$(aws athena get-query-execution --query-execution-id "$id" --query QueryExecution.Status.State --output text)
  case $state in SUCCEEDED|FAILED|CANCELLED) break ;; esac
  sleep 1
done
if [ "$state" = SUCCEEDED ]; then
  aws athena get-query-results --query-execution-id "$id" --query 'ResultSet.Rows[].join(`"  "`, Data[].VarCharValue)' --output text | tr '\t' '\n'
else
  aws athena get-query-execution --query-execution-id "$id" --query QueryExecution.Status.StateChangeReason --output text; exit 1
fi
