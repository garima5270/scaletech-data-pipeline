import requests
from typing import Dict, Any

BASE = "https://pypi.org/pypi"

def get_project(pkg: str) -> Dict[str, Any]:
    r = requests.get(f"{BASE}/{pkg}/json", timeout=30)
    r.raise_for_status()
    return r.json()

def extract_project_metrics(pkg: str) -> Dict[str, Any]:
    data = get_project(pkg)
    info = data.get("info", {})
    releases = data.get("releases", {})
    latest_version = info.get("version")
    files = releases.get(latest_version) or []
    latest_upload = max(
        (f.get("upload_time_iso_8601") for f in files if f.get("upload_time_iso_8601")),
        default=None,
    )
    return {
        "package_name": info.get("name"),
        "version": latest_version,
        "release_count": len(releases),
        "latest_release_at": latest_upload,
        "raw": data,
    }
