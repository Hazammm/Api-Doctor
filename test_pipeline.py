"""Quick integration test — create a scan and poll for results."""
import httpx
import time
import sys

BASE = "http://localhost:8000/api"

# Create a scan
print("Creating scan...")
r = httpx.post(f"{BASE}/scans", json={"repo_url": "https://github.com/psf/requests"}, timeout=10)
scan = r.json()
scan_id = scan["id"]
print(f"  Scan ID: {scan_id}")
print(f"  Status:  {scan['status']}")

# Poll for completion
print("\nWaiting for pipeline to complete...")
for i in range(30):
    time.sleep(2)
    r = httpx.get(f"{BASE}/scans/{scan_id}", timeout=10)
    s = r.json()
    status = s["status"]
    stage = s.get("current_stage", "")
    print(f"  [{i*2:3d}s] status={status}  stage={stage}  deps={s['total_deps']}  breaking={s['total_breaking']}  locations={s['total_locations']}")
    if status in ("complete", "error"):
        break

# Print final results
print(f"\n{'='*60}")
print(f"FINAL: status={s['status']}")
if s.get("error_message"):
    print(f"ERROR: {s['error_message']}")
print(f"  Dependencies:  {s['total_deps']}")
print(f"  Breaking:      {s['total_breaking']}")
print(f"  Locations:     {s['total_locations']}")
print(f"  Duration:      {s.get('duration_seconds', 'N/A')}s")

# Print logs
print(f"\nPipeline Logs:")
r = httpx.get(f"{BASE}/scans/{scan_id}/logs", timeout=10)
logs = r.json()
for log in logs:
    print(f"  [{log['stage']:20s}] {log['message']}")

print("\nDone!")
