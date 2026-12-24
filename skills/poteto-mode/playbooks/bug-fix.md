### Bug fix

1. Reproduce the symptom on the affected surface. Capture the input, expected behavior and observed result. If direct reproduction fails, narrow the trigger or instrument the boundary. Say what remains unconfirmed.
2. Trace the failure to its cause. Use history to identify regressions and test competing explanations against runtime evidence. If a new constraint changes the fix, consider [contextual reading](../../contextual-reading/SKILL.md) before selecting it.
3. Where practical, use [TDD](../../tdd/SKILL.md) to run a focused regression test and see it fail for the right reason. If the developer is writing the fix, leave them that reproduction and keep the failing test uncommitted.
4. When asked to implement, make the smallest justified fix. Remove temporary instrumentation. Rerun the reproduction, focused test and relevant suite. Include a nearby case that should remain unchanged.
5. Commit the test and fix together once passing, if commits are in scope. Report the cause and before/after evidence. See [Opening a PR](opening-a-pr.md).
