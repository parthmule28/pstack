### Feature

1. Trace the behavior from its caller to its observable result. Identify who owns each piece of state. Use [recall](../../recall/SKILL.md) for existing plans and decisions.
2. Define one feature, what stays unchanged, and how to demonstrate it. If the developer has claimed part of the work, record that boundary and work around it. A request for a plan ends before implementation.
3. Surface consequential choices early. Use [contextual reading](../../contextual-reading/SKILL.md) when a fundamental could inform the choice. Prototype uncertain behavior in isolation and compare observations before settling the design.
4. Implement the delegated scope in small working steps. Check the affected callers, failure paths and realistic input. For a migration, prove equivalence before removing the previous path.
5. Exercise the result as the developer would. Review the diff against the requested behavior. Report the evidence, limits and any remaining decision. Follow [Opening a PR](opening-a-pr.md) within the requested scope.
