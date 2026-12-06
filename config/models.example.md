# pstack Portable Model Configuration Example
#
# Copy to your harness's model config path (or run /setup-pstack):
#   - Antigravity:            ~/.gemini/config/pstack-models.md
#   - Claude Code:            ~/.claude/rules/pstack-models.md
#   - Codex / OpenCode / Gemini CLI: ~/.config/pstack/models.md
#
# Abstract tiers (recommended for cross-harness / cross-model teams):
#   frontier-code      -> your strongest coding model (or inherit-parent)
#   frontier-judgment  -> your strongest reasoning/review model (or inherit-parent)
#   fast-worker        -> fast/cheap model for mechanical edits or checks
#   review-panel       -> comma-separated list of models (or distinct lenses on inherit-parent)
#
# Universal safe default: `inherit-parent` runs on whatever model your current session uses.
#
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
