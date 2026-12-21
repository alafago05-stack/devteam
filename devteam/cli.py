import argparse
import pathlib

from dotenv import load_dotenv

load_dotenv()
from . import github_client as gh  # noqa: E402
from .agents import triage  # noqa: E402
from .pipeline import format_triage, run_pr  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(prog="devteam", description="AI agents for your GitHub repo")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("triage", help="triage an issue")
    t.add_argument("--repo", required=True); t.add_argument("--issue", type=int, required=True)
    t.add_argument("--post", action="store_true", help="really label + comment (default: print only)")
    r = sub.add_parser("pr", help="review a pull request")
    r.add_argument("--repo", required=True); r.add_argument("--pr", type=int, required=True)
    r.add_argument("--post", action="store_true")
    l = sub.add_parser("local", help="review a local diff file, no GitHub needed")
    l.add_argument("--diff", required=True); l.add_argument("--file", action="append", default=[])
    a = p.parse_args(argv)

    if a.cmd == "triage":
        issue = gh.get_issue(a.repo, a.issue)
        res = triage(issue["title"], issue.get("body") or "")
        text = format_triage(res)
        print(text)
        if a.post:
            gh.add_labels(a.repo, a.issue, res["labels"])
            gh.comment(a.repo, a.issue, text)
    elif a.cmd == "pr":
        res = run_pr(gh.get_pr_diff(a.repo, a.pr), gh.get_pr_python_files(a.repo, a.pr))
        print(res["report"])
        if a.post:
            gh.comment(a.repo, a.pr, res["report"])
    else:
        files = {f: pathlib.Path(f).read_text() for f in a.file}
        print(run_pr(pathlib.Path(a.diff).read_text(), files)["report"])


if __name__ == "__main__":
    main()
