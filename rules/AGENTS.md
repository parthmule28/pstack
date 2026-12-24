# pstack workflow

For a pstack skill or command, read the adapter for the active tool once per session.

- OpenCode: `~/.local/share/pstack/opencode/docs/harness/opencode.md`. Project installs use `.opencode/skills/pstack` as the skills directory. Read `.pstack/models.md` or `~/.config/pstack/models.md` for overrides.
- Antigravity: `docs/harness/antigravity.md` inside the pstack plugin. Read `.agents/rules/pstack-models.md` or `~/.gemini/config/pstack-models.md` for overrides.

Use the current session model by default. Resolve paths from the installed skill or plugin, including in projects outside pstack.
