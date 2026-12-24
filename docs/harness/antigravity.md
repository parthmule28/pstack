# pstack in Antigravity

How to do what a skill asks in Antigravity. `<pstack>` is the plugin folder, `~/.gemini/config/plugins/pstack` or `.agents/plugins/pstack`.

| A skill says | In Antigravity |
| --- | --- |
| Use the **name** skill, or `/name` | Read `<pstack>/skills/<name>/SKILL.md` and follow it. |
| Ask the developer | `ask_question` for a choice between options. Plain text for a yes or no. |
| Track steps | `update_steps` with 3 to 12 steps. Update it as each one starts, and mark them all done at the end. |
| Give a subagent work | `invoke_subagent` with `TypeName: "self"`, or `"poteto-agent"` or `"comment-sicko"` when `agy agents` lists them. It runs in the background and messages you when it finishes. Continue it with `send_message`. |
| Use a read-only subagent | `TypeName: "research"`, a sandbox without edits or network. Say "do not edit files" in `Prompt` too. |
| Isolate a worker | Create a Git worktree at the commit it should start from and put the absolute path in its prompt. Antigravity deletes a `"branch"` or `"share"` `Workspace` when the agent is done, so use those only if the agent returns a patch or pushes its commits first. |
| Read a session | `<pstack>/skills/poteto-mode/scripts/sessions`. `ANTIGRAVITY_CONVERSATION_ID` names the current one. |
| Check or open a PR | `gh pr view`, `gh pr checks` and, when authorized, `gh pr create`. Leave merging to the developer. |

## Models

Subagents use the session's model unless their role has an override. `Model` accepts `inherit`, `pro`, `flash` and `flash_lite`. In a settings file, `inherit-parent` and `auto` mean `inherit`. If a role names a model Antigravity can't run, use `inherit` and say so.

## Where things live

| | One project | Every project |
| --- | --- | --- |
| Skills | `.agents/skills/`, which OpenCode also loads | `~/.gemini/config/skills/`, or a folder listed in `~/.gemini/config/skills.json` |
| Instructions | `AGENTS.md`, `GEMINI.md` or `.agents/rules/*.md` | A plugin's `rules/`, as pstack does |
| Model overrides | `.agents/rules/pstack-models.md` | `~/.gemini/config/pstack-models.md` |

`make-bot-ui` and `automations/benny` need Cursor services and don't run here.
