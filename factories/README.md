# Factories

In Agent Crew, **Toolkit → Workflows → Import Open Factory**, enter `comobytes/agent-crew-workflows/factories/<name>`, then start a task with the workflow of the same name.

| Factory | What it does | Asks you |
| --- | --- | --- |
| `bug-fix` | reproduce → fix → verify → review | only if it cannot reproduce the bug |
| `security-review` | scope → audit → challenge → report, no code changes | nothing |
| [`agent-crew-plugin`](agent-crew-plugin/README.md) | builds an Agent Crew plugin | to approve the spec |
