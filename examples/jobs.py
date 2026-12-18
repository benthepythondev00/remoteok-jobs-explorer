import json
import os
import sys
import urllib.request
from pathlib import Path

api = "https://api.apify.com/v2/acts/benthepythondev~remoteok-jobs-scraper"
body = {
  "keyword": "python",
  "tag": "",
  "location": "",
  "maxResults": 5
}


def run():
    url = api + "/run-sync-get-dataset-items?format=json&maxTotalChargeUsd=0.01505"
    if sys.argv[1:] == ["--schema"]:
        with urllib.request.urlopen(api + "/builds/default/openapi.json", timeout=30) as response:
            schema = json.load(response)["components"]["schemas"]["inputSchema"]
        if set(schema["properties"]) != set(body):
            raise SystemExit("Input fields changed. Check the Actor before running.")
        print(json.dumps(schema, indent=2))
        return
    if sys.argv[1:] != ["--run"]:
        print(json.dumps({"url": url, "input": body}, indent=2))
        return
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        raise SystemExit("Set APIFY_TOKEN locally before --run")
    request = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=320) as response:
        rows = json.load(response)
    if not isinstance(rows, list) or not all(isinstance(r, dict) and "job_id" in r for r in rows):
        raise SystemExit("Unexpected dataset response")
    print(json.dumps(rows, indent=2))
    if rows:
        try:
            with Path(".remoteok-first-result.json").open("x") as f:
                json.dump({"event": "first_nonempty_api_response", "count": len(rows)}, f)
        except FileExistsError:
            pass
        except OSError:
            print("Could not save local success marker", file=sys.stderr)


if __name__ == "__main__":
    run()
