---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget across any harness (Antigravity, Claude Code, Codex, OpenCode, Gemini CLI, or Cursor). Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) (or `~/.local/share/pstack/claude-code/docs/harness/claude-code.md` if symlinked) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

Configure pstack's per-role models in the active harness's native rule/config location:
- **Antigravity**: `~/.gemini/config/pstack-models.md` (or `.agents/rules/pstack-models.md` for project scope)
- **Claude Code**: `~/.claude/rules/pstack-models.md`
- **Codex / OpenCode / Gemini CLI**: `~/.config/pstack/models.md` (or `.pstack/models.md` for project scope)
- **Cursor**: `~/.cursor/rules/pstack-models.mdc`

## Steps

### 1. Identify harness and detect available models

1. Identify which harness is running this session (Antigravity, Claude Code, Codex CLI, OpenCode, Gemini CLI, or Cursor) and read its harness adapter under `docs/harness/` if not already read.
2. Enumerate the model identifiers or tiers available to subagents in this harness:
   - **Antigravity**: `inherit`, `pro`, `flash`, `flash_lite`.
   - **Claude Code**: `opus`, `sonnet`, `haiku`, `fable` paired with an effort (`xhigh`, `high`, `medium`, `low`), e.g. `opus xhigh`.
   - **Codex / OpenCode / Gemini CLI**: configured provider/model IDs, or `inherit-parent` if the harness runs all steps on the active session model.
   - **Cursor**: entitled `Task` model slugs.
3. Never write a model slug you have not confirmed is available in the active harness. `inherit-parent` and `auto` are always valid and mean "use the current session's model".

### 2. Load current state

Check the active harness's config file (from the list above). If it exists, read its `# budget` line and role lines as the current choices. Otherwise start from the harness-appropriate defaults (defaulting to `inherit-parent` on portable/single-model harnesses, `inherit` / `pro` / `flash` on Antigravity, or `opus xhigh` / `opus high` on Claude Code). Drop any retired role keys not listed in Step 5.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Use `AskQuestion` (or your harness's question tool / plain text). Offer:

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Map each role according to the chosen budget and the harness's supported models:
- `large`: top frontier model / effort for code, judgment, and panel seats (`inherit` or `pro` in Antigravity, `opus xhigh` in Claude Code, `inherit-parent` in generic harnesses).
- `medium`: one effort step lower (`high` instead of `xhigh`, or `inherit`/`flash` for worker seats).
- `small`: two effort steps lower (`medium` effort, or `flash` / `flash_lite` for workers).
- If the active harness does not support per-subagent model switching, set every role to `inherit-parent` (panel lists keep their length, e.g. `inherit-parent, inherit-parent`, so fan-out / multi-lens reviews still run).

**(c) Show the roles and confirm.** Show every role with its mapped value and target file path. Ask whether to accept as-is or adjust specific roles.

### 4. Validate

Confirm every non-alias model value is supported by the active harness. `inherit-parent` and `auto` always pass.

### 5. Write the rule

Overwrite the active harness's target file so re-runs stay idempotent.

- For **Cursor** (`~/.cursor/rules/pstack-models.mdc`), include the YAML frontmatter (`description`, `alwaysApply: true`).
- For **Antigravity**, **Claude Code**, and **Codex / OpenCode / Gemini CLI**, write plain Markdown with no frontmatter.

Shape (example shown with portable `inherit-parent` defaults; substitute harness-verified model values chosen in Step 3):

```markdown
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the current session model. Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: inherit-parent
bug-fix: inherit-parent
perf-issue: inherit-parent
hillclimb: inherit-parent
judgment and prose: inherit-parent
arena runners: inherit-parent, inherit-parent
arena cross-judge pool: inherit-parent
swarm workers: inherit-parent
interrogate reviewers: inherit-parent, inherit-parent
```

### 6. Confirm

Tell the user the exact file path written and that new sessions pick it up automatically. Re-running `/setup-pstack` updates it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, run **create-verification-skill**. On no, move on.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill. If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope? I can generate one with /create-formal-verification-skill." On yes, run **create-formal-verification-skill**. On no, move on.
