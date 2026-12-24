import assert from "node:assert/strict";
import { test } from "node:test";
import { createClient } from "../src/client.js";

test("sends one transfer", async () => {
  const calls = [];
  const fetch = async (url, options) => { calls.push(options); return Response.json({ id: "t1" }); };
  const result = await createClient({ baseUrl: "http://ledger", fetch }).transfer({ from: "a", to: "b", amountCents: 5 });
  assert.equal(result.id, "t1");
  assert.equal(calls.length, 1);
});
