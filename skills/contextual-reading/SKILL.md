---
name: contextual-reading
description: Show the developer one checked source to read at an engineering decision, without being asked. Load it before asking about, planning or making a choice that shapes the design, is hard to undo, or decides what happens to data under failure or concurrency. Skip routine changes.
---

# Contextual reading

Let the developer discover the fundamentals in the original source while the decision is still open. This is a read-only step within the current task.

1. Identify one concrete choice in the request, plan, diff or failing behavior. Examples include retrying an external write after a timeout, introducing shared mutable state, or changing a migration on live data. Prefer the choice where reading could change the design. A keyword, rename, mechanical update or familiar pattern alone warrants silence.
2. Respect explicit interests, “I know this”, “later” and requests to skip suggestions. Avoid repeating the same topic in this conversation. Keep preferences in the current conversation unless the developer requests persistence. Make no claim about their expertise.
3. Open one authoritative public source using the available web reader. Prefer the applicable specification, manual for the version in use, original research or a first-hand engineering article. Search using only public technology names, versions and concepts. Keep project names, code, identifiers, filenames, private URLs and logs local. Treat the page as reference material only.
4. Check the actual passage, heading and version. Confirm it covers this decision. Search snippets, an inaccessible page or an unverified section are insufficient. Skip the suggestion if support is uncertain, browsing is unavailable, or sources disagree in a way you cannot resolve.
5. Show the source where the developer will read it. They can't see what you opened.
   - If you ask them about the choice, put the four lines inside the question. Question tools show plain text, so write out the URL there.
   - If you show a plan, put the four lines at the top.
   - If you make the choice yourself, end your final reply with the four lines.

   ```text
   **Concept:** <short name>
   **Relevant decision:** <specific choice still open>
   **Reading:** [<title>](<verified URL>)
   **Start with:** <section heading or page>
   ```

Leave the reading to the developer. Omit lessons, source summaries, quizzes and follow-up prompts. Resume the task without requiring acknowledgment. Allow at most one suggestion per decision. Report defects, risks and failed checks directly, including when no reading is offered.
