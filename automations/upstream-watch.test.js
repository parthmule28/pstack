import { expect, it } from "bun:test";
import { readFileSync } from "node:fs";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8");
const code = read("./upstream-watch.js");
const AsyncFunction = (async () => {}).constructor;
const watch = new AsyncFunction("fetch", "state", code);

// The real file, so a mangled record fails here instead of silencing the watch.
const recorded = read("../UPSTREAM.md");
const OLD = /Reviewed through\D*?([0-9a-f]{40})/.exec(recorded)[1];
const NEW = "b".repeat(40);

// Answers the GitHub requests the watch makes. `folders` maps a commit to the
// content hash of upstream's pstack folder at that commit.
function github({ notes = recorded, folders = { [OLD]: "1111111100", [NEW]: "2222222200" }, prs = [], status = 200 } = {}) {
  return async (address) => {
    const url = new URL(address);
    let body;
    if (url.pathname === "/parthmule28/pstack/main/UPSTREAM.md") body = notes;
    else if (url.pathname === "/repos/cursor/plugins/commits/main") body = { sha: NEW };
    else if (url.pathname === "/repos/cursor/plugins/contents/")
      body = [{ name: "pstack", type: "dir", sha: folders[url.searchParams.get("ref")] }];
    else if (url.pathname === "/repos/parthmule28/pstack/pulls" && url.searchParams.get("state") === "all")
      body = prs.filter((pr) => `parthmule28:${pr.branch}` === url.searchParams.get("head"));
    else throw new Error(`unexpected request ${address}`);
    return {
      ok: status === 200, status,
      text: async () => body,
      json: async () => body,
    };
  };
}

it("proposes a port once when upstream's pstack folder changes", async () => {
  const { send } = await watch(github(), null);
  expect(send.to).toEqual({ subagent: "general" });
  for (const detail of [OLD, NEW, "upstream/22222222", "UPSTREAM.md"]) expect(send.prompt).toContain(detail);

  for (const state of ["open", "closed"])
    expect((await watch(github({ prs: [{ branch: "upstream/22222222", state }] }), null)).send).toBeUndefined();
  expect((await watch(github({ prs: [{ branch: "upstream/33333333" }] }), null)).send).toBeDefined();
});

it("stays quiet when only other plugins changed or main records no review", async () => {
  const same = { [OLD]: "1111111100", [NEW]: "1111111100" };
  expect((await watch(github({ folders: same }), null)).send).toBeUndefined();
  expect((await watch(github({ notes: "# Upstream\n" }), null)).send).toBeUndefined();
});

it("reports a check that keeps failing, once", async () => {
  const asked = [];
  let state = null;
  for (let run = 0; run < 4; run++) {
    const result = await watch(github({ status: 403 }), state);
    state = result.state;
    asked.push(result.send?.prompt.includes("403") ?? false);
  }
  expect(asked).toEqual([false, true, false, false]);
  expect((await watch(github({ prs: [{ branch: "upstream/22222222" }] }), state)).state).toEqual({ failures: 0 });
});
