# 🤖 DevTeam Autopilot

**AI agents that triage your issues, review your pull requests and suggest tests and docs, as a GitHub Action.**

- **Issue arrives** → classified, prioritised (P0-P3), labelled, friendly first reply.
- **PR opened** → code review (bugs, security, edge cases) + suggested pytest tests + docs for changed Python files, posted as one comment.

## Architecture
```mermaid
flowchart LR
  I[New issue] --> T[Triage agent] --> L[Labels + reply]
  P[Pull request] --> R[Review agent] --> U[Test agent] --> D[Docs agent] --> C[PR comment]
```

## Security by design
Issue and PR text is **untrusted** (prompt injection is real). Model output never drives actions directly:
- user content is wrapped in tags and the model is told to treat it as data;
- labels are filtered against an **allowlist**, priority against a fixed set;
- agents can only comment and label, never push, merge or close;
- CLI is dry-run by default (`--post` to act).

## Try it locally (no GitHub, no key)
```bash
pip install -r requirements.txt
python -m devteam local --diff docs/sample.diff
```

## Use on a repo
```bash
export GITHUB_TOKEN=... LLM_PROVIDER=anthropic ANTHROPIC_API_KEY=...
python -m devteam triage --repo owner/name --issue 12            # preview
python -m devteam pr --repo owner/name --pr 5 --post             # comment on the PR
```
GitHub Action: see `.github/workflows/devteam.yml` (replace `YOUR_USER`, add `ANTHROPIC_API_KEY` as a repo secret).

## Tests
`pytest` (covers the label allowlist and untrusted-data handling)

## Roadmap
Inline line-level review comments · more languages for test generation · cost cap per run

## License
MIT
