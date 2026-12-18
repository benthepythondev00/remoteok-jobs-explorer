#!/bin/sh
set -eu
: "${APIFY_TOKEN:?Set APIFY_TOKEN locally before running this paid request}"
curl --fail-with-body --silent --show-error --max-time 320 \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  'https://api.apify.com/v2/acts/benthepythondev~remoteok-jobs-scraper/run-sync-get-dataset-items?format=json&maxTotalChargeUsd=0.01505' \
  --data-binary @- <<'REMOTEOK_JSON'
{
  "keyword": "python",
  "tag": "",
  "location": "",
  "maxResults": 5
}
REMOTEOK_JSON
