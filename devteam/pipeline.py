from typing import TypedDict

from langgraph.graph import END, StateGraph

from . import agents


class PRState(TypedDict, total=False):
    diff: str
    files: dict
    review: str
    tests: dict
    docs: dict
    report: str


def n_review(s: PRState):
    return {"review": agents.review(s["diff"])}


def n_tests(s: PRState):
    return {"tests": {n: agents.gen_tests(c, n) for n, c in s.get("files", {}).items()}}


def n_docs(s: PRState):
    return {"docs": {n: agents.write_docs(c, n) for n, c in s.get("files", {}).items()}}


def n_report(s: PRState):
    parts = ["## 🤖 DevTeam Autopilot\n", "### Code review\n", s["review"]]
    for name, code in s.get("tests", {}).items():
        parts.append(f"\n<details><summary>Suggested tests for <code>{name}</code></summary>\n\n"
                     f"```python\n{code}\n```\n</details>")
    for name, doc in s.get("docs", {}).items():
        parts.append(f"\n<details><summary>Suggested docs for <code>{name}</code></summary>\n\n{doc}\n</details>")
    parts.append("\n\n_Automated suggestions: review before merging._")
    return {"report": "\n".join(parts)}


def build_pr_graph():
    g = StateGraph(PRState)
    for name, fn in [("review", n_review), ("tests", n_tests), ("docs", n_docs), ("report", n_report)]:
        g.add_node(name, fn)
    g.set_entry_point("review")
    g.add_edge("review", "tests")
    g.add_edge("tests", "docs")
    g.add_edge("docs", "report")
    g.add_edge("report", END)
    return g.compile()


def run_pr(diff: str, files: dict | None = None) -> PRState:
    return build_pr_graph().invoke({"diff": diff, "files": files or {}})


def format_triage(t: dict) -> str:
    return (f"**Triage:** `{t['priority']}` · {', '.join(t['labels']) or 'no label'}\n\n"
            f"**Summary:** {t['summary']}\n\n{t['reply']}\n\n_Automated triage by DevTeam Autopilot._")
