---
name: recall
description: Plan a substantial feature or resume project work across OpenCode and Antigravity. Recover the intent, decisions, implementation evidence and next step from the current repository. Use for /recall, catch-up and handoff requests.
---

# Project context

Start with the named feature and this workspace. A catch-up or planning-only request is read-only.

## Find the record

1. Follow repository instructions. Check `git status --short --branch`, recent history for the affected paths and the current diff. Check linked issues and PRs when available. Use scoped history the developer supplied or explicitly requested. Keep unrelated projects and private chats out of the search.
2. Use the established source of truth. In an OpenSpec project, read the relevant `openspec/specs/` entry and matching `openspec/changes/<change>/` proposal, design, tasks and spec deltas. Look in `archive/` for historical decisions. With the CLI available, use `openspec list` to check task progress and `openspec validate <change> --strict` for structure. Completed planning artifacts alone say nothing about implementation.
3. Otherwise use the project's issue, design note or `docs/changes/<feature>.md`. Read only relevant records. Trace earlier choices to the commit or discussion that introduced them. Label inferences. Prefer current tests and code for observed behavior, and record any conflict with intended behavior.

## Plan and maintain one record

Agree on the outcome and a check. Point out unresolved choices while the developer can still influence them. Let the developer own any steps they reserve. Split separate outcomes into separate PRs. Use the existing tracker for future ideas.

For substantial work with no established record, propose this short note. Write it only when the task authorizes project edits. A routine fix can live entirely in a test and commit.

```markdown
# Feature
Goal: observable outcome and scope boundary.
Decision: chosen approach, tradeoff and reason. Mark unresolved choices explicitly.
Proof: check, observed result and links to code or PRs.
Next: remaining work or rollout check.
```

Update the same record at a decision or handoff. In OpenSpec projects update the corresponding artifact instead. Keep durable rationale in the project's existing decision records when it applies beyond this feature. Keep reading preferences, chat logs, credentials and machine-specific paths out of project history.

## Resume

Report the goal, confirmed decisions, verified work and the next unresolved step with file or PR references. Distinguish local changes, open PRs and merged work. Mark evidence gaps explicitly. Resume implementation only if requested.
