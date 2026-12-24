### Worktree and simulator cleanup

1. Snapshot and audit. Record `df -h /`, then run `scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]` (principle-build-the-lever). Without `-b` it checks `MERGED` against `origin/HEAD`, so pass `-b origin/<branch>` when PRs target another branch. It reads paths from `git worktree list`, never hand-typed, and reports size, age, merge state, uncommitted files, PR state and the newest OpenCode or Antigravity session that used each worktree in the last 4 days. The session scan can be slow, so background it.
2. The bucket is advice, not permission. Get the set the developer still wants from them and cross-check every candidate. Their list wins over a `safe` bucket.
3. Resolve `verify-recent-chat`. `LAST_CHAT` names the session. Check whether it is finished and what it still needs the worktree for. `unknown` means the session lookup failed, so ask about every worktree.
4. Pause on anything that removal would destroy.
   - `hold-wip` and `hold-untracked`: the files exist only there. Show the diff or the file names and get a decision. Untracked files can be research or logs worth keeping.
   - `hold-commits`: no branch or remote contains the detached commit. Offer a branch for it.
   - `hold-locked`: someone asked Git to keep it.
   - `hold-unreadable`: Git cannot inspect it, usually because the repository or worktree moved. Offer `git worktree repair <path>`, then audit again.
   - Removal also deletes ignored files without asking. List them with `git -C <path> status --short --ignored` and ask about any that a build can't recreate, such as `.env`.
5. Remove the confirmed set with `git worktree remove <path>`. Leave out `--force` so Git rechecks for changes at that moment. If it refuses, stop and report why. `--force` and `rm -rf` need the developer's approval for that path. Branches survive. Confirm with `df -h /` and re-list.
6. Simulators and other reclaimers. On macOS, simulators are usually the next-biggest win. `xcrun simctl --set testing delete all` (XCTestDevices clones), `xcrun simctl delete unavailable`, and `xcrun simctl runtime list` then `runtime delete <id>` for old runtimes. More when needed: Xcode `DerivedData` and `iOS DeviceSupport`, package caches (pnpm, uv, brew, yarn). Clear only caches the developer has agreed to lose.

This is the one playbook that deletes the developer's files with no code review to catch a slip, so the gates above are the review.

**Reply:** `df -h /` before and after with space reclaimed, the worktrees removed, and a one-line reason for each held back (in use by which session, or what would be lost).
