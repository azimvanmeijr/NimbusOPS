# NimbusOps frontend

React + Vite console. Package version is the single source of truth for the
frontend version shown in the UI (injected at build time from
`package.json`); the API version and agent release are reported separately
by the backend/agent and are not fabricated here.

## Node

- `engines.node`: `^20.19.0 || >=22.12.0` (the floor imposed by Vite 7 /
  Vitest 4 / jsdom 27; any Node >= 20.19 on the 20.x line, or >= 22.12).
- `.nvmrc` pins the 26 line. Tested with Node v26.13.0 / npm 11.20.0
  (macOS arm64): `npm ci`, `npm test`, `npm run build` all green there.

## Same-origin contract (important)

The console calls `/api/v1` on **its own origin** with
`credentials: "same-origin"`. Session and CSRF cookies therefore only work
when the UI and API are served from the same origin, or a reverse proxy
presents them as one origin. In development, `vite.config.ts` proxies
`/api` to `API_PROXY_TARGET` (default `http://127.0.0.1:8000`).

If the UI is hosted on a different origin than the API, or a `Secure`
session cookie is set while the page is plain HTTP on a non-loopback host,
login/session checks fail. The UI surfaces this explicitly ("Cannot reach
the NimbusOps server… same origin…", "session cookie was not accepted")
instead of failing silently — fix the proxy/origin/cookie configuration,
do not work around it in the frontend.

The dev/preview servers use a strict `allowedHosts` list (loopback only).
Tunnel hostnames must not be committed to that list.

## Agent release artifact

`public/releases/` ships only the agent tarball pinned in
`src/lib/agentCommands.ts` (`AGENT_RELEASE` + `AGENT_SHA256`). When the
agent is rebuilt, replace the tarball and update the pin together, and
delete superseded tarballs in the same change.
