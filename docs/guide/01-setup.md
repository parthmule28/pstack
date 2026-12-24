# Set up pstack

Follow the [installation and migration instructions](../../README.md#install) in this fork. Choose [OpenCode](../harness/opencode.md) or [Antigravity](../harness/antigravity.md) for how the skills map to your tool.

Use [`/setup-pstack`](../../skills/setup-pstack/SKILL.md) to choose role overrides. Without overrides agents inherit the active model.

Start with a real task and an observable check, for example:

```text
/poteto-mode add a --json flag to this command. Keep the default text output byte-identical. Verify both.
```

Next: [Route work through poteto-mode](02-poteto-mode.md).
