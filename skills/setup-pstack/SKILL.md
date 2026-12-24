---
name: setup-pstack
description: Configure pstack model choices and reasoning budgets for OpenCode or Antigravity. Use for /setup-pstack, "configure pstack models", or "pstack budget".
---

# Setup pstack

Read the active tool's adapter under `docs/harness/`. Use project settings when present, otherwise use the user file.

| Tool | User | Project | Model choices |
| --- | --- | --- | --- |
| OpenCode | `~/.config/pstack/models.md` | `.pstack/models.md` | `inherit-parent` or IDs confirmed by `opencode models` |
| Antigravity | `~/.gemini/config/pstack-models.md` | `.agents/rules/pstack-models.md` | `inherit`, `pro`, `flash`, `flash_lite` |

1. Read the current file or [example](../../config/models.example.md). Preserve explicit role choices until the user changes them. Default to the session model.
2. Offer large, medium and small reasoning budgets. Map roles to available models and supported efforts. For panel roles, show every seat. Translate inherited roles to the active tool's native default.
3. Show the file path and proposed settings. Confirm before writing. Store plain Markdown with the budget, defaults version and one line per role. Read it back and report what changed.
4. For projects without an app verification harness, offer `/create-verification-skill` once. Generate it only on request.
