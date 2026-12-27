# Deployments (push-to-deploy) — phase 4

Deployer can build a web app from a Git repository and run it next to the project's databases on
the same PC. This is the "Vercel half": a project gets **apps**; each app has **deployments** built
from a commit; the newest successful deployment is **live** behind Caddy. Nothing from the Deployer
authors is involved: the user's own GitHub repository, their own PC, their own domain.

## Deploy an app: step by step

1. Project → **Deploys** → *New app* → **Connect GitHub** (once per user; needs the GitHub sign-in
   app from [Google and GitHub sign-in](SETUP.md#google-and-github-sign-in-your-own-oauth-apps)), then pick a
   repository - private ones included. Deployer reads it and fills in the preset (`static`, `node`,
   `python` or `dockerfile`), build commands and the environment variable names from `.env.example`.
2. Check the settings, fill in the environment values, optionally attach one of the project's API
   keys (injected as `DEPLOYER_API_KEY` next to `DEPLOYER_URL` and `DEPLOYER_PROJECT_ID`), and click
   **Create & deploy**. Deployer clones, builds (BuildKit) and starts the app; it is served on
   `http://localhost:<port>` (ports 8100-8199, LAN when enabled) and on any hostname you add under
   the app's **Domains** once Cloudflare is linked.
3. **Push-to-deploy** needs a public address: GitHub cannot deliver webhooks to `localhost` or a
   LAN address. Set one up under *Settings → Domains & remote access* (see
   [Open it from any device](SETUP.md#4-open-it-from-any-device-with-your-own-domain)); Deployer then
   adds the repository's push webhook for you, also for apps created before the public address
   existed. Until then, deploy with **Deploy now** on the app page.

Every push to the configured branch then becomes a deployment; a failed build or start leaves the
previous one running, and older successful deployments can be rolled back to.

Without the GitHub connection (no GitHub sign-in app, or a non-GitHub host), paste the repository
URL instead (+ a fine-grained token with *Contents: read* for private repositories) and, once you
have a public address, add the webhook by hand: copy its URL and secret from the app's **Settings**
into the repository's *Settings → Webhooks* (content type `application/json`, just the push event). More: [Connect a Git repository](#connect-a-git-repository).

To serve an app from the cloud instead (it keeps running when this PC is off), the instance owner
connects an AWS or Firebase account under *Settings → Cloud accounts*, and a project admin picks the
target under *Where should this run?* in the app's settings ([CLOUD.md](CLOUD.md)).

## Recipes

- **Host a demo that sleeps when nobody uses it.** Deploy any Node / Python / Dockerfile app with the
  variable `DEPLOYER_ON_DEMAND=1`; apps without it run all the time. Set `ONDEMAND_PORTFOLIO_URL` in `.env` to link your other work from the waiting
  pages, and `ONDEMAND_MAX_RUNNING` / `ONDEMAND_IDLE_MINUTES` to fit your machine.
- **Keep an app always running** (a bot, a webhook receiver, a scheduler): that is the default; only
  apps with `DEPLOYER_ON_DEMAND=1` stop when idle.
- **Describe a repository once:** commit `deploy/deployer.json` (`type`, `build`, `start`, `env_needed`,
  `byo_keys`...); *New app* and `deployer app create` then fill everything in from it.
- **AI demos without paying for visitors:** list the AI keys under `byo_keys` and let the app ask
  visitors for their own key in its UI. Deployer never pre-fills those names, so the owner's keys stay
  out of public demos; non-AI config (a Supabase anon key, an OAuth client ID) stays in the app's
  environment.
- **Serve a Unity WebGL build:** `"type": "webgl"` with `"output"` pointing at the build folder; the
  compressed `.br` / `.gz` files are served with the right headers, no decompression fallback needed.
- **Deploy from a terminal or an AI agent:** `deployer login`, then `deployer app create <project>
  --repo <url>` and `deployer deploy <app> --wait` ([CLI.md](CLI.md)).

## What runs where

```text
GitHub push ──webhook──▶ api ──job app.deploy──▶ worker (root, docker CLI + /var/run/docker.sock)
                                                   │ git clone → docker build → docker run
                                                   ▼
                     caddy :8100-8199 (one port per app, LAN/localhost)      deployer-app-<slug>-<dep>
                     caddy :8081 host blocks (Cloudflare hostnames)  ──────▶ container on the `apps` network
```

- The **worker** service mounts the Docker socket and runs as root (`user: "0:0"`) so it can build
  images and run containers; the API stays unprivileged. The worker already runs backups; this widens
  its trust, documented in SECURITY.md. Build tools in the image: `git`, `docker-ce-cli`,
  `docker-buildx-plugin` (Docker apt repo, key fingerprint checked like MariaDB's).
- App containers are named `deployer-app-<slug>-<8 chars of deployment id>`, labelled
  `deployer.app=<app_id>` and `deployer.deployment=<deployment_id>`, attached to the compose `apps`
  network (setting `app_network`, `deployer_apps`: only `caddy` and the worker share it, so an app
  can't reach the API, dashboard or tunnel directly; on startup the worker moves containers started
  by older versions off `deployer_public`), `--restart unless-stopped`, `--memory <APP_MEM_LIMIT, default 512m>`, `--cpus <APP_CPU_LIMIT, default 1>`,
  `--pids-limit <APP_PIDS_LIMIT, default 512>`, no privileges, no volumes (except an
  [app disk](#app-disks-a-size-capped-data-folder) the owner created). Images are tagged
  `deployer-app/<app_id>:<deployment_id>`; the images of the last 5 live/superseded deployments
  per app are kept (the rollback targets), older ones removed. A failed or cancelled deployment's own
  image is removed when it ends (a failed rollback keeps the image it reused).
- **Routing** is Caddy only; app containers never publish ports. Caddy publishes the range
  `8100-8199` (compose `ports: "8100-8199:8100-8199"`, bound to `${DEPLOYER_BIND:-127.0.0.1}` like
  8080) and imports `/etc/caddy/apps/*.caddy` from the shared `caddy_apps` volume, one file per app:

  ```caddyfile
  # apps/<app_id>.caddy — generated, do not edit
  :8107 {
      reverse_proxy deployer-app-shop-1a2b3c4d:3000
  }
  http://shop.example.com:8081 {
      reverse_proxy deployer-app-shop-1a2b3c4d:3000
  }
  ```

  The worker rewrites the file and runs `docker exec deployer-caddy-1 caddy reload --config
  /etc/caddy/Caddyfile` (the container name comes from `docker ps --filter label=com.docker.compose.service=caddy`;
  the Caddyfile's admin API listens on a Unix socket inside the Caddy container for this, never on TCP).
  The worker also keeps a `_empty.caddy` placeholder in the directory so the import always matches.
  Ports are allocated per app from the range (`apps.port`, unique); an app keeps its port for life.
  LAN access to app ports needs the same port forwarding as 8080; `deployer lan on` forwards the
  range too.
- **Zero-downtime swap**: the new container starts, the worker waits for a TCP accept on its port
  (up to 60 s), rewrites the Caddy file to the new container, reloads, then stops and removes the
  previous container. A failed start leaves the previous deployment live.
  A timed-out wait says the app must listen on `0.0.0.0` and on `$PORT` (not for the `static`
  preset, whose nginx is Deployer's own). A clone that fails on a missing branch or an unreadable
  (private, mistyped) repository puts a plain next step above git's own lines in the error.
- **Cloudflare hostnames** for apps reuse the `domains` table (`domains.app_id` nullable FK,
  `domains.target_type` = `app`): adding one resolves the zone from the hostname (longest matching
  zone of the linked account, else 404 `zone_not_found`), creates the DNS CNAME and adds the
  hostname to the tunnel ingress (→ `http://caddy:8081`), exactly like dashboard hostnames
  (REMOTE_ACCESS.md). The API has no Docker access, so it then enqueues `app.route` (only when the
  app has a live deployment) and the worker rewrites the Caddy file with the host block above.

## On-demand apps (start on visit, stop when idle)

Built for a low-power PC that hosts many demos: a **server app** (preset `node`, `python` or
`dockerfile`, target `local`) with the variable `DEPLOYER_ON_DEMAND=1` runs only while people use it.
It is opt-in: every other app runs all the time, is never stopped and never counts toward the cap (in
0.1.6–0.1.10 it was the default, which also stopped apps that had always run; since 0.1.11 the worker
starts any such stopped container again when it starts). Static sites (preset `static`, Unity
WebGL builds included) stay up: their nginx container needs a few MB, so they never count.

```text
visitor ─▶ caddy ─▶ deployer-app-<slug>-<dep>:<port>         container running: normal proxy
                └─(502/503/504: stopped or still booting)─▶ api /v1/ondemand/<app_id>
                       ├─ slot free  → queue a start, answer "Starting <app>..." (503, refresh every 3 s)
                       └─ cap reached → "All demo slots are in use, try again in a few minutes" (503)
worker "on-demand" loop ─ pops the start queue → `docker start` (cap checked again)
                        └ every 60 s: `docker stats` network counters unchanged for the idle time → `docker stop`
```

- The app's Caddy site file gets `handle_errors 502 503 504 { rewrite * /v1/ondemand/<app_id>;
  reverse_proxy api:8000 }`. Caddy only produces those errors when it can't reach the container, so an
  app's own 5xx responses pass through untouched. The same path restarts an app that crashed.
- `GET` (any method) `/v1/ondemand/{app_id}` needs no sign-in; it returns the HTML page only (502 when the
  app is unknown or not on demand). Redis keys: `ondemand:wake` (start queue), `ondemand:running` (set
  kept by the worker), `ondemand:waking:<app_id>` (30 s de-duplication).
- Each start and stop is logged by the worker (`on-demand <app_id>: started on visit`, `stopped after 10
  idle minutes`, `start refused: 5 demos already running`) and appended to the app's **Runtime logs**.
- "Idle" means the container's network counters did not move: an app that polls something by itself
  never counts as idle. A deploy starts the new container even when the cap is reached; the idle check
  stops it after the idle time like any other.
- On worker start every live app's Caddy file is rewritten, so turning the feature on or off (or
  updating from a version without it) needs no redeploy. Variables apply on the next deploy (or
  worker restart).

| Setting (`.env`) | Default | |
|---|---|---|
| `ONDEMAND_ENABLED` | `true` | `false` keeps every app running all the time (the old behaviour) |
| `ONDEMAND_MAX_RUNNING` | `5` | on-demand apps running at once |
| `ONDEMAND_IDLE_MINUTES` | `10` | minutes without traffic before an app stops |
| `ONDEMAND_PORTFOLIO_URL` | empty | a link shown on the "starting" and "slots full" pages |
| app variable `DEPLOYER_ON_DEMAND=1` | – | this app starts on visit and stops when idle (demos) |
| app variable `DEPLOYER_ALWAYS_ON=1` | – | overrides `DEPLOYER_ON_DEMAND` (the default without either is always on) |

On-demand containers get a fresh tmpfs `/tmp` (256 MB) on every start, so lock and pid files left by a stop
(an X server's `/tmp/.X99-lock`, for example) can't keep the app from starting again.

Co-hosted apps and cloud targets are never on demand. Keep each app small: `APP_MEM_LIMIT` (default
512m) caps every container, so the cap bounds the worst case at `ONDEMAND_MAX_RUNNING × APP_MEM_LIMIT`.

An app that needs more (or less) can set its own limit with the app variable `DEPLOYER_MEMORY`
(e.g. `768m`; at least `64m`, at most `APP_MEM_MAX`, default `1g`). A `dockerfile` app can build
another Dockerfile in its repository with `DEPLOYER_DOCKERFILE` (a path from the repository root,
e.g. `deploy/all-in-one.Dockerfile`; the build context is still the app's root folder). Together
they let a demo carry its own small databases in one container that starts and stops with it.

**Static files and Unity WebGL.** The `static` preset's nginx serves pre-compressed files with the
right headers: `*.wasm.br|gz` as `application/wasm`, `*.js.br|gz` as `application/javascript`,
`*.json.br|gz` as `application/json` and `*.data|mem|symbols|unityweb.br|gz` as
`application/octet-stream`, each with `Content-Encoding: br` / `gzip` and `Vary: Accept-Encoding`. Unity's
"Decompression Fallback" is not needed.

## Build-time variables

Front-end bundlers bake some variables into the published JavaScript, so they must exist while the
site builds, not only when it runs. Variables whose names start with `VITE_`, `NEXT_PUBLIC_`,
`EXPO_PUBLIC_`, `REACT_APP_` or `PUBLIC_` are passed to the build of the `static`, `node` and
`python` presets (as `ENV` lines in the generated Dockerfile, before the install and build steps).
They end up public in the bundle by design, so only put public values there (a Supabase URL and anon
key, an OAuth client ID). All other variables stay runtime-only and never reach the image.

A `python` app whose install or build command runs `npm` / `npx` (a Flask API with a Vite front end)
gets Node 22 copied into its image from the official `node:22-slim` image.

## Manifest (`deploy/deployer.json`)

A repository can say how it deploys instead of relying on detection. When `deploy/deployer.json` exists,
`POST /apps/detect` (and `deployer app create`) take every field from it:

```json
{
  "name": "budgeter-web",
  "type": "node",
  "root": ".",
  "install": "npm ci",
  "build": "npm run build",
  "start": "node server.js",
  "output": "dist",
  "port": 8080,
  "port_env": "PORT",
  "health": "/healthz",
  "byo_keys": ["OPENAI_API_KEY"],
  "env_needed": ["SUPABASE_URL", "SUPABASE_ANON_KEY"],
  "database": false
}
```

| Field | Meaning |
|---|---|
| `type` (required) | `static`, `webgl` (= `static`, served with the WebGL headers above), `node`, `python`, `dockerfile` |
| `name` | app name (default: the repository's) |
| `root` | folder of the app in the repository (monorepos), default `.` |
| `install`, `build`, `start` | the preset's commands (`start` is required for `python`) |
| `output` (or `build_output`) | static build folder (default: first of `dist`, `build`, `out`, `public`, `.`) |
| `port` | the container port of a `dockerfile` app |
| `port_env` | the variable the app reads its port from. Deployer always sets `PORT`; anything else is a warning |
| `health` | a path that answers 200 when the app is up (for checks and the runbook; the deploy waits for the port) |
| `byo_keys` | a list (or `true`): keys **visitors** type into the app's own UI (AI API keys). Never pre-filled, and the draft warns not to set them: the instance owner's AI keys must not reach a public demo |
| `env_needed` | a list of names, or an object `{name: note}`: variables the deployment must set (non-AI config such as a Supabase anon key or a Google OAuth client ID), merged with `.env.example` |
| `database` | `true` suggests database access |

Unknown fields (`notes`, `spa_fallback`, `demo_path`...) are ignored, so a manifest can carry notes for
people. A file may hold one object, a list, or `{"apps": [...]}` (an app plus a `dashboard/` folder): detection
uses the first entry and the warnings name the others, which are created with their `root`.

## Hosting targets (docs/CLOUD.md)

Where an app runs is its `target`: `local` (default, everything in this document) or a cloud target on
the user's own AWS / Firebase account, which keeps serving when this PC is off:

| `target` | Serves | Preset |
|---|---|---|
| `local` | container on this PC behind Caddy | any |
| `aws_static` | S3 (private) + CloudFront | `static` |
| `aws_app` | ECR image on App Runner | any |
| `firebase_hosting` | Firebase Hosting | `static` |
| `firebase_app` | Artifact Registry image on Cloud Run, behind Firebase Hosting | any |

Cloud targets are built on this PC exactly like `local` apps (same presets, same build log), then
published by `cloud_deploy.go_live` instead of `docker run` + Caddy. They never get `DEPLOYER_URL`,
`DEPLOYER_API_KEY` or this PC's `DEPLOYER_DB_*` (so `api_key_id`, `database_access` and `cohost` are
refused for them), only the app's own variables - except `database_access` on `aws_app`, which gives the
project's AWS databases instead (CLOUD.md "C2-1"), and on `firebase_app`, which gives the project's Realtime Databases and Firestore
databases in the same Firebase project (CLOUD.md "C2-3"). Only project admins pick a target and its cloud connection
(`cloud_connection_id`), confirming that the cloud account is billed (`confirm_billing: true`); moving or deleting a cloud app tears down what Deployer created there (job
`app.cloud_teardown`). Custom domains of cloud apps go to the cloud target (with DNS records created in
Cloudflare when linked) instead of the tunnel. Details, API and permissions: [CLOUD.md](CLOUD.md).

**Where it builds** (cloud apps, CLOUD.md "C3"): *This PC* (above), or *GitHub Actions* - a project admin
switches it (`PUT /apps/{id}/build`, billing confirmation for GitHub's build minutes) and Deployer commits a
workflow to the app's GitHub repository that builds every push with the same recipe and deploys it straight to
the cloud, signing in with GitHub's OIDC token (an AWS role / Google workload identity limited to that
repository's branch). Pushes then deploy while this PC is off: the PC's push webhook ignores them, **Deploy
now** starts the workflow (`workflow_dispatch`), each run reports back to `/hooks/github/{app_id}` (signed by
GitHub, `X-GitHub-Event: deployer_build`) and becomes a deployment with `trigger: github` (a run that finished
while this PC was off is recorded the same way within minutes of the PC coming back on), and
`GET /apps/{id}/github-runs` lists the runs from the GitHub API. Rollbacks still run on this PC.

## Database access

Off by default. An app normally reaches its project's data only through the data API
(`DEPLOYER_API_KEY`): app containers sit on the compose `apps` network, while `mariadb` and
`mongodb` live on `backend` (`internal: true`) and on `appdb` (`internal: true`, nothing else on it).
Apps that talk to their managed databases directly (e.g. Flask + PyMySQL / PyMongo) need
`apps.database_access` (migration `0007_app_database_access`).

- **Why opt-in:** the platform MariaDB also holds Deployer's own schema next to the managed
  databases. Joining `appdb` only makes `mariadb` and `mongodb` routable (not the API or Redis); each
  app still needs a source's own restricted credentials
  (a per-database MariaDB user / Mongo `dbOwner` user), never the root ones.
- **Who:** only project **admins** can switch it on (on create or PATCH; developers get 403
  `forbidden` "Only project admins can give an app database access"). Developers may still edit an
  app that has it on (re-sending `true` is fine) and may switch it off. Every change is audited as
  `app.database_access` with `enabled`.
- **Worker:** on every deploy and rollback of such an app, after `docker run` on the `apps` network,
  `docker network connect <APP_DB_NETWORK> <container>` (setting `app_db_network`, compose worker env
  `APP_DB_NETWORK=deployer_appdb`: only `mariadb` and `mongodb` are on it, so the app can't reach the
  API or Redis; on startup the worker moves app containers that older versions connected to
  `deployer_backend`). The log says "Connected to the project's databases network" and
  lists the injected variable **names**; passwords and URLs are redacted from the log.
- **Injected environment** (the app's own variables with the same name win), for each non-deleted
  managed source of the project on the main server, `NAME` = source name upper-cased with every
  non-alphanumeric turned into `_` (so renaming a source renames its variables from the next deploy):
  - SQL: `DEPLOYER_DB_<NAME>_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_DATABASE`, `_URL`
    (`mysql://<user>:<password>@mariadb:3306/<db>` with user and password URL-encoded; placeholders
    in angle brackets here so the secret scanner doesn't read the example as a credential);
  - MongoDB: `DEPLOYER_DB_<NAME>_URL` (`mongodb://<user>:<password>@mongodb:27017/<db>?authSource=<db>&directConnection=true`)
    and `_DATABASE`.

  Host/port come from the stored connection config, i.e. the in-network names the API itself uses.
  Sources on host devices are skipped with a log line ("… is on a host device and is not reachable
  from apps"); external sources are not injected (add their credentials under Environment).
- An existing app with its own variable names (e.g. `HH_SQL_HOST`) can set them under Environment
  with host `mariadb` / port `3306` and `mongodb:27017`, plus the source's credentials from
  `GET /data-sources/{sid}/connection`.
- **Connection cap:** each managed MariaDB user may hold at most `MANAGED_DB_MAX_USER_CONNECTIONS`
  (default 20) connections at once, shared by the app (old and new container overlap during a deploy)
  and Deployer's own data API. Keep the app's pool small (about 5); past the cap MariaDB refuses new
  connections with "User ... has exceeded the 'max_user_connections' resource".

## Co-hosted apps (docs/COHOSTING.md "Websites on both PCs")

`apps.cohost` (admin-only, default false): every deployment that goes live also runs on the project's
co-host devices (job `app.replicate` per device, RPC `apps.deploy` on the device's own worker), and the
app's hostnames move to the separate **apps tunnel** so Cloudflare fails over between PCs. Only one
app per installation can be co-hosted for now (409 `cohost_limit`; COHOSTING.md "Honest limits").
`apps.cohost_share_repo_access` (admin-only, default false) sends the clone token to those devices;
without it a private repository can't be built there. Devices never receive `DEPLOYER_API_KEY` or the
main server's database credentials; with database access they inject `DEPLOYER_DB_*` for their own
local copies. Migration `0010_cohost_apps` adds both columns and `app_replicas` (one row per device).

## Connect a Git repository

The New app dialog starts with **Choose a repository**; everything it fills in stays editable.

1. **Connect GitHub once** (per Deployer user). `POST /v1/integrations/github/connect` returns GitHub's
   authorize URL for the instance's existing GitHub sign-in OAuth app (Instance settings → Sign-in
   apps; no extra app to register) with scopes `repo admin:repo_hook read:user`, using the same state +
   PKCE + browser-nonce machinery and callback (`/v1/auth/oauth/github/callback`) as sign-in, with
   the state's intent `github_connect`. That callback **never signs anyone in or creates a user**: it
   also requires the browser's refresh-token cookie to belong to the user who started the flow
   (`error=github_connect_user_mismatch` otherwise), stores the token with `encrypt_secret` in
   `github_connections` (one per user; never logged or returned) and redirects to the dashboard's
   `/integrations/github/done?ok=1` (or `?error=<code>`), which returns to where the user was.
   `GET /v1/integrations/github` → `{connected, login, scopes, configured}`; with `?check=1` it also asks
   GitHub whether the saved token still works (`rejected`: true when GitHub refuses it, for example after
   the access was revoked; null when GitHub can't be reached), and the dashboard then offers *Reconnect
   GitHub*. Reconnecting replaces the token and keeps the apps linked; the old token is revoked at GitHub
   (`DELETE /applications/{client_id}/token`), because GitHub keeps at most 10 tokens per user, OAuth app
   and scope set and silently revokes the oldest, so tokens left behind would end up revoking the live one.
   Disconnect in Account settings (`DELETE /v1/integrations/github` → `{ok, apps_using_connection,
   message}`) revokes it too. **A refused token** (401) is dropped instead of failing: detect reads a public
   repository anonymously and clones go out without it, so public repositories keep deploying; private
   ones fail until a reconnect. The first refusal logs a warning, writes the audit row
   `github.token_rejected` and opens the `github_connection_rejected` alert until the user reconnects. The
   **GitHub App** (below) avoids user tokens for clones altogether.
2. **Pick a repository** from `GET /v1/integrations/github/repos?q=&page=` (GitHub `/user/repos`,
   affiliation owner + collaborator + organization member, most recently pushed first, 100 per page;
   `q` searches name/description over up to 5 pages; 409 `github_not_connected` without a connection
   or when GitHub rejects the token), or paste any https URL.
3. **Detect**: `POST /apps/detect {repo_url, branch?}` reads the repository through the GitHub API
   (the caller's connection when there is one, otherwise anonymously, so public repositories work
   without connecting): the tree at the branch plus a few small files. It returns a draft that is
   never stored. The rules live in `api/app/services/repo_detect.py` (pure, unit-tested):

   | Found | Suggests |
   |---|---|
   | `Dockerfile` | `dockerfile`, `container_port` from `EXPOSE` (8080 + warning without one) |
   | `package.json` with `next` + `output: 'export'` / `next export` | `static`, output `out` |
   | ... `vite` / `@vitejs/*`, `react-scripts`, `astro`, `@sveltejs/kit` + `adapter-static` (and no `express`/`fastify`/`koa`/`hono`) | `static`, output `dist`, `build`, `dist`, `build` |
   | ... a `start` script or `express`/`fastify`/`next`/`nuxt` | `node`: `npm ci` (`npm install` without a lockfile), `npm run build` when there is a build script, `npm start` (else `npx next start`, Nuxt's `.output/server/index.mjs`, `node <main>`) |
   | `requirements.txt` / `pyproject.toml` with `flask` | `python`, `python -m flask --app <module> run --host 0.0.0.0 --port 8000`; module from `app.py` / `wsgi.py` / `app/__init__.py` (`create_app` or `app =`) |
   | ... `fastapi` | `uvicorn <module>:app --host 0.0.0.0 --port 8000` (`main.py`, `app.py`, `app/main.py`; warns when uvicorn isn't a dependency) |
   | ... `django` / `manage.py` | `python manage.py runserver 0.0.0.0:8000` + a warning that it's a development server |
   | `index.html` without `package.json` | `static`, no build, output `.` |

   pyproject-only Python apps get `pip install --no-cache-dir .` as the install command. Monorepos:
   when the root matches nothing but exactly one first-level directory does, `root_dir` is set to it
   (several: a warning naming them). `env_keys` come from `.env.example` / `.env.sample` /
   `.env.template` (names only, never values); `database_access_suggested` when Python deps include
   `pymysql`/`mysqlclient`/`psycopg`/`pymongo`/`sqlalchemy` or Node deps `mysql2`/`pg`/`mongodb`/
   `mongoose`/`prisma`. Not found / no access: 422 `repo_not_accessible` ("connect GitHub for private
   repositories"); unknown branch: 422 `branch_not_found`. Non-GitHub URLs are not cloned by the API
   (it has no git sandbox): an empty draft with a warning.
4. **Create & deploy** with `use_github_connection: true` (instead of `repo_token`; GitHub URLs only;
   409 `github_not_connected` without a connection). The app stores `github_connection_user_id`
   (the creator); every deploy clones with that user's current token, resolved at deploy time. If the
   connection was removed the deployment fails with "The GitHub connection of <email> was removed;
   reconnect GitHub or add a token in the app's settings". The token is only ever used for github.com
   URLs, and when someone other than the creator changes the app's repository the connection is
   detached (they must supply a token). An explicit `repo_token` wins over the connection. A stored
   `repo_token` is dropped when the repository URL moves to another host without a new token in the
   same request (git would otherwise hand it to that host).
5. **Webhook**: right after create (and on `POST /apps/{id}/webhook/rotate`) Deployer creates or
   updates the repository's `push` webhook (`POST`/`PATCH /repos/{o}/{r}/hooks`, JSON, the app's
   secret) and stores its id in `apps.github_hook_id`; deleting the app removes it, best effort.
   Changing the repository (once the PATCH has passed validation) removes the old repository's hook
   and adds one on the new repository when the connection's owner made the change; anyone else gets
   the warning to add it by hand. Every change of the public URL (`PUT /instance/settings`,
   `POST /instance/remote-access/public-url`) re-points the hooks of all connected apps, so an app
   created before remote access was set up starts deploying on push once it is. When the public URL
   is `localhost` or a private address the hook is skipped and the response carries the warning
   "GitHub can't reach http://localhost:8080 — set up a public URL (Settings → Domains & remote
   access) to deploy on push"; a GitHub error becomes a warning too. The app is created either way and the manual webhook
   instructions in Settings still apply.

Migration `0009_github_connections`: `github_connections (id, user_id unique FK CASCADE,
github_login, github_user_id, token_encrypted, scopes, created_at, updated_at)`, plus
`apps.github_connection_user_id` (FK users, SET NULL) and `apps.github_hook_id`.

## GitHub App (private repositories, no stored token)

An alternative to the per-user connection above, set up once by the instance owner in Account settings →
**GitHub App** (`services/github_app.py`, `routers/github_app.py`). GitHub has no API that creates
fine-grained personal access tokens; a GitHub App gives the same narrow, short-lived access without one.

1. **Create** (manifest flow). `POST /v1/instance/github-app/manifest` (owner; needs an `https://` public
   URL) returns `{post_url, manifest}`; the dashboard posts `manifest` as a form to
   `https://github.com/settings/apps/new?state=<state>`. The manifest asks for `contents: read` and
   `metadata: read`, the `push` event, webhook `<public_url>/v1/hooks/github-app`, redirect
   `<public_url>/v1/integrations/github-app/created` and setup URL `/settings/account?github_app=installed`;
   the App is private. The state is single use, tied to the owner and expires after an hour (setting
   `github_app_manifest_state`).
2. **Store.** GitHub redirects to `GET /v1/integrations/github-app/created?code=&state=`; Deployer trades
   the code at `POST /app-manifests/{code}/conversions` and stores the App's id, slug, private key, client
   secret and webhook secret encrypted in the `github_app` instance setting, then redirects straight to the
   App's install page (`?github_app_error=<code>` back in Account settings on failure).
3. **Install.** The owner picks all or selected repositories on GitHub and comes back to Account settings.
   `GET /v1/instance/github-app` (owner) → `{configured, name, slug, html_url, install_url,
   installations: [{id, account, repository_selection, suspended}], error}`; `DELETE /v1/instance/github-app`
   forgets the App (delete it on GitHub too).

Using it, with nothing stored but the App's key:

- **Clones.** `clone_token` tries, in order: the app's own `repo_token`; for a GitHub URL, a one-hour
  installation token (`GET /repos/{owner}/{repo}/installation`, then
  `POST /app/installations/{id}/access_tokens` with `repositories: [repo]` and `permissions: {contents: read}`,
  signed with a 9-minute RS256 JWT of the App); then the creator's GitHub connection. The token is
  redacted from the deploy log like any other.
- **Private repositories are found by themselves.** `POST .../apps/detect` reads the repository with an
  App token when the App is installed there, so `private` is reported without a connection; when it can't
  read it, the 422 `repo_not_accessible` carries `details.install_url`. `GET /v1/integrations/github`
  reports `app: true`, and `GET /v1/integrations/github/repos` lists the App's repositories (every
  installation, up to 500 each) when the owner has no working connection.
- **Pushes.** One App webhook, `POST /v1/hooks/github-app` (HMAC with the App's webhook secret), deploys
  every app whose `repo_url` is that repository and whose branch was pushed. A push that already started a
  deployment of the same commit in the last 10 minutes (say through the repo's own webhook too) starts
  nothing new (`handle_push`). `ping` and installation events are acknowledged and ignored.
- **Who can use it.** The App reads the owner's repositories, so only apps in projects the instance owner
  owns get its tokens or its pushes, and only the owner sees its repositories; other users keep using their
  own connection or a `repo_token`. Anyone who can create apps in the owner's projects can deploy any
  repository the App is installed on: install it only where that is fine.

## Presets

| `preset` | Build | Run | Port |
|---|---|---|---|
| `static` | `install_command` (default `npm ci` if package.json, `npm install` when there is no package-lock.json), `build_command` (default `npm run build` if package.json has one), output `output_dir` (default: first of `dist`, `build`, `out`, `public`, `.`; falling back to `.` logs a warning that the whole repository is published). Dotfiles and dot-folders (`.git`, `.env`, ...) are removed from the output, except `.well-known`, so they are never served or uploaded to AWS/Firebase | `nginx:1.27-alpine` serving the output with `try_files $uri $uri/ /index.html` | 80 |
| `node` | `node:22-alpine`, `install_command` (default `npm ci`, or `npm install` when there is no package-lock.json), optional `build_command` | `start_command` (default `npm start`), `PORT=3000` | 3000 |
| `python` | `python:3.12-slim`, `pip install -r requirements.txt` | `start_command` (required, e.g. `uvicorn main:app --host 0.0.0.0 --port 8000`) | 8000 |
| `dockerfile` | the repo's `Dockerfile` (`root_dir` relative) | the image's CMD | `container_port` (required) |

The worker writes a generated Dockerfile for the first three presets next to the checkout and
builds with `docker build --progress=plain --pull` (BuildKit), so the build itself is sandboxed in
BuildKit; the user's build commands run inside the build image, never on the host.
Every git/docker command has a hard deadline (clone/fetch 10 min, build/push 45 min, most others
2 min) enforced by a watchdog that kills the process group even when it prints nothing, so a
stalled clone or a build command that never exits (e.g. `npm start`) fails the deploy instead of
holding a worker runner. The same watchdog checks the job's cancel flag every 2 s, so **Cancel**
also stops a running clone, build or push.

Environment: `apps.env_encrypted` (JSON object, `encrypt_json`), values shown masked in the
dashboard and revealable by admins. Always injected: `PORT`, `DEPLOYER_URL` (public URL + `/v1`),
`DEPLOYER_PROJECT_ID`; when `apps.api_key_id` is set, `DEPLOYER_API_KEY` (decrypted from
`api_keys.secret_encrypted`; a key without a stored secret cannot be attached). Names matching
`DOCKER_*`, `LD_*` or `PATH` (any case) are rejected with 422 and never passed to a container: `docker
run -e KEY` reads the value from the worker's own environment, so they would configure the worker's
docker CLI (A-135).

## Data model (migration `0006_apps_deployments`)

| Table | Columns |
|---|---|
| `apps` | `id`, `project_id` FK CASCADE idx, `name` 120, `slug` 63 (unique per project, DNS-safe), `repo_url` 500 (https only), `branch` 120 (default `main`), `root_dir` 200 (default `.`), `preset` (`static|node|python|dockerfile`), `install_command`, `build_command`, `start_command`, `output_dir`, `container_port` int nullable, `env_encrypted` Text, `repo_token_encrypted` Text nullable (GitHub token for private repos; never logged), `webhook_secret_encrypted` Text, `api_key_id` FK api_keys SET NULL, `port` int unique (8100–8199), `live_deployment_id` String(36) nullable, `created_by_id`, `created_at`, `updated_at`; `database_access` Boolean NOT NULL default false (migration `0007`, see "Database access") |
| `deployments` | `id`, `app_id` FK CASCADE idx, `job_id` FK jobs SET NULL, `status` (`queued|building|deploying|live|failed|cancelled|superseded`), `trigger` (`manual|webhook|rollback|github|env`), `commit_sha` 40 nullable, `commit_message` 200 nullable, `branch`, `image_tag` 200 nullable, `container_name` 100 nullable, `log` Text (capped 1 MB, tail kept), `error` Text nullable, `created_by_id`, `created_at` idx, `started_at`, `finished_at`, `rollback_of` String(36) nullable |
| `domains` | + `app_id` FK apps CASCADE nullable; the existing `target_type` gains the value `app` |

`live` means "currently routed"; when a newer deployment goes live the previous one becomes
`superseded`. A rollback builds nothing: it re-runs the old `image_tag` as a new deployment with
`trigger=rollback`, `rollback_of=<old id>`. App containers run with `--pull never`: if that image
was removed in the meantime the rollback fails with "The image was removed; redeploy instead"
rather than looking for `deployer-app/<id>` on Docker Hub.

## Jobs

- `app.deploy` (params `{deployment_id}`): clone (`git clone --depth 1 --branch
  <branch> <url>` with the token in the URL via a credential helper env, never argv, never the log;
  or `git fetch` of a given sha for webhook deploys), record `commit_sha`/`commit_message`, build,
  run, health wait, route, stop old, prune images. Progress messages: `Cloning`, `Building`,
  `Starting`, `Routing`, `Cleaning up`. Cancel between steps via `ctx.check_cancelled()`, and inside a running git/docker command via the `_run` watchdog. One active
  deploy per app (`jobs.active_job(key=app_id)`), a second request while one runs is queued behind
  it (status `queued`).
- `app.remove` (`{app_id, slug}`): stop/remove containers and images, delete the Caddy file, reload —
  enqueued by `DELETE /apps/{id}`, which first removes the app's domains (DNS + ingress, synchronously
  like `DELETE /instance/remote-access/cloudflare/hostnames/{id}`), cancels active deployments and
  deletes the row (deployments and domains cascade).
- `app.route` (`{app_id}`): rewrite the app's Caddy file for its live deployment (or remove it) and
  reload — enqueued when an app hostname is added or removed (co-hosted apps also re-send their routes
  to the co-host devices).
- `app.replicate` (`{app_id, device_id}`, co-hosted apps): builds and runs the live deployment on one
  co-host device (docs/COHOSTING.md); enqueued when a deployment goes live and by the scheduler sweep.
- Scheduler: every tick, containers labelled `deployer.app` whose app or deployment no longer exists
  (or is not `deploying`/`live`) are removed, Caddy files of deleted apps are deleted, `queued`
  deployments without a job get one when no deploy of their app is active, and `queued`/`building`/
  `deploying` deployments whose job ended or vanished without closing them (a worker crash, reboot or
  power cut: `jobs.recover_stale` fails only the job) are closed as `failed`/`cancelled`, their
  half-started container removed and the app's next deployment started. **Cancel** on such a
  deployment closes it at once. Containers
  labelled `deployer.cohost_app` and `cohost-*.caddy` files (copies a co-host device runs for its main
  Deployer) are left alone.

## API (`/v1/projects/{pid}`)

| Method | Path | Role | Body / Query | Response |
|---|---|---|---|---|
| GET | `/apps` | viewer+ | – | `App[]` |
| POST | `/apps/detect` | developer+ | `{repo_url, branch?}` | draft `{name, repo_url, branch, root_dir, preset, install_command, build_command, start_command, output_dir, container_port, env_keys, database_access_suggested, detected: [{what, from}], warnings, private}`, never stored ("Connect a Git repository") |
| POST | `/apps` | developer+ | `{name, repo_url, branch?, root_dir?, preset, install_command?, build_command?, start_command?, output_dir?, container_port?, env?: {k:v}, repo_token?, use_github_connection?, api_key_id?, database_access?, cohost?, cohost_share_repo_access?, target?, cloud_connection_id?, cloud_secrets?, confirm_billing?}` (a cloud `target` needs admin+ and `confirm_billing: true`, else `422 billing_not_confirmed`, CLOUD.md) | `App & {warnings: string[]}` (201); allocates `port`, generates `webhook_secret`; `database_access: true` and `api_key_id` need admin+ (the key's secret goes into the container); `use_github_connection` clones with the creator's GitHub connection and adds the webhook |
| GET | `/apps/{id}` | viewer+ | – | `App` |
| PATCH | `/apps/{id}` | developer+ | partial of the above, or `env_set: {k:v}` / `env_unset: [k]` to change some variables and keep the rest ([CLI.md](CLI.md); not with `env`) (`repo_token: null` clears; turning `database_access` on needs admin+, 403 `forbidden`; changing `cohost` / `cohost_share_repo_access` needs admin+; attaching or changing `api_key_id`, and changing `repo_url` while a key is attached, need admin+, 403 `forbidden` (anyone who edits may detach the key); `cloud_secrets` (keep the variables in the cloud secret store, CLOUD.md "G1") needs admin+ and, to switch on, `confirm_billing: true`) | `App & {teardown_job_id, build_job_id, env_deployment_id, warnings}` (`env_deployment_id`: on App Runner / Cloud Run a changed `env` / `database_access` / `cloud_secrets` republishes the live version at once, CLOUD.md "G1") (changes apply on the next deploy; `warnings`: a repository change whose GitHub webhook could not be moved; `cohost` moves the hostnames between tunnels at once and starts the co-host copies of the live deployment) |
| DELETE | `/apps/{id}` | admin+ | – | `{job_id, teardown_job_id, warnings}` (`app.remove`; `app.cloud_teardown` for cloud targets, else null; the app's Cloudflare hostnames are removed best effort: with Cloudflare unreachable or the token revoked the app is still deleted and `warnings` names each DNS record to delete by hand) |
| GET | `/apps/{id}/env` | admin+ | – | `{env: {k:v}}` plain values (audit `app.env.reveal`) |
| GET | `/apps/{id}/webhook` | developer+ | – | `{url, secret}` — url `<public_url>/v1/hooks/github/{app_id}`; audit `app.webhook.reveal` |
| POST | `/apps/{id}/webhook/rotate` | developer+ | – | `{url, secret, hook_active, warnings}` (also updates the GitHub hook of a connected app) |
| POST | `/apps/{id}/deploy` | developer+ | `{branch?}` | `Deployment` (202); an app that builds on GitHub Actions: `{github_actions: true, status: "dispatched", runs_url}` (CLOUD.md "C3") |
| PUT | `/apps/{id}/build` | admin+ | `{location: "pc"\|"github", confirm_billing?}` | `App & {job_id}` - where a cloud app builds (CLOUD.md "C3") |
| GET | `/apps/{id}/github-runs` | viewer+ | – | `{runs, runs_url}` - the GitHub Actions runs (CLOUD.md "C3") |
| GET | `/apps/{id}/deployments?limit=20&before=<deployment id>` | viewer+ | – | `{deployments: Deployment[] (log omitted), has_more}`; next page: `before` = the last row's id |
| GET | `/apps/{id}/deployments/{dep}` | viewer+ | `?log=1` includes the log | `Deployment` |
| POST | `/apps/{id}/deployments/{dep}/cancel` | developer+ | – | `Deployment` |
| POST | `/apps/{id}/deployments/{dep}/rollback` | developer+ | – | `Deployment` (202, new one) |
| GET | `/apps/{id}/logs?tail=200&device_id=` | viewer+ | – | `{lines: string[], container}` — the last `tail` (≤ 500) lines the worker copied from `docker logs` of the live container into Redis (see below); `container` is the live container name or null. With `device_id`: the co-host copy's logs, read from that device (`apps.logs`; 503 `device_offline`) |
| POST | `/apps/{id}/domains` | admin+ (uses the instance owner's Cloudflare link; 409 `not_linked`) | `{hostname, overwrite?}` | `Domain` (same rules as REMOTE_ACCESS.md, `target_type: app`, `app_id`; zone resolved from the hostname) |
| DELETE | `/apps/{id}/domains/{domain_id}` | admin+ | – | `{ok}` (cloud targets: `{ok, warnings}`) |
| POST | `/apps/{id}/domains/{domain_id}/check` | admin+ | – | `{job_id}` - cloud targets: look for the DNS records / validation again (CLOUD.md "Custom domains") |

Webhook (no auth header): `POST /v1/hooks/github/{app_id}` with GitHub's `X-Hub-Signature-256`
(HMAC-SHA256 of the raw body with the app's secret, constant-time compare; 401 `bad_signature`
otherwise), `X-GitHub-Event: ping` → 200 `{ok}`; `push` for `refs/heads/<branch>` → 202
`{deployment_id}` (`trigger=webhook`, `commit_sha`, first line of the head commit message); other
branches/events → 200 `{ignored: true}`. Coalescing: a push while a deployment is still `queued`
for the same app replaces its commit instead of adding another. Rate limit 6/min per app (signed
deliveries only, checked after the signature so junk cannot block real pushes; 429 `rate_limited`). Unknown app → 404. When the
instance owner has disabled the project owner's account → 403 `account_disabled`. Bodies over
5 MB → 413 `payload_too_large`; an `after` that is not a 40-hex sha deploys the branch head instead.
Pushes of an app that builds on GitHub Actions are ignored (its workflow deploys them); that workflow's run
reports (`X-GitHub-Event: deployer_build`) are authenticated with GitHub's OIDC token instead of the HMAC
(CLOUD.md "C3").

Runtime logs: the API has no Docker access. `GET /apps/{id}/logs` enqueues nothing; instead the
worker keeps the last 500 lines of each live container in Redis (`apps:logs:<app_id>`, a capped
list refreshed by a `docker logs --since` poll every 10 s in the scheduler) and the API reads that.

Build log: while a deployment runs, the worker appends new lines to Redis (`deploy-log:<deployment_id>`)
every 2 s and `GET .../deployments/{dep}?log=1` serves that copy. The `deployments.log` row is saved
only at each step, every 15 s and when the job ends (then the Redis copy is deleted): every UPDATE
rewrites the whole log (up to 1 MB) into MariaDB's ROW binlog, so saving it every 2 s bloated it.

```ts
type App = { id; project_id; name; slug; repo_url; branch; root_dir; preset; install_command; build_command;
  start_command; output_dir; container_port: number|null; env_keys: string[]; has_repo_token: boolean;
  api_key_id: string|null; database_access: boolean;
  cohost: boolean; cohost_share_repo_access: boolean;                  // docs/COHOSTING.md
  replicas: {device_id; device_name; online: boolean; status: "pending"|"building"|"live"|"failed"|"stopped";
             deployment_id; error; last_seen_at}[];
  github: {connected_by_email: string; hook_active: boolean} | null;  // "Connect a Git repository"
  port: number; local_url: string|null; urls: string[]; live_deployment: Deployment|null;
  target: "local"|"aws_static"|"aws_app"|"firebase_hosting"|"firebase_app"; cloud_connection_id: string|null;
  cloud: {provider; connection_name; url: string|null; resources: string[]} | null;   // docs/CLOUD.md
  build: {location: "pc"} | {location: "github"; status; message; job_id; repo; workflow_path; workflow_url;
          runs_url; reports};                                            // docs/CLOUD.md "C3"
  domains: Domain[]; created_at; updated_at };
type Deployment = { id; app_id; status; trigger /* manual|webhook|rollback|github|env (CLOUD.md "G1": variables changed, the live version republished) */; commit_sha; commit_message; branch; image_tag; created_at;
  started_at; finished_at; error; rollback_of; log?: string; job_id; target_url: string|null };
```

`local_url` is `http://localhost:<port>`, or the public URL's host with the port when that host is a
LAN IP or local name (a public/Cloudflare host is never used: the tunnel doesn't carry app ports). The
dashboard labels it "On this PC". `urls` adds `https://<hostname>` per active app domain.

Export/import: `apps` (with `env` decrypted, `repo_token` decrypted, `webhook_secret`
decrypted — re-encrypted on import; `port` and `live_deployment_id` omitted) and `domains` with
`target_type: app`; deployments are not exported. The importing instance allocates fresh ports and
does not deploy automatically. An instance import keeps app ids and their hostnames (same
Cloudflare link); a projects import gives apps new ids (`api_key_id` remapped to the imported key) and
skips app hostnames, because their DNS records and tunnel ingress belong to the source instance —
add the hostname again on the new one.

## Dashboard — project tab **Deploys**

- Apps list (name, preset, branch, live status dot, local URL, last deploy relative time) → app page.
- **New app** dialog, step 1 *Choose a repository*: the connected GitHub account's repositories
  (search, private badge, default branch, last push) or *Connect GitHub* (explains the access it asks
  for), plus "paste a repository URL" and "configure by hand". Step 2: the detected settings
  ("Detected: Flask app (requirements.txt, app/__init__.py)", warnings) in the usual fields (name,
  repository URL + branch, preset with per-preset fields, root directory), environment variables
  pre-seeded with the `.env.example` keys (empty values highlighted "fill in"), database access
  pre-ticked when suggested (admins; others see the suggestion), attach an API key, **Create & deploy**.
  Repositories picked through the connection have no token field; *Use a token instead* switches to the
  manual path ("private repository" + step-by-step fine-grained token instructions).
- Account settings: *Repository access*, "GitHub: connected as <login>" + **Disconnect**.
- App page: header with live badge, URL links, **Deploy now** / **Cancel**; deployments table
  (status, trigger, commit, when, duration; **Rollback** on old successful ones); build log panel that
  follows the running deployment (poll `?log=1` every 2 s while building/deploying, then stop);
  **Runtime logs** panel (tail, refresh); **Settings** (edit everything, env values masked with
  reveal for admins, webhook URL + secret reveal/rotate with GitHub instructions: repo → Settings →
  Webhooks → payload URL, content type `application/json`, secret, "Just the push event"); **Domains**
  (add hostname when Cloudflare is linked, else a link to Settings → Domains & remote access); **Delete app** (confirm).
- Overview tab quick link "Deploys"; the `deploy-website` skill offers "this Deployer instance" as a
  target.

## Tests

API: model/migration, slug/port allocation, CRUD + roles, env reveal audit, webhook signature
(good/bad/ping/other branch/coalescing/rate limit), deploy job with a fake Docker runner
(clone/build/run/health/route/stop sequence, failure leaves the old container, cancel, rollback
reuses the image), Caddy file rendering, orphan cleanup, export/import round-trip; an integration
test that builds a one-file static site is skipped unless `DEPLOYER_TEST_DOCKER=1`.
Dashboard: slug preview, env editor parsing (`.env` paste), deployment status mapping, URL builders.
Connect a Git repository: `tests/test_repo_detect.py` (every rule, a HawkerHub-shaped Flask fixture,
monorepos, env keys) and `tests/test_github_integration.py` (connect flow and same-user check,
repo listing, detect, create with a connection: clone token, webhook create/rotate/delete, localhost
warning, removed connection, migration) against a fake GitHub; dashboard repo filter, draft mapping
and env seeding in `deploys.test.ts`.

## App disks (a size-capped data folder)

An app keeps nothing between deploys except in the project's databases. An app that runs its own database
inside its container (HawkerHub's MariaDB + MongoDB) can get one folder that survives redeploys and has a
hard size limit: set the variable `DEPLOYER_DISK=/data` (an absolute folder) and the deploy mounts the Docker
volume `deployer-disk-<app id>` there. The name comes from the app, so an app can only mount its own disk.
Without the volume the deploy fails with that name: Deployer never lets such an app write into its
container unbounded. The instance owner creates the volume once, on the server, as a fixed-size
filesystem (Docker can't cap a folder on ext4 by itself):

```bash
APP=<app id>; SIZE=1536M; IMG=/srv/deployer-disks/$APP.img; MNT=/srv/deployer-disks/$APP
sudo mkdir -p "$MNT" && sudo truncate -s $SIZE "$IMG" && sudo mkfs.ext4 -q "$IMG"
echo "$IMG $MNT ext4 loop,nofail 0 2" | sudo tee -a /etc/fstab && sudo mount "$MNT"
docker volume create --driver local --opt type=none --opt o=bind --opt device="$MNT" deployer-disk-$APP
```

When the filesystem is full, writes fail inside the app (its databases report "disk full"); the server's
own disk is never touched. `df -h /srv/deployer-disks/<app id>` shows the usage.
