# Deployer

**A self-hosted Supabase and Vercel for an ordinary Windows PC or Linux server.**

[Download](https://github.com/nyx-ulrix/deployer/releases/latest) · [Setup guide](docs/SETUP.md) · [Features](docs/FEATURES.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Decisions](docs/DECISIONS.md) · [Development](docs/DEVELOPMENT.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

[![CI](https://github.com/nyx-ulrix/deployer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/nyx-ulrix/deployer/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/nyx-ulrix/deployer)](https://github.com/nyx-ulrix/deployer/releases/latest)
[![MIT licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)
![Python 3.12](https://img.shields.io/badge/Python_3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React_19-087EA4?logo=react&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![MariaDB](https://img.shields.io/badge/MariaDB_11-003545?logo=mariadb&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB_8-47A248?logo=mongodb&logoColor=white)

Small projects often need a database, a place to deploy and a web address, and end up spread over several hosted services. Deployer puts them on one computer you already own, even an old one. A one-click Windows installer or a single Linux command sets it up. You and your collaborators then create databases, push code to deploy it, and reach everything from any device through your own domain.

Every installation is independent. Deployer ships with no API keys, OAuth apps or accounts from its authors, and nothing is sent back to them.

![The Deploys tab: an app with its live deployment, build log and runtime log](docs/media/dashboard-deploys.jpg)

[Watch a 27-second tour of the dashboard](docs/media/dashboard-tour.mp4)

## Contents

[Features](#features) · [Screenshots](#screenshots) · [Skills demonstrated](#skills-demonstrated) · [Architecture at a glance](#architecture-at-a-glance) · [Data flow](#data-flow) · [Engineering trade-offs](#engineering-trade-offs) · [Tech stack](#tech-stack) · [Documentation](#documentation) · [Requirements](#requirements) · [Install](#install) · [Configuration](#configuration) · [Testing](#testing) · [Deployment and releases](#deployment-and-releases) · [Known limits](#known-limits) · [Project structure](#project-structure) · [Troubleshooting](#troubleshooting) · [Roadmap](#roadmap)

## Features

| Area | What you can do |
|---|---|
| Databases | Create MariaDB and MongoDB databases for each project, or attach external ones. Browse data and view ER diagrams across both. |
| Queries | Run SQL and `mongosh` in the browser, save notebooks and look back through the query log. |
| Data API | Give apps a project key to read and write rows and documents over HTTP. |
| Push to deploy | Connect a GitHub repository and deploy each push, with logs, rollbacks and no downtime during the swap. |
| On-demand apps | Let chosen demos sleep when idle and start when someone visits. |
| Remote access | Open the dashboard and apps on your own domain through Cloudflare, with no port forwarding. |
| Backups | Keep daily encrypted snapshots, and turn on recovery to any point in the last 7 days. |
| Collaboration | Invite people with roles, sign in with a password, Google or GitHub, and see an audit log. |
| Several computers | Run databases on spare PCs, or keep live copies on a collaborator's PC. |
| Cloud hosting | Run chosen apps and databases on your own AWS or Firebase account. |
| Automation | Manage everything from the `deployer` command line or an AI agent over MCP. |
| Monitoring | Watch the host, containers and API, and send alerts to a webhook. |

[Every feature in detail](docs/FEATURES.md)

## Screenshots

| Monitoring: host, containers and API traffic | Schema viewer: ER diagram across SQL and NoSQL |
|---|---|
| ![Monitoring](docs/media/dashboard-monitoring.jpg) | ![Schema viewer](docs/media/dashboard-schema.jpg) |
| **Query console** | **On-demand app waking up** |
| ![Query console](docs/media/dashboard-query.jpg) | ![Starting page](docs/media/ondemand-starting.png) |
| **All on-demand slots in use** | |
| ![Slots full page](docs/media/ondemand-full.png) | |

## Skills demonstrated

| Skill | Where to see it |
|---|---|
| Backend design | A FastAPI service split into [routers](api/app/routers) and [services](api/app/services), with [Alembic migrations](api/migrations/versions) |
| Job systems | [`jobs.py`](api/app/services/jobs.py) claims jobs atomically and recovers from lost messages and crashed workers |
| Containers and networking | [`docker-compose.yml`](deploy/docker-compose.yml) separates apps, databases and the API into networks with memory limits |
| Deployment automation | [`app_runner.py`](api/app/services/app_runner.py) builds, health-checks and swaps apps, and rolls them back |
| Application security | [`crypto.py`](api/app/crypto.py) encrypts secrets. [SECURITY.md](SECURITY.md) and a [198-finding audit](docs/AUDIT_REPORT.md) record the risks and fixes. |
| Data recovery | [`backup_engine.py`](api/app/services/backup_engine.py) takes encrypted snapshots and replays database logs to a chosen time |
| Working with low resources | [`ondemand.py`](api/app/services/ondemand.py) starts, stops and limits apps by visitor traffic |
| Frontend engineering | The [dashboard](dashboard/src/features) uses React, TypeScript, TanStack Query and React Flow, with Vitest tests |
| Installers | [PowerShell](installer/install.ps1), a [C# setup app](installer/windows) and [Bash with systemd](installer/install.sh) |
| CI and releases | [`ci.yml`](.github/workflows/ci.yml) tests against real databases and installs on fresh Linux machines. [`release.yml`](.github/workflows/release.yml) publishes images and installers. |

## Architecture at a glance

```mermaid
flowchart LR
    Browser["Browser on this PC, or the LAN once opened"] -->|"port 8080, apps on 8100-8199"| caddy
    Internet["Anyone on the internet"] -->|"https, your domain or a quick-tunnel URL"| CF["Cloudflare tunnel"]
    CF --> tunnel
    subgraph PC["The owner's Windows PC or Linux server"]
        subgraph WSL["Docker (in a WSL distro on Windows)"]
            caddy --> dashboard
            caddy -->|"/v1"| api
            tunnel --> caddy
            caddy --> apps["Deployed app containers"]
            api --> mariadb
            api --> mongodb
            api --> redis
            api --> queryshell["query-shell"]
            migrate -.->|"runs first"| api
            worker --> redis
            worker --> mariadb
            worker -->|"builds and runs"| apps
        end
    end
    api <-->|"webhooks, sign-in, Actions"| GitHub
    api -->|"OAuth sign-in"| Google
    api -.->|"optional"| AWS["AWS account"]
    api -.->|"optional"| Firebase["Firebase account"]
    worker -->|"clones repos"| GitHub
    worker -.->|"cloud deploys"| AWS
    worker -.->|"cloud deploys"| Firebase
    Hosts["Other host PCs"] -->|"co-hosting, via the tunnel or LAN"| caddy
```

Everything runs as Docker containers. Caddy is the single front door, with the dashboard and API behind it. The worker builds and runs deployed apps and background jobs. The computer itself uses port 8080, and the local network can too if the owner allows it. The internet reaches Deployer only through an optional Cloudflare tunnel. Outside services all use the owner's own accounts.

The [architecture guide](docs/ARCHITECTURE.md) covers each network, table and service.

## Data flow

What happens when someone pushes code:

```mermaid
flowchart LR
    PUSH["Push to GitHub"] -->|"signed webhook"| API["API checks<br/>the signature"]
    API --> JOB[("Job row in MariaDB")]
    API -.->|"wake-up"| REDIS["Redis"]
    REDIS -.-> W["Worker claims the job"]
    JOB --> W
    W --> B["Clone and build"]
    B --> S["Start the new container"]
    S --> H{"Does it answer?"}
    H -->|"yes"| SWAP["Caddy sends visitors<br/>to the new version"]
    H -->|"no"| KEEP["The old version<br/>stays live"]
```

[Flowcharts for sign-in, queries, backups, co-hosting, cloud and installation](docs/FLOWS.md)

## Engineering trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| [Free Docker Engine in WSL2](docs/DECISIONS.md#adr-2-free-docker-engine-in-wsl2-by-default) | No licence conditions, and it survives sleep | Runs only while the installing Windows account is signed in |
| [Only the worker can use Docker](docs/DECISIONS.md#adr-3-only-the-worker-can-use-docker) | A flaw in the API doesn't directly give control of Docker | The worker must be fully trusted |
| [Jobs stored in MariaDB](docs/DECISIONS.md#adr-4-mariadb-holds-the-jobs-redis-only-wakes-the-worker) | A lost Redis message does no harm | The project maintains its own job system |
| [Outbound tunnel](docs/DECISIONS.md#adr-5-reach-the-pc-through-an-outbound-tunnel) | No port forwarding or certificates | Public access depends on Cloudflare |
| [Swap apps after a health check](docs/DECISIONS.md#adr-6-replace-an-app-only-after-the-new-version-answers) | A failed deployment changes nothing for visitors | Both versions use memory for a short time |
| [Two daily snapshots by default](docs/DECISIONS.md#adr-14-keep-two-daily-snapshots-and-make-point-in-time-recovery-opt-in) | Fits small disks | Up to a day of changes at risk unless recovery is turned on |

All sixteen are in the [decision records](docs/DECISIONS.md).

## Tech stack

| Layer | Technology |
|---|---|
| API and worker | Python 3.12, FastAPI, SQLAlchemy 2 + Alembic, Pydantic settings, Redis job queue, uvicorn |
| Dashboard | React 19, TypeScript, Vite, Tailwind CSS 4, React Flow (ER diagrams), Vitest |
| Platform databases | MariaDB 11 (platform schema + managed SQL), MongoDB 8 (managed NoSQL, replica set), Redis 7 |
| Edge | Caddy 2 (one front door, per-app site files, on-demand wake fallback), Cloudflare Tunnel (`cloudflared`) |
| Apps | Docker Engine + BuildKit, generated Dockerfiles per preset, nginx for static / WebGL sites |
| Installers | PowerShell + a C# WinForms setup/tray app (`DeployerSetup.exe`), Bash + systemd on Linux |
| Cloud (optional) | AWS (S3, CloudFront, App Runner, RDS, DynamoDB) and Google (Firebase Hosting, Cloud Run, Firestore) through their APIs |
| CI | GitHub Actions: ruff, pytest (unit + MariaDB/MongoDB/Docker integration), Vitest, shellcheck, gitleaks, release images on GHCR |

## Documentation

New here? Start with [SETUP.md](docs/SETUP.md). To understand the code, read [ARCHITECTURE.md](docs/ARCHITECTURE.md), then [FLOWS.md](docs/FLOWS.md) and [DECISIONS.md](docs/DECISIONS.md).

| Document | What it covers |
|---|---|
| [SETUP.md](docs/SETUP.md) | Step-by-step setup on Windows or Linux (headless too), opening it from any device with your own domain, the `deployer` command |
| [FEATURES.md](docs/FEATURES.md) | Every feature in detail, with links to the specifications |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Services, repository layout, platform data model |
| [DECISIONS.md](docs/DECISIONS.md) | Why the main choices were made and what they cost |
| [FLOWS.md](docs/FLOWS.md) | Flowcharts of the main code paths: sign-in, data API, query console, deploys, backups, co-hosting, cloud, install and keep-alive |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Running from source, tests, installers and releases |
| [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Error messages, fixes and common questions |
| [API.md](docs/API.md) | The HTTP API contract used by the dashboard, webhooks and AI agents |
| [CONVENTIONS.md](docs/CONVENTIONS.md) | Database schema planning conventions |
| [DATA_API.md](docs/DATA_API.md) | The project data API authenticated by API keys |
| [MCP.md](docs/MCP.md) | The MCP server for AI agents |
| [CLI.md](docs/CLI.md) | The `deployer` command line for everyday work: sign in by approving a code from any device, apps, hostnames, variables, deploys |
| [QUERY_CONSOLE.md](docs/QUERY_CONSOLE.md) | The Query Console (Terminal mode) |
| [QUERY_EDITOR.md](docs/QUERY_EDITOR.md) | The Query Notebook, saved queries and the query log |
| [DEVICES.md](docs/DEVICES.md) | Host devices (other PCs that run databases and apps) |
| [COHOSTING.md](docs/COHOSTING.md) | Co-hosting: live two-way database copies and failover websites |
| [BACKUPS.md](docs/BACKUPS.md) | Backups, versions and recovery |
| [REMOTE_ACCESS.md](docs/REMOTE_ACCESS.md) | Cloudflare remote access and custom domains |
| [DEPLOYMENTS.md](docs/DEPLOYMENTS.md) | Push-to-deploy apps: a step-by-step start, recipes, on-demand apps and app disks |
| [CLOUD.md](docs/CLOUD.md) | Hosting apps and databases on your own AWS / Firebase accounts |
| [MONITORING.md](docs/MONITORING.md) | Metrics and alerts |
| [SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md) | Security review findings |
| [AUDIT_REPORT.md](docs/AUDIT_REPORT.md) | Full audit checklist |
| [HANDOVER.md](docs/HANDOVER.md) | Current state, how the owner's install runs, how to ship changes, what is open |
| [PLATFORMS.md](docs/PLATFORMS.md) | Every outside platform and account the project uses: what for, required or optional, where to set it up |

## Requirements

| | |
|---|---|
| Windows | 64-bit Windows 10 version 2004 (build 19041) or newer, or Windows 11 |
| Linux (instead) | Any x86_64 distribution with systemd. Debian and Ubuntu get Docker Engine installed for you; others need Docker Engine with Compose 2.20 or newer. Headless servers are fine. |
| CPU | Intel or AMD 64-bit (ARM computers are not supported yet) with hardware virtualization enabled in BIOS/UEFI on Windows (Intel VT-x / AMD SVM) |
| Memory | 4 GB RAM minimum, 8 GB recommended. WSL2 gives Deployer about half the PC's RAM, so a 4 GB Windows PC has about 2 GB: expect 1-2 small apps. On Linux all of it is available. |
| Disk | 10 GB free (Linux: under `/var/lib`, where Docker keeps images and databases) |
| MongoDB | Managed MongoDB 8.0 needs a CPU with **AVX** (most CPUs since ~2011). Without AVX the installer turns managed MongoDB off; projects can still use an external MongoDB such as a free [MongoDB Atlas](https://www.mongodb.com/atlas) cluster. On Linux, MongoDB 8 also refuses kernels 6.19 to 7.0.13 ([SERVER-121912](https://jira.mongodb.org/browse/SERVER-121912); e.g. Ubuntu 26.04's 7.0 kernel): the installer checks and turns it off there too, and `deployer update` turns it back on once the kernel is 7.0.14 or newer. |

## Install

**Windows:** download `DeployerSetup.exe` from the [latest release](https://github.com/nyx-ulrix/deployer/releases/latest), run it and follow the steps. The exe isn't code-signed yet, so Windows may show a warning: click **More info → Run anyway**.

**Linux**, headless servers included:

```bash
curl -fsSL https://raw.githubusercontent.com/nyx-ulrix/deployer/main/installer/install.sh | sudo bash
```

Then create the owner account at `http://localhost:8080/setup`. On a Linux server, the installer prints the SSH command that opens this page from your own computer.

The setup guide covers what comes next:

- [Install options, PowerShell and container runtimes](docs/SETUP.md#2-install-it)
- [Opening it from any device with your own domain](docs/SETUP.md#4-open-it-from-any-device-with-your-own-domain)
- [Google and GitHub sign-in](docs/SETUP.md#google-and-github-sign-in-your-own-oauth-apps)
- [Deploying your first app](docs/DEPLOYMENTS.md#deploy-an-app-step-by-step)
- [The `deployer` command](docs/SETUP.md#8-the-deployer-command)

To run it from source instead, you need Docker with Compose v2:

```bash
git clone https://github.com/nyx-ulrix/deployer.git
cd deployer
cp deploy/.env.example deploy/.env      # development placeholders only
docker compose -f deploy/docker-compose.yml up --build
```

## Configuration

The installer generates `.env` with random secrets, and most settings are in the dashboard. These are the values people change most often:

| Variable | What it sets |
|---|---|
| `PUBLIC_URL` | The address people use. The dashboard can change it later. |
| `DEPLOYER_HTTP_PORT`, `DEPLOYER_BIND` | The local port, and which network addresses can reach it |
| `MASTER_KEY` | The key that decrypts stored secrets. **Keep a copy of `.env` somewhere else.** |
| `ALLOW_SIGNUP` | Whether people can sign up without an invite. Off by default. |
| `COMPOSE_PROFILES`, `MANAGED_MONGODB_ENABLED` | Whether managed MongoDB runs |
| `APP_MEM_LIMIT` and other `*_MEM_LIMIT` values | Memory for each app and service |
| `ONDEMAND_MAX_RUNNING`, `ONDEMAND_IDLE_MINUTES` | Limits for [on-demand apps](docs/DEPLOYMENTS.md#on-demand-apps-start-on-visit-stop-when-idle) |

[`deploy/.env.example`](deploy/.env.example) explains the rest.

## Testing

```bash
cd api && pytest                               # needs requirements.txt and requirements-dev.txt
cd dashboard && npm ci && npx vitest run
```

The API has about 1,050 unit tests that run without Docker, and the dashboard has 319. CI also runs the API tests on MariaDB, integration tests against real MariaDB, MongoDB and Docker, and full installs on two Ubuntu versions. [Every check](CONTRIBUTING.md#checks-run-before-opening-a-pr---ci-runs-the-same)

## Deployment and releases

Pushing a `v*` tag runs the full CI suite. If it passes, GitHub Actions publishes the container images, `DeployerSetup.exe` and the Linux installer with checksums. Existing installations move to it with `deployer update`, which offers a backup first. [Release steps](docs/DEVELOPMENT.md#releases)

## Known limits

- Intel and AMD 64-bit computers only. ARM isn't supported yet.
- On Windows, Deployer runs only while the account that installed it is signed in.
- The cloud features have been tested against fakes, not live AWS or Firebase accounts.
- Co-hosted apps haven't been tried with two real PCs.
- Losing `.env` makes stored secrets and encrypted backups unreadable.

More: [known limits in the handover](docs/HANDOVER.md#known-limits-documented-not-bugs) and [security scope](SECURITY.md#scope-notes)

## Project structure

```text
api/              FastAPI service, worker, migrations and tests
dashboard/        React dashboard
deploy/           Docker Compose files, Caddy, MongoDB and tunnel containers
installer/        Windows and Linux installers and the deployer command
  windows/        DeployerSetup.exe and Deployer Control (C#)
docs/             Guides, specifications and screenshots
graphify-out/     Generated map of the code
.github/          CI, release and secret-scan workflows
```

## Troubleshooting

| Problem | What to do |
|---|---|
| Your domain shows Cloudflare *error 1033* or *530* | Deployer is stopped or the computer is off. Run `deployer start`, then `deployer logs tunnel`. |
| *"Windows protected your PC"* | Click **More info → Run anyway**. The exe isn't code-signed yet. |
| *Virtualization is turned off* | Turn on Intel VT-x or AMD SVM in the BIOS, then run setup again. |
| *Port 8080 is used by another program* | Run `deployer set-port 8090`. |
| You forgot the owner password | Run `deployer reset-password` on the Deployer computer. |
| Deployer isn't responding | Run `deployer status`, then `deployer restart`. |

[Every known problem, common questions and how to ask for help](docs/TROUBLESHOOTING.md)

## Roadmap

The one roadmap for the project (docs link here rather than keeping their own copy).

1. **Foundation** - compose stack, installer, setup wizard, auth (password/Google/GitHub + linking),
   projects, members & invites, data sources (SQL + NoSQL), schema viewer + DDL export, data browser,
   export/import. *(done)*
2. **Operations** - `DeployerSetup.exe` (setup wizard + Deployer Control), host devices
   ([docs/DEVICES.md](docs/DEVICES.md)), backups / versions / point-in-time recovery
   ([docs/BACKUPS.md](docs/BACKUPS.md)), Cloudflare remote access & custom domains
   ([docs/REMOTE_ACCESS.md](docs/REMOTE_ACCESS.md)). *(done)*
3. **Public data API** - project-scoped REST endpoints authenticated by API keys. *(done: [docs/DATA_API.md](docs/DATA_API.md))*
4. **GitHub push-to-deploy** - apps built from a Git repository by the worker (BuildKit), run as
   containers behind Caddy, GitHub webhooks, rollbacks, app hostnames. *(done: [docs/DEPLOYMENTS.md](docs/DEPLOYMENTS.md))*
   Co-hosted apps also run on the project's co-host PCs with failover *(built, not yet exercised with
   two real PCs: [docs/COHOSTING.md](docs/COHOSTING.md))*. Placing an app on a host device instead of
   the main PC: later.
5. **Google/GitHub sign-in setup** - guided setup in the dashboard (Google offers no API to create
   OAuth clients, so it can't be automated). *(done)*
6. **MCP server for AI agents.** *(done: [docs/MCP.md](docs/MCP.md))*
7. **Monitoring and hardening** - host/container/API metrics (24 h in Redis) on *Settings -> Monitoring*,
   alert rules with an https webhook, per-API-key rate limits, a security review of the
   deploy/co-hosting/MCP code. *(done: [docs/MONITORING.md](docs/MONITORING.md),
   [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md))* Not covered: metrics of host devices and
   co-host PCs, email alerts, custom thresholds, a Prometheus endpoint.
8. **Cloud hosting** on the owner's own AWS / Firebase accounts ([docs/CLOUD.md](docs/CLOUD.md)) -
   *(current)*: C1 connections + hosting targets done; C2-1 AWS RDS / Aurora databases, C2-2
   DynamoDB, C2-3 Cloud Firestore, C2-4 Firebase Realtime Database and C2-5 (MCP, export / import,
   project delete) done; C3 GitHub Actions builds (pushes deploy with the PC off) done; not yet run
   against live cloud accounts.
9. **Linux servers, headless included** - `installer/install.sh` and the Linux `deployer` command
   (systemd autostart, `deployer guide` / `deployer actions`, next-step hints), first releases with
   `install.sh` (v0.1.0-v0.1.2). *(done: [docs/SETUP.md](docs/SETUP.md))* ARM computers are not
   supported, and distributions other than Debian and Ubuntu are not covered by CI.

## Security

Please report vulnerabilities privately: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) (c) 2026 Deployer contributors.
