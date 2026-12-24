// OpenCode automation: start a port when cursor/plugins changes its pstack folder.
//
// To register it, ask OpenCode in this repository to "create a code automation
// from automations/upstream-watch.js that runs every Monday at 09:00". Register
// it again after changing this file. You can archive the session you registered it
// from, but deleting that session stops the watch without telling anyone.
//
// It stays quiet when nothing changed, when a PR already covers the change, and
// until UPSTREAM.md on main records a reviewed commit. A closed PR counts as an
// answer, so the same content is proposed only once.

const read = async (url) => {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} returned ${response.status}`);
  return response;
};
const github = async (path) => (await read(`https://api.github.com/repos/${path}`)).json();

// The content hash of upstream's pstack folder, unchanged by other plugins.
const folderAt = async (commit) => {
  const entries = await github(`cursor/plugins/contents/?ref=${commit}`);
  const folder = entries.find((entry) => entry.name === "pstack" && entry.type === "dir");
  if (!folder) throw new Error(`cursor/plugins has no pstack folder at ${commit}`);
  return folder.sha;
};

const quiet = { state: { failures: 0 } };
try {
  const notes = await (await read("https://raw.githubusercontent.com/parthmule28/pstack/main/UPSTREAM.md")).text();
  const reviewed = /\*\*Reviewed through\*\*: `([0-9a-f]{40})`/.exec(notes)?.[1];
  if (!reviewed) return quiet;

  const latest = (await github("cursor/plugins/commits/main")).sha;
  const folder = await folderAt(latest);
  if (folder === (await folderAt(reviewed))) return quiet;

  const branch = `upstream/${folder.slice(0, 8)}`;
  const prs = await github(`parthmule28/pstack/pulls?state=all&head=parthmule28:${branch}`);
  if (prs.length) return quiet;

  return {
    ...quiet,
    send: {
      to: { subagent: "general" },
      prompt:
        `cursor/plugins changed its pstack folder between ${reviewed} and ${latest}. ` +
        `In this repository, read "Porting a change" in UPSTREAM.md on origin/main and follow it. ` +
        `Use the branch ${branch}. Open one PR and never merge it.`,
    },
  };
} catch (error) {
  // A broken check looks the same as a quiet one, so say so on the second failure.
  const failures = (state?.failures ?? 0) + 1;
  if (failures !== 2) return { state: { failures } };
  return {
    state: { failures },
    send: {
      prompt:
        `The weekly check for upstream pstack changes failed twice in a row: ${error.message}. ` +
        `Find the cause and tell the developer. Don't change anything.`,
    },
  };
}
