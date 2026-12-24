### Autopilot-full

Prepare a queue of independent changes for review. Follow [Autonomous run](autonomous-run.md) for scope and limits.

1. Confirm the queue from the request. Use [Autopilot-stack](autopilot-stack.md) for any dependent items.
2. Give each independent outcome its own branch from the target base. Work through the queue with one writer by default. Isolate parallel work when requested.
3. Verify each outcome and use [Opening a PR](opening-a-pr.md) for authorized PRs. Continue independent work when another item is blocked.
4. Report each PR's state, evidence and outstanding decisions per [Shipping](shipping.md). The developer merges.
