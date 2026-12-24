# Shared OpenCode and Antigravity installation

**Goal.** Both tools should see the same approved skills, agents and rules. Development branches should be safe to try without changing other projects.

**Decision.** Link both tools to a dedicated checkout on `main`. Linking the active development checkout would expose unfinished changes. Generated bundles had a different failure: a clean build could coexist with an out-of-date installation.

**Evidence.** [Agent discovery](https://github.com/parthmule28/pstack/pull/2) reproduces an invalid model tier in Antigravity. [Native installation](https://github.com/parthmule28/pstack/pull/3) tests a fast-forward, refusal to update a development branch, preservation of user files and shared file identity. Run `python3 -m unittest discover -s tests -v` to repeat those checks.

**Rollout check.** After approval and migration, run `bin/pstack status --remote` in the installed checkout and verify the two agent lists. A passing sandbox run alone cannot establish that a particular machine was migrated.
