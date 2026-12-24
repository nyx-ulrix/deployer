# Development guide

How to run Deployer from source, test it, try the installers and cut a release. Read [ARCHITECTURE.md](ARCHITECTURE.md) for how it fits together and [CONTRIBUTING.md](../CONTRIBUTING.md) for the ground rules and the checks a change must pass.

- [Prerequisites](#prerequisites)
- [Run from source](#run-from-source)
- [Tests](#tests)
- [Installers](#installers)
- [Releases](#releases)
- [Where to make a change](#where-to-make-a-change)

## Prerequisites

| Tool | Version | Used for |
|---|---|---|
| Docker with Compose v2 | Compose 2.20 or newer | The full stack |
| Python | 3.12 (3.11 is the minimum) | The API, worker and their tests |
| Node.js | 22 | The dashboard |
| Windows with .NET Framework 4.8 | | Building `DeployerSetup.exe` only |

[PLATFORMS.md](PLATFORMS.md#for-developers) lists the other tools and accounts.

## Run from source

```bash
# Full stack from source (http://localhost:8080)
cp deploy/.env.example deploy/.env      # dev placeholders; never use them for a real install
docker compose -f deploy/docker-compose.yml up --build

# Same, with the API reloading on every change under api/app (docker-compose.dev.yml bind-mounts it;
# run `docker compose restart worker` after changing job code)
docker compose -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml up --build

# Dashboard with hot reload (proxies /v1 to http://localhost:8080)
cd dashboard
npm ci
npm run dev

# API tests
cd api
python -m venv .venv
. .venv/bin/activate                     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
pytest -rs                               # tests/integration is skipped without real servers
```

## Tests

`pytest` collects about 1,050 unit tests, which use SQLite and need no Docker, and 25 integration tests.
The dashboard has 319 tests in 52 files: `cd dashboard && npx vitest run`. Every check a pull request must
pass is in [CONTRIBUTING.md](../CONTRIBUTING.md#checks-run-before-opening-a-pr---ci-runs-the-same).

CI runs on Linux, and so should the full API suite. On Windows, `test_sigterm_cancels_the_request` in
`api/tests/test_cli_client.py` sends itself `SIGTERM`, which ends the whole pytest run there. Skip that file
with `--ignore=tests/test_cli_client.py`.

`tests/integration` (provisioning, backups/PITR, the query console, co-hosting, device hosting,
push-to-deploy) needs real MariaDB 11 / MongoDB 8.0 servers and the tools in the API image; each
file's docstring says how to run it. CI (`.github/workflows/ci.yml`, job "integration") builds the
API image and runs them there, and fails if any is skipped. It also runs the unit suite on MariaDB.
Every push also builds the dashboard and tunnel images.

## Installers

To try the Windows installer against your checkout, run it from the repository:
`powershell -ExecutionPolicy Bypass -File installer\install.ps1` (it uses the local files and
`-FromSource` builds the images from them). Add `-DryRun` for a read-only walkthrough.

To try the Linux installer against your checkout, on a Linux machine or VM you can wipe:
`sudo bash installer/install.sh --source-dir . --from-source` (then `sudo deployer uninstall --yes`).
`shellcheck -x -S warning installer/*.sh installer/wsl/*.sh deploy/mongodb/*.sh` must stay clean. CI's
`linux-installer` job does a real install on `ubuntu-22.04` (with managed MongoDB) and `ubuntu-latest`
(whose kernel MongoDB 8 refuses, so it checks the installer turns MongoDB off), then runs the everyday
commands, MCP calls, backup and restore, a self-replacing `deployer update` and an uninstall.

`DeployerSetup.exe` is a WinForms app (C# 5, .NET Framework 4.8) built with the compiler that ships
with Windows - no SDK needed:

```powershell
powershell -ExecutionPolicy Bypass -File installer\windows\build.ps1   # -> dist\DeployerSetup.exe
dist\DeployerSetup.selftest.exe /selftest dist\selftest               # renders every page to PNG, no admin
```

It embeds `installer\install.ps1`, `deployer.ps1` and the git-tracked files in `lib\`, `wsl\` and
`deploy\` (never a local `.env` or `docker-compose.dev.yml`, so build from a git checkout), and runs
`install.ps1 -LocalDeployDir <extracted deploy files>`, following its `##deployer:` progress markers.

## Releases

Releases (`v*` tags) publish `ghcr.io/<owner>/deployer-api`, `-dashboard` and `-tunnel`, a
`deployer-deploy.zip`, `DeployerSetup.exe` (signed only if the repository has the
`WINDOWS_SIGNING_PFX` / `WINDOWS_SIGNING_PASSWORD` secrets) and the Linux `install.sh`, each with a
`.sha256`, but only after the full CI suite passes on the tag. A pre-release tag (`v1.2.3-rc.1`) gets
no `latest` image tag and is marked as a GitHub pre-release, so installs without `-Ref` / `--ref`
never pick it up. The dashboard image's links to docs and the agent skill point at the release tag,
so they describe the installed version (builds from source link to `main`). The packages of this
repository are public; on a fork, check they are (*Package settings -> Change visibility*) after the
first release so installers can pull them anonymously (otherwise the installer falls back to building
from source).

To cut a release: make sure CI is green on the `main` commit, then
`git tag -a v1.2.3 -m "..." && git push origin v1.2.3`, and check the release page (six files) and
`releases/latest`. If the release's own CI run fails, nothing is published, so fix it on `main` and move
the unpublished tag (`git push origin :refs/tags/v1.2.3`, tag the new commit, push again).

The [releases page](https://github.com/nyx-ulrix/deployer/releases) lists every version. v0.1.0 and v0.1.1 can't find
the latest release on Linux by themselves; v0.1.2 and later can.

## Where to make a change

| To change | Look in |
|---|---|
| An HTTP endpoint | `api/app/routers/`, then its row in [API.md](API.md) or the feature's own document |
| What an endpoint does | `api/app/services/` |
| A background job | `@job_handler` functions in `api/app/services/`, run by `api/app/worker.py` |
| The database schema | `api/app/models.py` and a new file in `api/migrations/versions/` |
| A dashboard screen | `dashboard/src/features/` |
| Containers, networks and memory limits | `deploy/docker-compose.yml` |
| Windows install and commands | `installer/install.ps1`, `installer/deployer.ps1`, `installer/lib/` |
| Linux install and commands | `installer/install.sh`, `installer/deployer.sh`, `installer/deployer_cli.py` |
| The Windows app | `installer/windows/` |

Tests check that the documentation matches the code: every `docs/*.md` file must be in the [README index](../README.md#documentation), and every endpoint named in the docs must exist.
