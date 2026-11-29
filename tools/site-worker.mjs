const gamePath = "/torque-pit";
const gameOrigin = "https://rvhs-torque-pit.tetherpro.workers.dev";

export default {
  fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === gamePath) {
      url.pathname += "/";
      return Response.redirect(url.href, 308);
    }
    if (!url.pathname.startsWith(gamePath + "/")) {
      return env.ASSETS.fetch(request);
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const upstream = new URL(gameOrigin);
    upstream.pathname = url.pathname;
    upstream.search = url.search;
    const headers = new Headers({
      "Accept-Encoding": request.cf?.clientAcceptEncoding ?? request.headers.get("Accept-Encoding") ?? "identity",
    });
    for (const name of ["Range", "If-Range"]) {
      const value = request.headers.get(name);
      if (value !== null) headers.set(name, value);
    }
    return fetch(upstream, { method: request.method, headers, redirect: "manual" });
  },
};
