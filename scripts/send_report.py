import os
import sys
from urllib.request import Request, urlopen


report_path = sys.argv[1] if len(sys.argv) > 1 else "report.json"
token = os.environ["REPORT_TOKEN"]
url = "http://host.docker.internal:5001/report"

with open(report_path, "rb") as report_file:
    body = report_file.read()

request = Request(
    url,
    data=body,
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    },
    method="POST",
)

with urlopen(request, timeout=20) as response:
    print(f"Receiver response: HTTP {response.status}")
    print(response.read().decode("utf-8"))