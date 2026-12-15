import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


source = Path(sys.argv[1] if len(sys.argv) > 1 else "test-results.json")
data = json.loads(source.read_text(encoding="utf-8"))

tests = []
for item in data.get("tests", []):
    outcomes = [
        (item.get(section) or {}).get("outcome")
        for section in ("setup", "call", "teardown")
    ]

    if "failed" in outcomes or item.get("outcome") == "failed":
        outcome = "failed"
    elif "skipped" in outcomes or item.get("outcome") == "skipped":
        outcome = "skipped"
    else:
        outcome = "passed"

    tests.append({
        "name": item.get("nodeid", "unnamed test"),
        "outcome": outcome,
    })

passed = sum(test["outcome"] == "passed" for test in tests)
failed = sum(test["outcome"] == "failed" for test in tests)
skipped = sum(test["outcome"] == "skipped" for test in tests)

try:
    repository = subprocess.check_output(
        ["git", "config", "--get", "remote.origin.url"],
        text=True,
    ).strip()
except Exception:
    repository = os.environ.get("GIT_URL", "unknown")

report = {
    "repository": repository,
    "branch": os.environ.get("GIT_BRANCH", "unknown"),
    "commit_sha": os.environ.get("GIT_COMMIT", "unknown"),
    "pipeline_run_id": os.environ.get("BUILD_TAG", "local-run"),
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "tests": tests,
    "total": len(tests),
    "passed": passed,
    "failed": failed,
    "skipped": skipped,
    "status": "SUCCESS" if tests and failed == 0 else "FAILURE",
}

Path("report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))