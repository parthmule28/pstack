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

### Reading while building

The shared rules ask the primary agent to offer [contextual reading](skills/contextual-reading/SKILL.md) during an engineering decision. It can surface a concept, the open choice, a verified link and a starting section without a command. Routine edits stay quiet. Say “I know this” or “skip reading for this task” to steer the session. There is no persistent knowledge profile.

Suggestions depend on the model and web access. A missing or unverifiable source should produce no suggestion. Project code and private identifiers stay out of search queries.

### Planning and handoff

Start a substantial feature with its goal, the decision still open and a check that would demonstrate success. Keep one current record in the project's existing planning system. For a project without one, use a short `docs/changes/<feature>.md` note. See [the shared install example](docs/changes/shared-install.md).

`/recall` compares the record with the checkout, tests and PR history. It also understands existing OpenSpec changes. Use [the planning playbook](skills/poteto-mode/playbooks/multi-phase-plan.md) for work that spans features. Small fixes can use the commit and regression test alone.

### Migrating from generated bundles

In the checkout that owns the old links, **before updating**, check `bin/pstack status`, then run the old `bin/pstack uninstall --harness all` to remove its registered installs. This also removes the old Claude Code skill links that OpenCode discovers automatically. Preserve any project paths you want to reinstall. Fast-forward the checkout to the new version, then run `bin/pstack install`. Existing model choices stay in place.

## Updates and development

- `bin/pstack status` checks local links and command files. Add `--remote` to compare the checkout's commit with `origin/main`.
- `bin/pstack update` fast-forwards a clean `main` and refreshes registrations. A development branch stays isolated when you work in a separate checkout or worktree. Edits **inside the installed checkout** affect both tools.
- `bin/pstack uninstall` removes this checkout's registrations. Add `--harness opencode` or `--harness antigravity` to target one tool. Use `--scope project --project PATH` to operate on one project. Project links contain local paths; keep them out of version control.
- The installer links the OpenCode skills directory, individual agents and the rules file. It appends a marked include to an existing regular `AGENTS.md`. OpenCode slash commands are short launchers. Run `install` after adding or retiring commands. Antigravity uses a plugin directory link. Neither tool's JSON configuration is rewritten.

Run `python3 -m unittest discover -s tests -v` in a development checkout. The tests use temporary homes. Discovery tests run when the corresponding CLI is installed.

See the [OpenCode adapter](docs/harness/opencode.md), [Antigravity adapter](docs/harness/antigravity.md), [upstream provenance](UPSTREAM.md) and [MIT license](LICENSE).
