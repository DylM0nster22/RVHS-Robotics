export default {
  fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/torque-pit" || pathname.startsWith("/torque-pit/")) {
      return env.TORQUE_PIT.fetch(request);
    }
    return env.ASSETS.fetch(request);
  },
};
