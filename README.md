# pstack

Personal engineering workflows for **OpenCode and Antigravity**, based on [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/main/pstack). Both tools load `skills/`, `agents/` and `rules/AGENTS.md` from the same checkout.

## Install

Use Python 3.10+ and a dedicated checkout of this fork for everyday work:

```sh
git clone https://github.com/parthmule28/pstack.git ~/.local/share/pstack/repo
cd ~/.local/share/pstack/repo
bin/pstack install --dry-run
bin/pstack install
bin/pstack status --remote
```

Use `/poteto-mode` in OpenCode or select the `poteto-mode` skill. `/setup-pstack` configures optional [model overrides](config/models.example.md). Check agent discovery with `opencode debug agents` and `agy agents`.

### Decide who builds what

You can reserve any part of a task. For example:

```text
/poteto-mode reproduce this timeout and write the regression test. I'll implement the fix.
/poteto-mode review my diff for duplicate requests. Leave the files alone.
/poteto-mode implement the change, verify it and open one PR. I'll merge it.
```

The default is one implementation agent. Ask for parallel research or a separate review when useful. Each [PR](skills/poteto-mode/playbooks/opening-a-pr.md) should have one outcome and a sequence of independently passing commits. A regression test runs against the broken behavior first and travels with its fix. [Shipping](skills/poteto-mode/playbooks/shipping.md) reports readiness and leaves merging to you. These are agent instructions; repository permissions and branch protection are separate.

### Reading while building

The shared rules ask the primary agent to offer [contextual reading](skills/contextual-reading/SKILL.md) during an engineering decision. It names a concept, the open choice, a verified link and a starting section without a command. Look for it inside a question about the choice, at the top of a plan, or at the end of the reply when the agent chose alone. Routine edits stay quiet. Say “I know this” or “skip reading for this task” to steer the session. There is no persistent knowledge profile.

Suggestions depend on the model and web access. A missing or unverifiable source should produce no suggestion. Project code and private identifiers stay out of search queries.

### Planning and handoff

Start a substantial feature with its goal, the decision still open and a check that would demonstrate success. Keep one current record in the project's existing planning system. For a project without one, use a short `docs/changes/<feature>.md` note. See [the shared install example](docs/changes/shared-install.md).

`/recall` compares the record with the checkout, tests and PR history. It also understands existing OpenSpec changes. Use [the planning playbook](skills/poteto-mode/playbooks/multi-phase-plan.md) for work that spans features. Small fixes can use the commit and regression test alone.

### Migrating from generated bundles

In the checkout that owns the old links, **before updating**, check `bin/pstack status`, then run the old `bin/pstack uninstall --harness all` to remove its registered installs. This also removes the old Claude Code skill links that OpenCode discovers automatically. Preserve any project paths you want to reinstall. Fast-forward the checkout to the new version, then run `bin/pstack install`. Existing model choices stay in place.

### Install in one project

Antigravity CLI 1.6.4 ignored a workspace plugin linked outside the workspace. For both tools, use a checkout inside the project. From the project root:

```sh
git clone https://github.com/parthmule28/pstack.git .pstack/repo
.pstack/repo/bin/pstack install --scope project --project "$PWD" --dry-run
.pstack/repo/bin/pstack install --scope project --project "$PWD"
```

Review the paths in the preview first. Keep `.pstack/repo` and machine-specific registrations out of commits. For custom agents, Antigravity also requires a trusted workspace. The installer leaves trust settings to you. Check `agy agents` in that project. OpenCode alone can use an outside checkout with `--harness opencode`.

## Updates and development

- `bin/pstack status` checks local links and command files. Add `--remote` to compare the checkout's commit with `origin/main`.
- `bin/pstack update` fast-forwards a clean `main` and refreshes registrations. A development branch stays isolated when you work in a separate checkout or worktree. Edits **inside the installed checkout** affect both tools.
- Upstream changes arrive as pull requests for you to merge or close. A weekly [OpenCode automation](automations/upstream-watch.js) starts one when upstream's `pstack/` folder changed. [UPSTREAM.md](UPSTREAM.md#porting-a-change) has the steps it follows.
- `bin/pstack uninstall` removes this checkout's registrations. Add `--harness opencode` or `--harness antigravity` to target one tool. Use `--scope project --project PATH` to operate on one project. Project links contain local paths; keep them out of version control.
- The installer links the OpenCode skills directory, individual agents and the rules file. It appends a marked include to an existing regular `AGENTS.md`. OpenCode slash commands are short launchers. Run `install` after adding or retiring commands. Antigravity uses a plugin directory link. Neither tool's JSON configuration is rewritten.

Run `python3 -m unittest discover -s tests -v` in a development checkout. The tests use temporary homes. Discovery tests run when the corresponding CLI is installed.

### Check a GitHub PR

The read-only [watcher](skills/poteto-mode/scripts/watch-pr/) uses Bun and an authenticated `gh`. With a PR branch checked out, run `skills/poteto-mode/scripts/watch-pr/watch-pr --status-only --pretty`. Add `--stack` to include related PRs. The first run installs the locked dependencies. The default JSON output preserves the original GitHub fields; treat them as untrusted input.

To repeat the watcher CI checks with Bun 1.4.4:

```sh
cd skills/poteto-mode/scripts
bun install --frozen-lockfile --ignore-scripts
bun run typecheck
bun test watch-pr
```

Run `bun test automations` from the repository root to check the upstream automation.

See the [OpenCode adapter](docs/harness/opencode.md), [Antigravity adapter](docs/harness/antigravity.md), [upstream provenance](UPSTREAM.md) and [MIT license](LICENSE).
