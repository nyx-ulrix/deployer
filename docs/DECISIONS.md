# Architecture decision records

The decisions that shape Deployer, with what each one costs. They were written up on 24 December 2026 from the code, the documentation and the commit history. Dates are when each change landed.

| # | Decision | Status |
|---|---|---|
| [1](#adr-1-one-http-api-as-the-only-control-plane) | One HTTP API as the only control plane | Accepted |
| [2](#adr-2-free-docker-engine-in-wsl2-by-default) | Free Docker Engine in WSL2 by default | Accepted |
| [3](#adr-3-only-the-worker-can-use-docker) | Only the worker can use Docker | Accepted |
| [4](#adr-4-mariadb-holds-the-jobs-redis-only-wakes-the-worker) | MariaDB holds the jobs, Redis only wakes the worker | Accepted |
| [5](#adr-5-reach-the-pc-through-an-outbound-tunnel) | Reach the PC through an outbound tunnel | Accepted |
| [6](#adr-6-replace-an-app-only-after-the-new-version-answers) | Replace an app only after the new version answers | Accepted |
| [7](#adr-7-give-apps-and-shells-their-own-networks) | Give apps and shells their own networks | Accepted |
| [8](#adr-8-run-mongodb-shell-code-in-a-container-with-no-secrets) | Run MongoDB shell code in a container with no secrets | Accepted |
| [9](#adr-9-encrypt-secrets-with-one-key-kept-outside-the-database) | Encrypt secrets with one key kept outside the database | Accepted |
| [10](#adr-10-never-link-sign-in-accounts-automatically) | Never link sign-in accounts automatically | Accepted |
| [11](#adr-11-host-in-the-users-own-cloud-account-with-billing-off) | Host in the user's own cloud account, with billing off | Accepted |
| [12](#adr-12-run-database-migrations-before-the-api-starts) | Run database migrations before the API starts | Accepted |
| [13](#adr-13-sign-in-on-headless-servers-with-a-code) | Sign in on headless servers with a code | Accepted |
| [14](#adr-14-keep-two-daily-snapshots-and-make-point-in-time-recovery-opt-in) | Keep two daily snapshots and make point-in-time recovery opt-in | Accepted |
| [15](#adr-15-use-a-github-app-with-short-lived-tokens) | Use a GitHub App with short-lived tokens | Accepted |
| [16](#adr-16-make-on-demand-apps-opt-in) | Make on-demand apps opt-in | Accepted, replaces on demand by default |

## ADR 1: One HTTP API as the only control plane

**16 September 2026**

- **Context.** The dashboard, GitHub webhooks, scripts and AI agents all need to change the same things.
- **Decision.** They all call one FastAPI service. Nothing outside the platform talks to its MariaDB, MongoDB or Redis directly. The MCP tools apply at least the role of the endpoint they wrap.
- **Consequences.** Sign-in, roles and audit logging are written once. In return, every new feature needs an endpoint first, and the API is a single point of failure for managing the platform. Apps that are already running don't depend on it, except to wake an on-demand app.

## ADR 2: Free Docker Engine in WSL2 by default

**18 September 2026**

- **Context.** On Windows, Docker Desktop needs a paid subscription in larger organisations. Its socket files also broke after sleep and wake on some PCs.
- **Decision.** Install the open-source Docker Engine in its own WSL2 distro named `deployer`. Docker Desktop and an existing Docker remain choices.
- **Consequences.** There are no licence conditions, and Deployer survives sleep. In return, the project maintains its own engine setup, port forwarding for the local network and a keep-alive task. WSL distros belong to one Windows account, so Deployer runs only while that account is signed in. Moving between runtimes needs an export and a restore.

## ADR 3: Only the worker can use Docker

**23 September 2026**

- **Context.** Building and starting apps needs the Docker socket, and whoever controls that socket controls the machine's containers.
- **Decision.** Mount the socket in the worker only. The API takes requests from the internet, has no socket and runs unprivileged. It asks the worker for work through jobs.
- **Consequences.** A flaw in the API doesn't directly give control of Docker. In return, the worker must be trusted completely, and even small actions such as rewriting an app's route go through a job. [SECURITY.md](../SECURITY.md) describes this trust.

## ADR 4: MariaDB holds the jobs, Redis only wakes the worker

**17 September 2026**

- **Context.** Backups and deployments run for minutes and must survive a crash or a lost message.
- **Decision.** Store every job as a row in MariaDB. Redis carries only the job's ID, a heartbeat and a cancel flag. A worker claims a job with one atomic update, and a scheduler sends old queued jobs again.
- **Consequences.** Losing a Redis message is harmless, and a duplicate does nothing. In return, the project maintains its own small job system (`api/app/services/jobs.py`). A job that dies part-way is marked failed, not resumed.

## ADR 5: Reach the PC through an outbound tunnel

**17 September 2026, HTTP/2 by default from 23 September 2026**

- **Context.** A home PC sits behind a router and often has no fixed address.
- **Decision.** Create a Cloudflare Tunnel in the owner's own account. The PC opens the connection outwards. It uses HTTP/2 over TCP 443, because the QUIC default failed on networks that drop its UDP port.
- **Consequences.** There is no port forwarding and no certificate to manage. In return, public access depends on Cloudflare and a domain there, and long requests are cut off at about 100 seconds, so exports and imports run as background jobs.

## ADR 6: Replace an app only after the new version answers

**23 September 2026**

- **Context.** A failed build or a crash on start must not take a working site down.
- **Decision.** Build and start the new container next to the old one, wait for it to answer, switch Caddy's route and then stop the old one. Each app has its own Caddy file and keeps one port from 8100 to 8199 for life. Images of the last five successful deployments are kept for rollback.
- **Consequences.** A failed deployment changes nothing for visitors, and a rollback needs no build. In return, both versions use memory for a short time, and one installation can serve at most 100 local apps.

## ADR 7: Give apps and shells their own networks

**29 September 2026**

- **Context.** The audit found that deployed apps shared a Docker network with the API (finding A-019).
- **Decision.** Put apps on a network shared only with Caddy and the worker. The databases sit on an internal network with no internet access. An app joins a separate database network only when an admin turns on *Database access*.
- **Consequences.** An app reaches the API only through Caddy, like any other client. In return, there are more networks to understand and test. [The network diagram](ARCHITECTURE.md#compose-services-and-the-docker-networks-they-join) shows them all.

## ADR 8: Run MongoDB shell code in a container with no secrets

**1 October 2026**

- **Context.** The query console runs real `mongosh`, which can execute any JavaScript. It first ran inside the API container, next to the platform's secrets (finding A-001).
- **Decision.** Run it in a `query-shell` container with no Deployer environment, volumes or Docker socket, few capabilities and resource limits. Each run gets its own user ID, and its files are wiped afterwards.
- **Consequences.** Code typed in the console can't read platform secrets. In return, there is one more container to run, with its own memory limit (512 MB by default).

## ADR 9: Encrypt secrets with one key kept outside the database

**16 September 2026**

- **Context.** Deployer stores OAuth secrets, database passwords, cloud keys and app variables.
- **Decision.** Encrypt them with AES-256-GCM, using a `MASTER_KEY` that is generated during installation and kept in `.env`.
- **Consequences.** A copy of the database alone doesn't reveal the secrets. In return, losing `.env` makes them unreadable, so owners must keep a copy of that file elsewhere.

## ADR 10: Never link sign-in accounts automatically

**16 September 2026**

- **Context.** A Google or GitHub account can have the same email address as an existing password account.
- **Decision.** Refuse that sign-in and ask the person to sign in the usual way first. They can then link the provider in *Settings → Account*.
- **Consequences.** Controlling a matching email address at another provider isn't enough to take over an account. In return, some people meet an extra step the first time.

## ADR 11: Host in the user's own cloud account, with billing off

**29 September 2026, permissions boundary added 2 October 2026**

- **Context.** Apps on a home PC stop when it is off. Cloud hosting solves that but can cost money.
- **Decision.** Let the owner connect their own AWS or Firebase account. Every action that can be billed is off by default and needs an explicit confirmation. Roles that Deployer creates in AWS carry a permissions boundary.
- **Consequences.** The project runs no servers and handles no payments. In return, setup needs cloud permissions, and each provider has its own code to maintain. The cloud features have been tested against fakes, not live accounts.

## ADR 12: Run database migrations before the API starts

**2 October 2026**

- **Context.** On an old PC, a large migration could outlast the API's health check and make an update fail.
- **Decision.** Run migrations in a separate `migrate` container with no time limit. The API starts after it succeeds.
- **Consequences.** Slow migrations no longer break updates. In return, the dashboard isn't available until the migration finishes. MariaDB can't roll back schema changes, so each step must be safe to run twice.

## ADR 13: Sign in on headless servers with a code

**26 October 2026**

- **Context.** A headless server has no browser, and typing a password into a remote terminal is a poor alternative.
- **Decision.** `deployer login` prints a link and a code. The user approves it on any device, and the terminal receives a token that can be revoked. Secrets can also be typed on a page instead of in the terminal.
- **Consequences.** Everyday work needs no browser or `sudo` on the server. In return, the server needs a public address, or `sudo deployer login --local`. A stolen token acts as its user until it is revoked, although it can't approve other logins or change the password.

## ADR 14: Keep two daily snapshots and make point-in-time recovery opt-in

**27 October 2026, replaces hourly snapshots with longer retention**

- **Context.** The first design took hourly snapshots and archived database logs for every database. Deployer targets PCs with 10 GB of free disk.
- **Decision.** Take one snapshot a day and keep the newest two. Turn on point-in-time recovery for each database that needs it. Safety snapshots before risky actions stay on.
- **Consequences.** Backups use much less disk and work. In return, a database without point-in-time recovery can lose up to a day of changes. [BACKUPS.md](BACKUPS.md) lists every default.

## ADR 15: Use a GitHub App with short-lived tokens

**1 November 2026**

- **Context.** The earlier GitHub connection stored an OAuth token that could reach every repository its user could.
- **Decision.** Let the owner create their own GitHub App in two clicks. Each clone uses a token for one repository that lasts an hour.
- **Consequences.** No long-lived repository token is needed, and one webhook covers every repository. In return, there is more setup code. The OAuth connection is still supported, so there are two paths to maintain.

## ADR 16: Make on-demand apps opt-in

**20 December 2026, replaces on demand by default from 18 December 2026**

- **Context.** On-demand apps start when someone visits and stop after 10 idle minutes, so a small PC can host many demos. As the default, this also stopped apps that had always run.
- **Decision.** Apps run all the time unless they set `DEPLOYER_ON_DEMAND=1`. After an update, the worker restarts apps that an older version had stopped.
- **Consequences.** Bots and scheduled apps keep running without a setting. In return, owners must choose which demos may sleep, and always-on apps don't count towards the limit of five running on-demand apps.
