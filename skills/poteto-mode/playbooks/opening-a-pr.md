### Opening a PR

Use this during implementation. Stop at the requested stage: local edit, commit, push or pull request. Respect repository conventions and any checkpoints the developer requested.

1. **Define one outcome.** Inspect branch, base and local changes. Keep unrelated work out. Start independent changes from the target branch. Stack a PR only when it needs an unmerged parent; name that dependency and use its branch as the base.
2. **Choose reviewable steps.** Each commit should explain one change and work without later commits. For example, characterize existing behavior, change an internal representation, then add the new behavior with its tests. Collapse steps that only work together.
3. **Check each step.** Stage only the intended paths or hunks. Read `git diff --cached`, run `git diff --cached --check` and verify the staged state. If other edits can affect a check, test a clean snapshot of the index in isolation. Keep user edits intact. Resolve failures before advancing.
4. **Explain intent.** Name the behavior in the commit subject. Use the body for the reason, constraint or rejected alternative a reviewer cannot infer. Review `git log --reverse <base>..HEAD` and the complete diff. Recheck changed commits after any local rearrangement. Preserve published history.
5. **Review the result.** Investigate correctness, edge cases and regressions on the real surface. Use [contextual reading](../../contextual-reading/SKILL.md) for an unresolved design choice a review uncovers. Report concrete defects regardless of whether a reading is useful. An independent review is optional.
6. **Publish when authorized.** Use the repository's PR tool, normally `gh pr create`. Give the reason, review order, evidence and remaining risks. Link the existing issue or design record. Check the actual base and head. Leave merging to the developer.
