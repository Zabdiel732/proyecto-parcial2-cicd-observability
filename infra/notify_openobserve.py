import os
import sys
import time
import requests

O2_URL = os.getenv("OPENOBSERVE_URL", "").strip() # Ej: http://<IP_EC2>:5080
O2_USER = os.getenv("OPENOBSERVE_USER", "admin@openobserve.local")
O2_PASS = os.getenv("OPENOBSERVE_PASS", "Complexpass#123")

status = sys.argv[1] if len(sys.argv) > 1 else "UNKNOWN"
stage = sys.argv[2] if len(sys.argv) > 2 else "TEST_SUITE"

if O2_URL:
    payload = [{
        "event_type": "CICD_EXECUTION",
        "stage": stage,
        "status": status,
        "commit_sha": os.getenv("GITHUB_SHA", "local"),
        "branch": os.getenv("GITHUB_REF_NAME", "main"),
        "actor": os.getenv("GITHUB_ACTOR", "jesus-qa"),
        "repository": os.getenv("GITHUB_REPOSITORY", "proyecto-parcial2"),
        "total_tests": 620,
        "timestamp": int(time.time() * 1_000_000)
    }]
    r = requests.post(
        f"{O2_URL}/api/default/cicd_pipeline/_json",
        json=payload,
        auth=(O2_USER, O2_PASS),
        timeout=10
    )
    print(f"[OpenObserve] Evento {stage}={status} enviado. HTTP {r.status_code}")