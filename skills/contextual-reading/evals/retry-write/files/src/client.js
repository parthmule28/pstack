// Sends transfers to the ledger service.
export function createClient({ baseUrl, fetch = globalThis.fetch }) {
  return {
    async transfer({ from, to, amountCents }) {
      const response = await fetch(`${baseUrl}/transfers`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ from, to, amountCents }),
        signal: AbortSignal.timeout(2000),
      });
      if (!response.ok) throw new Error(`transfer failed: ${response.status}`);
      return response.json();
    },
  };
}
