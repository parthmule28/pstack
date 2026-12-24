export function submit(client, request) {
  // Vendor Q17 requires a 30 second timeout on this endpoint.
  const timeout = 30_000;
  // Submit the request.
  return client.submit(request, { timeout });
}
