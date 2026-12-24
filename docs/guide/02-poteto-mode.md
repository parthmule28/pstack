# Route work through `/poteto-mode`

Give the agent a goal, an observable check and any part you want to keep. It selects the relevant [playbook](../../skills/poteto-mode/SKILL.md#playbooks). You can change the division of work as your understanding improves.

## Take the implementation yourself

```text
/poteto-mode reproduce the missing last row in the CSV export. Write the smallest
regression test. I'll handle the parser. Leave the test uncommitted.
```

The [bug-fix playbook](../../skills/poteto-mode/playbooks/bug-fix.md) stops with the failing example. After your edit, ask for a review or a rerun. Commit the test and the fix together when both work.

## Delegate a complete feature

```text
/poteto-mode add JSON output to the export command. The default CSV must stay
byte-identical. Implement both checks and open a single PR for my review.
```

The [feature playbook](../../skills/poteto-mode/playbooks/feature.md) starts with the existing callers and contract. The primary agent handles the implementation. A consequential choice might prompt a [source and starting section](../../skills/contextual-reading/SKILL.md) while the design is open. Read it when useful. The agent continues without waiting for confirmation.

## Review or resume

```text
/poteto-mode review this diff for data loss. No edits.
/recall catch me up on the export change. Which check remains?
```

Reviews stay read-only unless you request edits. Ask for a separate reviewer or parallel investigations when they would help. For independent implementations, isolate the writers in separate worktrees.

To resume in the other tool, point it at the same branch and [feature record](../changes/shared-install.md). See [unattended work](07-overnight.md) for longer runs.

Next: [Understand the code](03-understand.md).
