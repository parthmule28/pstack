# pstack workflow

Respect the developer's scope. Leave any steps they reserve to them. Default to one implementation agent. Keep each PR to one outcome, with independently passing commits. The developer merges; never enable auto-merge or merge on their behalf.

Some requests turn on a choice that matters: it shapes the design, is hard to undo, or decides what happens to data under failure or concurrency. When you meet one, load `contextual-reading` before you ask about the choice or edit for it, and show the developer the source it has you check. Stay quiet on routine work.

For planning or resuming a feature, load `recall`. Use the project's existing records. Preserve consequential decisions, evidence and unfinished work in the repository when edits are authorized.

For a pstack skill or command, read the adapter for the active tool once per session.

- OpenCode: for a project install, resolve the `.opencode/skills/pstack` link and read `docs/harness/opencode.md` beside the source `skills` directory. For a user install, read `~/.local/share/pstack/opencode/docs/harness/opencode.md`. Read `.pstack/models.md` or `~/.config/pstack/models.md` for overrides.
- Antigravity: `docs/harness/antigravity.md` inside the pstack plugin. Read `.agents/rules/pstack-models.md` or `~/.gemini/config/pstack-models.md` for overrides.

Use the current session model by default. Resolve paths from the installed skill or plugin, including in projects outside pstack.
