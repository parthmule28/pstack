---
name: no-comments
description: Review or remove redundant comments with Comment Sicko. Keep unverified external constraints intact and report them under REVIEW.
disable-model-invocation: true
---

# No comments

## Scope

Use the caller's files or diff. Otherwise inspect changed lines since the merge base with the target branch, including working-tree changes. Record pre-existing edits. A review stays read-only. A request to remove comments authorizes comment edits only.

## Steps

1. Give the registered `comment-sicko` agent the scope and permitted actions. If delegation is unavailable or out of scope, apply [the same rubric](../../agents/comment-sicko.md) directly and disclose that the pass was local.
2. Inspect the report and diff. Check every claimed external constraint against the relevant documentation or source. Restore any unverified deletion and preserve the original wording under `REVIEW` until someone verifies it. Never delete an unresolved claim because the run is unattended or a refactor was declined.
3. Reject scope escapes, protected deletions, application edits by the reviewer and `MUST KILL` findings without evidence of a present problem. Undo only rejected reviewer edits, preserving user work. If a rerun would help, retry once with the error named. Keep valid findings and leave any remaining disputes open.
4. Fix accepted application issues only when the developer delegated those changes. Check the root cause, use the smallest in-scope fix and rerun relevant tests, lint and type checks. For a confirmed constraint, suggest a test or type when useful. Keep the comment if it still explains something the check cannot express.
5. Report actual changes, checks, open findings and `REVIEW` comments with the rule each claims. Keep report-only work free of edits.
