# Unattended work

Give the agent a result it can check, a scope it may change and a reason to stop. Keep a decision with you by naming it.

```text
/poteto-mode verify the export on the three fixtures in this issue. Fix only
the CSV path, commit passing changes and open a PR. Keep JSON untouched.
If the format itself has to change, stop with the smallest example.
```

The [autonomous run](../../skills/poteto-mode/playbooks/autonomous-run.md) checks each change and records evidence. For a long investigation, ask for a [decision log](../../skills/show-me-your-work/SKILL.md). Keep sensitive traces local. Use `/recall` for a handoff across tools.

## Queues

- [Autopilot-full](../../skills/poteto-mode/playbooks/autopilot-full.md) handles independent items, one outcome per PR.
- [Autopilot-stack](../../skills/poteto-mode/playbooks/autopilot-stack.md) orders dependent changes and makes each base explicit.

Both stop at the [review handoff](../../skills/poteto-mode/playbooks/shipping.md). Only you merge. The agent needs a running session or a configured automation to continue after you step away. An instruction file alone cannot schedule work.

## Check the result

Compare the feature record to the actual PR heads, tests and unresolved threads. A failed or unavailable check belongs in the handoff. If the agent reached a scope boundary, use the example it left to decide the next step.

Next: [Steer with principle names](08-principles.md).
