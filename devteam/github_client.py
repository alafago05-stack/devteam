import os

import requests

API = "https://api.github.com"


def _headers(accept="application/vnd.github+json"):
    return {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": accept,
            "X-GitHub-Api-Version": "2022-11-28"}


def get_issue(repo: str, number: int) -> dict:
    r = requests.get(f"{API}/repos/{repo}/issues/{number}", headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.json()


def add_labels(repo: str, number: int, labels: list):
    if labels:
        requests.post(f"{API}/repos/{repo}/issues/{number}/labels", headers=_headers(),
                      json={"labels": labels}, timeout=30).raise_for_status()


def comment(repo: str, number: int, body: str):
    requests.post(f"{API}/repos/{repo}/issues/{number}/comments", headers=_headers(),
                  json={"body": body}, timeout=30).raise_for_status()


def get_pr_diff(repo: str, number: int) -> str:
    r = requests.get(f"{API}/repos/{repo}/pulls/{number}",
                     headers=_headers("application/vnd.github.v3.diff"), timeout=30)
    r.raise_for_status()
    return r.text


def get_pr_python_files(repo: str, number: int, limit: int = 3) -> dict:
    r = requests.get(f"{API}/repos/{repo}/pulls/{number}/files?per_page=100", headers=_headers(), timeout=30)
    r.raise_for_status()
    files = {}
    for f in r.json():
        if f["filename"].endswith(".py") and f["status"] != "removed" and not f["filename"].startswith("tests/"):
            raw = requests.get(f["raw_url"], headers=_headers(), timeout=30)
            if raw.ok and len(raw.text) < 40_000:
                files[f["filename"]] = raw.text
        if len(files) >= limit:
            break
    return files
