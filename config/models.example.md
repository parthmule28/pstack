# pstack model overrides
#
# Copy to your harness's model config path (or run /setup-pstack):
#   - Antigravity:            ~/.gemini/config/pstack-models.md
#   - OpenCode:               ~/.config/pstack/models.md
#
# `inherit-parent` runs on whatever model your current session uses (`inherit` in Antigravity).
# A comma-separated list starts one agent per entry.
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
