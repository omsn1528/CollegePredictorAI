/**
 * Cloudflare Worker entry point.
 * Serves the React SPA static assets from the `frontend/dist` directory.
 * Falls back to index.html for client-side routing (React Router).
 */
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Try to serve the asset directly
    let response = await env.ASSETS.fetch(request);

    // If not found (404), serve index.html so React Router can handle it
    if (response.status === 404) {
      const indexRequest = new Request(new URL("/index.html", request.url).toString(), request);
      response = await env.ASSETS.fetch(indexRequest);
    }

    return response;
  },
};
