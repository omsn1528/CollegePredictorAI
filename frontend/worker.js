/**
 * Cloudflare Worker entry point.
 * Serves the React SPA static assets from the `dist` directory.
 * Falls back to index.html for client-side routing (React Router).
 */
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Proxy API requests to the Render backend
    if (url.pathname.startsWith("/api/")) {
      const backendPath = url.pathname.replace(/^\/api/, "");
      const backendUrl = `https://collegepredictor-api.onrender.com${backendPath}${url.search}`;
      
      const newRequest = new Request(backendUrl, {
        method: request.method,
        headers: request.headers,
        body: request.body
      });
      
      // Cloudflare Workers fetch directly bypasses CORS
      return fetch(newRequest);
    }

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
