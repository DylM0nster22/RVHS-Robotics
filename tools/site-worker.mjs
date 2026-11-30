const gamePath = "/torque-pit";
const gameOrigin = "https://rvhs-torque-pit.tetherpro.workers.dev";
const galleryPath = gamePath + "/api/gallery";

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
    const isGallery = url.pathname === galleryPath || url.pathname.startsWith(galleryPath + "/");
    const isGalleryWrite = isGallery && (request.method === "POST" || request.method === "DELETE");
    if (request.method !== "GET" && request.method !== "HEAD" && !isGalleryWrite) {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const upstream = new URL(gameOrigin);
    upstream.pathname = url.pathname;
    upstream.search = url.search;
    if (url.pathname === gamePath + "/api/multiplayer/connect"
        || url.pathname === gamePath + "/api/multiplayer/ice") {
      return fetch(new Request(upstream, request));
    }
    const headers = new Headers({
      "Accept-Encoding": request.cf?.clientAcceptEncoding ?? request.headers.get("Accept-Encoding") ?? "identity",
    });
    for (const name of ["Range", "If-Range"]) {
      const value = request.headers.get(name);
      if (value !== null) headers.set(name, value);
    }
    if (isGalleryWrite) {
      const origin = request.headers.get("Origin");
      if (origin && origin !== url.origin) {
        return Response.json({ error: "wrong_origin", message: "Open Torque Pit to manage public robots." }, { status: 403 });
      }
      if (origin) headers.set("Origin", upstream.origin);
      for (const name of ["Authorization", "Content-Type"]) {
        const value = request.headers.get(name);
        if (value !== null) headers.set(name, value);
      }
    }
    return fetch(upstream, { method: request.method, headers, body: isGalleryWrite ? request.body : null, redirect: "manual" });
  },
};
