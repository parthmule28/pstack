### Autopilot-stack

Use [Autonomous run](autonomous-run.md) for limits. Order dependent changes from the first independently useful outcome to the last.

1. Start the first branch from the intended target. Base each child on the branch it actually needs.
2. Apply [Opening a PR](opening-a-pr.md) to each item. Inspect each diff relative to its immediate base. Record dependencies and keep each commit passing.
3. Follow [Shipping](shipping.md) for the handoff. If a parent changes, recheck the affected children before reporting readiness. Leave merging and shared history changes to the developer.
