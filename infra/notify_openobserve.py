import os
import sys
import requests
from datetime import datetime, timezone

raw_url = os.environ.get("OPENOBSERVE_URL", "").strip().rstrip("/")
if raw_url and not raw_url.startswith(("http://", "https://")):
    raw_url = f"http://{raw_url}"

user = os.environ.get("OPENOBSERVE_USER", "admin@openobserve.local").strip()
password = os.environ.get("OPENOBSERVE_PASS", "Complexpass#123").strip()
status = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PIPELINE_STATUS", "UNKNOWN")

payload = [{
    "pipeline": "github-actions",
    "status": status,
    "commit_sha": os.environ.get("GITHUB_SHA", "local")[:7],
    "branch": os.environ.get("GITHUB_REF_NAME", "main"),
    "workflow": os.environ.get("GITHUB_WORKFLOW", "CI/CD Pipeline"),
    "timestamp": datetime.now(timezone.utc).isoformat()
}]

endpoint = f"{raw_url}/api/default/cicd_pipeline/_json"
print(f"Enviando reporte {status} a {endpoint}...")
r = requests.post(endpoint, auth=(user, password), json=payload, timeout=15)
print(f"Respuesta OpenObserve: {r.status_code} - {r.text}")
r.raise_for_status()
