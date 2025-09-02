import requests
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from ..config import Settings

BASE = "https://api.github.com"

class GitHubRateLimit(Exception):
    pass

def _headers() -> Dict[str, str]:
    h = {"Accept": "application/vnd.github+json"}
    if Settings.GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {Settings.GITHUB_TOKEN}"
    return h

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, max=60),
    retry=retry_if_exception_type(GitHubRateLimit),
)
def get_repo(repo_full_name: str) -> Dict[str, Any]:
    r = requests.get(f"{BASE}/repos/{repo_full_name}", headers=_headers(), timeout=30)
    if r.status_code == 403 and "rate limit" in r.text.lower():
        raise GitHubRateLimit("GitHub rate limit hit; set GITHUB_TOKEN in .env")
    r.raise_for_status()
    return r.json()

def extract_repo_metrics(repo_full_name: str) -> Dict[str, Any]:
    d = get_repo(repo_full_name)
    return {
        "repo_full_name": d.get("full_name"),
        "stargazers_count": d.get("stargazers_count"),
        "forks_count": d.get("forks_count"),
        "open_issues_count": d.get("open_issues_count"),
        "subscribers_count": d.get("subscribers_count"),
        "default_branch": d.get("default_branch"),
        "license": d.get("license"),
        "language": d.get("language"),
        "topics": d.get("topics") or [],
        "pushed_at": d.get("pushed_at"),
        "created_at": d.get("created_at"),
        "updated_at": d.get("updated_at"),
        "raw": d,
    }
