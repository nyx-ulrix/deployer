# Setting up Deployer

From nothing to a dashboard you and your collaborators open from any device, on a Windows PC or a
Linux server (headless is fine). Every step uses your own accounts: Deployer ships with no keys, OAuth
apps or accounts from its authors.

1. [Pick the computer](#1-pick-the-computer)
2. [Install it](#2-install-it): [Windows](#on-windows) or [Linux](#on-linux-headless-servers-too)
3. [Create the owner account](#3-create-the-owner-account)
4. [Open it from any device with your own domain](#4-open-it-from-any-device-with-your-own-domain) (Cloudflare)
5. [Invite people and turn on sign-in apps](#5-invite-people-and-turn-on-sign-in-apps)
6. [Deploy an app, connect an AI agent](#6-deploy-an-app-connect-an-ai-agent)
7. [Keep it safe and up to date](#7-keep-it-safe-and-up-to-date)
8. [The `deployer` command](#8-the-deployer-command)
9. [Troubleshooting](#9-troubleshooting)

## 1. Pick the computer

Deployer runs as a set of Docker containers on one computer that stays on. Everyone else only needs a
browser.

| | Windows PC | Linux server |
|---|---|---|
| System | Windows 10 2004+ or 11, 64-bit, virtualization on in the BIOS | Any x86_64 distribution with systemd. Debian and Ubuntu get Docker installed for you; others need Docker Engine + Compose 2.20 or newer |
| CPU | Intel/AMD 64-bit (no ARM) | Intel/AMD 64-bit (no ARM, e.g. no Raspberry Pi) |
| Memory | 4 GB minimum, 8 GB recommended (WSL 2 gets about half) | 4 GB minimum, 8 GB recommended (all of it is available) |
| Disk | 10 GB free | 10 GB free under `/var/lib` (Docker keeps images and databases there) |
| MongoDB | Managed MongoDB 8.0 needs AVX; without it, use an external MongoDB such as Atlas | same, and a kernel MongoDB 8 starts on: not 6.19 to 7.0.13 ([SERVER-121912](https://jira.mongodb.org/browse/SERVER-121912), e.g. Ubuntu 26.04's 7.0 kernel). The installer checks and turns managed MongoDB off otherwise |
| Runs | while the installing account is signed in | from boot, as a systemd service |
| Managed with | Deployer Control (tray app) or `deployer` in PowerShell | `sudo deployer ...` over SSH |

An old laptop with Ubuntu Server makes a good Linux host; `sudo deployer keepawake on` stops it from
suspending when the lid is closed.

## 2. Install it

### On Windows

1. Download **`DeployerSetup.exe`** from the
   [latest release](https://github.com/nyx-ulrix/deployer/releases/latest).
2. Double-click it and follow the steps. It checks your PC, lets you pick how containers run, installs
   everything, and finishes with an **Open Deployer** button.

> **Windows SmartScreen:** until the exe is code-signed, Windows may show *"Windows protected your
> PC"*. Click **More info → Run anyway**. You can compare the file with `DeployerSetup.exe.sha256`
> from the same release, or use the PowerShell install below, which runs the same installer script.

Setup asks for administrator rights (it turns on WSL, adds a sign-in task and, if you choose, a
firewall rule). Nothing is sent to the Deployer authors. If Windows needs to restart to finish turning
on WSL, setup tells you and continues automatically after you sign in again. Running
`DeployerSetup.exe` again later opens [Deployer Control](#deployer-control-windows). A newer
`DeployerSetup.exe` first offers *Update Deployer to vX*, which also updates Deployer Control itself;
*Deployer Control -> Settings -> Run setup again* (or `/setup`) repairs an installation. An update or
repair keeps the folder, runtime, port, network access, keep-awake and sign-in choices; change those in
*Deployer Control -> Settings* (the runtime cannot be changed there: see
[Switching runtime](#switching-runtime)). Its Finish page says which version you now run and opens the
dashboard as usual, not the first-run setup.

#### With PowerShell instead

Open **PowerShell** and run:

```powershell
irm https://raw.githubusercontent.com/nyx-ulrix/deployer/main/installer/install.ps1 | iex
```

The installer asks for administrator rights, checks your PC, sets up a container runtime, generates
secrets, starts Deployer, registers it to start when you sign in, and opens the setup wizard at
`http://localhost:8080/setup`. Add `-DryRun` to see every step it would take without changing anything.

With options (all optional):

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/nyx-ulrix/deployer/main/installer/install.ps1))) `
    -Runtime wsl-engine -Port 8080 -InstallDir "$env:ProgramData\Deployer" -Ref v0.1.13
```

| Option | Meaning |
|---|---|
| `-Runtime auto\|wsl-engine\|docker-desktop\|existing` | How containers run (see [container runtimes](#container-runtimes-on-windows)). Default `auto`. |
| `-Port 8080` | Local port for the dashboard and API. |
| `-InstallDir` | Default `%ProgramData%\Deployer`. |
| `-Repo owner/name` | Install from a fork. |
| `-Ref` | Release tag or branch. Default: latest release, else `main`. |
| `-FromSource` | Build images locally instead of downloading them. |
| `-NonInteractive` | No prompts. Add `-EnableLan` / `-PreventSleep` to opt in to those. |
| `-NoAutostart` | Don't start Deployer when you sign in. |
| `-DryRun` | Read-only: check the PC and print every step it would run. Needs no administrator rights. |

If Windows must restart to finish enabling WSL, the installer resumes automatically after you sign in.
Running it again later upgrades an existing installation and keeps your `.env` and data.

#### Container runtimes on Windows

1. **Docker Engine in WSL2 (default, free).** The open-source Docker Engine (`docker-ce`,
   Apache-2.0) is installed from `download.docker.com` inside a dedicated WSL2 distro named
   `deployer` (Ubuntu 24.04, checksum-verified). Nothing else on your PC is changed.
2. **Docker Desktop.** Installed with `winget` if missing. Docker Desktop is free for personal use,
   education, non-commercial open source and small businesses (fewer than 250 employees and less
   than USD 10 million revenue); **larger organisations need a paid Docker subscription**. If you
   need one, sign in to Docker Desktop yourself - Deployer never asks for Docker credentials.
3. **Existing Docker.** Uses whatever `docker info` already reaches.

`auto` (and the setup wizard) picks option 1 by default, even when Docker Desktop is installed: the
free engine has no licensing conditions and, unlike Docker Desktop, keeps working after the PC sleeps
and wakes. Choose `docker-desktop` or `existing` explicitly to use those instead. An existing
installation keeps the runtime it was installed with; setup and updates never change it (`install.ps1`
with a different `-Runtime` stops and points here).

#### Switching runtime

Your databases live inside the runtime they were created in, so moving to another runtime starts
empty. Carry your data over with an export:

1. In the dashboard, *Settings -> Export & import -> Whole instance -> Export instance*, then *Download* it
   under *Recent exports & imports* once it is ready. Keep the file and its passphrase somewhere safe - it
   is the only copy the new runtime can read.
2. Uninstall Deployer (*Uninstall* in Deployer Control, or `deployer uninstall`). Data it
   keeps stays with the old runtime; it does not follow you.
3. Install again, choosing the new runtime.
4. On the first-run page, choose *Restore from export* and give it the file and passphrase.

### On Linux (headless servers too)

Over SSH, on the server:

```bash
curl -fsSL https://raw.githubusercontent.com/nyx-ulrix/deployer/main/installer/install.sh | sudo bash
```

It installs the latest release into `/opt/deployer` and, step by step, tells you what it is doing:

1. checks the server (x86_64, memory, free disk, AVX for MongoDB, ports 8080 and 8100-8199 free);
2. installs Docker Engine from `download.docker.com` if it is missing (Debian/Ubuntu; it asks first);
3. copies the deploy files, writes `/opt/deployer/.env` with freshly generated secrets (root-only);
4. pulls the images (or builds them on the server when they are not published);
5. starts the stack, waits until `/v1/health` answers;
6. registers `deployer.service`, which starts Deployer at boot and stops it cleanly at shutdown;
7. prints the next steps, including the exact SSH command for step 3 below.

Options go after `bash -s --`:

```bash
curl -fsSL https://raw.githubusercontent.com/nyx-ulrix/deployer/main/installer/install.sh | sudo bash -s -- --port 8090 --yes
```

| Option | Meaning |
|---|---|
| `--port 8090` | Dashboard port (default 8080; not 8100-8199, the deployed apps use those) |
| `--lan` | Let other devices connect directly (binds every interface; see the warning in step 4) |
| `--no-autostart` | No systemd service |
| `--prevent-sleep` | Never suspend (same as `sudo deployer keepawake on`) |
| `--from-source` | Build the images on the server instead of downloading them |
| `--yes` | No questions (Docker gets installed, other devices stay blocked) |
| `--ref v0.1.0` / `--repo owner/name` | A specific release or branch / a fork |
| `--source-dir DIR` / `--install-dir DIR` | Install from a local checkout / somewhere other than `/opt/deployer` |

Afterwards `sudo deployer guide` walks through the first steps and `sudo deployer actions` lists what is
left to do on this server. Running the installer again upgrades the install and keeps `.env` and the data. From a checkout of this
repository: `sudo bash installer/install.sh`.

Where things live: `/opt/deployer` (`docker-compose.yml`, `.env`, `installer/`, `src/`, `backups/`,
`logs/`), the databases in Docker volumes under `/var/lib/docker`, the service in
`/etc/systemd/system/deployer.service`, the command at `/usr/local/bin/deployer`.

## 3. Create the owner account

Whoever opens the setup wizard first becomes the owner, so do this right after installing.

- **Windows:** the installer opens `http://localhost:8080/setup` for you.
- **Linux:** Deployer answers on the server only (`127.0.0.1`). From your own computer, tunnel to it:

  ```bash
  ssh -L 8080:localhost:8080 you@your-server
  ```

  keep that window open and browse to `http://localhost:8080/setup` on your computer. Apps you deploy
  later answer on ports 8100-8199; add `-L 8100:localhost:8100` (and so on) to reach them the same way.

In the wizard: create the owner (email + password), or choose *Restore from export* to bring over a
whole installation. Leave the *Public URL* step as it is; step 4 sets it for you.

You can also choose these here or later:

- **Sign-in apps and open sign-up.** Open sign-up is off by default. Keep it off and use invite links unless
  everyone who can reach this address is trusted: anyone who signs up can create projects and run websites
  on this computer (unless *Only I can create projects* is on).
- **Who can create projects.** By default only you can; invited people work in the projects you share.
  Updating, or restoring an export of, an instance that already had other users keeps project creation open
  for them. Change that, disable an account, or see every project under *Settings -> Instance*.

Then create projects, add SQL or NoSQL data sources and invite collaborators. While the public URL is
`http://localhost:8080`, invite links only open on this computer, so do step 4 before inviting someone on
another device.

## 4. Open it from any device with your own domain

The goal: `https://deployer.example.com` opens the dashboard on any phone, tablet or PC, with nothing
installed on them. The dashboard and API still run on your Deployer computer; Cloudflare only carries
the traffic through a tunnel that the computer opens outwards, so there is no port forwarding on your
router, no open port on the server and no certificate to manage.

You need a free [Cloudflare](https://dash.cloudflare.com/sign-up) account with your domain added to it
(its nameservers pointing at Cloudflare).

1. In the dashboard: **Settings → Domains & remote access → Cloudflare**. The guided setup walks you
   through it.
2. Create an API token at <https://dash.cloudflare.com/profile/api-tokens> → *Create Custom Token*.
   The page has a link that pre-fills most of it. It needs:

   | Scope | Permission |
   |---|---|
   | Account → Cloudflare Tunnel | Edit |
   | Account → Account Settings | Read |
   | Zone → DNS | Edit |
   | Zone → Zone | Read |

3. Paste the token. Deployer checks it and lists any missing permission by name.
4. Add a hostname, e.g. `deployer.example.com`. Deployer creates the tunnel, its route to the dashboard
   and the DNS record, then switches the public URL to `https://deployer.example.com`.
5. Open that address on another device. `sudo deployer status` (Linux) or Deployer Control (Windows)
   shows whether the public address answers.

Details, the quick `trycloudflare.com` tunnel for testing, and app hostnames:
[REMOTE_ACCESS.md](REMOTE_ACCESS.md).

**Only on your own network instead:** Windows: *Deployer Control → Settings → Let other devices on my
network open Deployer*. Linux: `sudo deployer lan on` (prints the addresses to type). On a Linux server
this binds every network interface, and Docker publishes those ports past ufw/firewalld rules, so on a
server with a public IP it is the whole internet over plain HTTP. Prefer the Cloudflare domain, or
`sudo deployer lan on <the server's LAN IP>` to listen on that one address.

**How LAN access works on Windows:** answer *yes* when the installer asks, or re-run it with
`-EnableLan`. It adds a Windows Firewall rule for **Private** networks only (it warns, naming the
network, if Windows marks yours Public: switch it under *Settings > Network & internet > Wi-Fi/Ethernet >
your network > Network profile type > Private network*) and, for the WSL
runtime, a `netsh` port forward that `deployer start` refreshes. Deployer uses WSL's default
networking; if `networkingMode=mirrored` is set in your `.wslconfig`, the installer warns you,
because Docker in WSL cannot publish ports with it. Then open
`http://<this-PC's-IP>:8080` on another device, and set `PUBLIC_URL`/the public URL in
*Instance settings* accordingly. The setup Finish page, the Deployer Control home card and
*Control > Settings* show that address (`deployer status -Json` returns it as `lanUrls`), or a
Public-network warning with an *Open network settings* button.

Do not port-forward the plain-HTTP port on your router.

## 5. Invite people and turn on sign-in apps

- **Invite:** a project's **Members** tab → *Invite*. Invite links use the
  public URL, so finish step 4 first. Open sign-up stays off unless you turn it on; anyone who signs
  up can create projects and run websites on your computer.
- **Google / GitHub sign-in (optional):** *Settings → Instance settings → Sign in with Google/GitHub → Guided
  setup* shows your callback URLs and deep links into each console. From the command line:
  `deployer oauth status` lists the callback URLs, `deployer oauth set github` saves the Client ID and
  secret. Register the callback URLs for the public URL from step 4. Every step is below.

### Google and GitHub sign-in: your own OAuth apps

Deployer has no shared OAuth apps. Create your own - it takes a few minutes and is free. The easiest
way is the **guided setup** in the dashboard (*Instance settings -> Sign in with Google/GitHub ->
Guided setup*, also in the setup wizard): step-by-step cards with deep links into each console, your
exact callback URLs with *Copy* buttons, a GitHub link that opens the new-OAuth-app form pre-filled,
instant checks on what you paste, and a *Test sign-in* link once saved. Google offers no API for
creating OAuth web clients, so the Google part stays a guided manual setup (about 5 minutes).

To do it by hand, use your public URL (default `http://localhost:8080`, shown in the wizard) as
`<PUBLIC_URL>`:

| Provider | Callback / redirect URL |
|---|---|
| Google | `<PUBLIC_URL>/v1/auth/oauth/google/callback` |
| GitHub | `<PUBLIC_URL>/v1/auth/oauth/github/callback` |

With the default public URL these are `http://localhost:8080/v1/auth/oauth/google/callback` and
`http://localhost:8080/v1/auth/oauth/github/callback`. The easiest place to enter the keys is
**Deployer Control -> Settings -> Sign-in apps (Google & GitHub) -> Set up...**: it shows your exact
callback URL with a *Copy* button, links to each console, and has one box for the Client ID and one
for the Client secret. The dashboard's *Instance settings* and `deployer oauth set google|github`
do the same. Paste **one value per box** - Deployer rejects a whole "ID ... SECRET ..." block, labels
or spaces, and a Google Client ID must look like `1234-abc.apps.googleusercontent.com`.
While the public URL is `http://localhost:<port>`, changing the port changes these URLs (a domain or
tunnel address does not): after *Settings -> Port* Deployer Control lists the new ones
(`deployer oauth status` does too) - register them in both OAuth apps or sign-in fails with
`redirect_uri_mismatch`.

**Google**

1. Go to [Google Cloud Console](https://console.cloud.google.com/projectcreate) -> create or select a project.
2. *Google Auth Platform -> Branding*: app name, user support email, developer contact email.
3. *Audience*: choose *External*. In *Testing* only the Google accounts listed as test users can sign
   in; *Publish app* lets any Google account in (no Google review is needed for the basic sign-in
   scopes Deployer uses).
4. *Clients -> Create client* -> *Web application*; add the Google callback URL above under
   *Authorized redirect URIs*. Copy the client secret right away - Google shows it only once.
5. Paste the client ID and client secret into Deployer Control's *Sign-in apps* page (or *Instance settings*).

**GitHub**

1. GitHub -> *Settings -> Developer settings -> OAuth Apps -> New OAuth App*.
2. *Homepage URL*: `<PUBLIC_URL>`. *Authorization callback URL*: the GitHub callback URL above.
3. Register, then *Generate a new client secret*.
4. Paste the client ID and secret into Deployer Control's *Sign-in apps* page (or *Instance settings*).

If your public URL changes (e.g. after moving to another PC or adding a tunnel), update the callback
URLs in both OAuth apps. Client secrets are stored encrypted with your installation's `MASTER_KEY`.

## 6. Deploy an app, connect an AI agent

- **Apps:** a project → **Deploys** → *New app* → *Connect GitHub* → pick a repository. Pushes deploy
  automatically once the public address from step 4 exists ([DEPLOYMENTS.md](DEPLOYMENTS.md)). Apps
  can also run on your own AWS or Firebase account and keep serving when your computer is off
  ([CLOUD.md](CLOUD.md)).
- **AI agents (MCP):** a project → **API keys** → *Create key* → *Show usage* → *AI agents (MCP)*
  gives a ready `claude mcp add ...` command and a JSON config ([MCP.md](MCP.md)). On a headless
  server, run the agent there, or keep the SSH tunnel from step 3 open: the snippets use
  `http://localhost:8080` and work through it unchanged. With a domain from step 4 they use
  `https://deployer.example.com` and work from anywhere.

## 7. Keep it safe and up to date

- **Keep a copy of `.env`** (Windows `C:\ProgramData\Deployer\.env`, Linux `/opt/deployer/.env`)
  somewhere off the computer: its `MASTER_KEY` decrypts every secret Deployer stores.
- **Backups:** every managed database gets a daily encrypted snapshot, and point-in-time recovery when you
  turn it on ([BACKUPS.md](BACKUPS.md)). `deployer backup` adds full dumps plus a copy of `.env` in `backups/`,
  and prints how to copy them off the computer. To move to another computer, use the encrypted
  export: *Settings → Export & import*.
- **Updates:** `deployer update` offers a backup first, then installs the latest release and keeps
  `.env` and the data (Windows: *Deployer Control → Update*).
- **Alerts:** *Settings → Monitoring* can send low-disk, crash-loop and tunnel-down alerts to your own
  webhook ([MONITORING.md](MONITORING.md)).

## 8. The `deployer` command

Windows: in PowerShell (`deployer.cmd`), flags like `-Yes`. Linux: `sudo deployer ...` (it re-runs
itself with sudo), flags like `--yes` (the Windows spelling works too).

| Command | What it does |
|---|---|
| `deployer guide` | (Linux) the first steps above, filled in with this server's port and SSH command |
| `deployer actions` | (Linux) a numbered list of what to do next, checked against the live install: setup not finished, no remote access or it does not answer, no sign-in apps, open sign-up, listening on every interface, no autostart, a laptop lid that suspends, no recent backup, a newer release, low disk |
| `deployer status` | containers, health per service, whether the public address answers |
| `deployer start` / `stop` / `restart [service]` | control the stack |
| `deployer logs [service] [--follow] [--tail N]` | container logs |
| `deployer update [--ref v0.2.0]` | backup, new files and images, restart |
| `deployer backup` / `restore <folder>` | dumps + `.env` copy / load one back (asks first) |
| `deployer open` | the addresses to open (and, on Linux, the SSH tunnel command) |
| `deployer config` | settings, secrets hidden |
| `deployer set-port <port>` | change the dashboard port |
| `deployer lan on [ip]` / `off` | let other devices connect directly / this computer only |
| `deployer autostart on\|off` | start at sign-in (Windows) / at boot (Linux) |
| `deployer keepawake on\|off` | never sleep (laptops: also with the lid closed) |
| `deployer oauth status\|set\|clear` | Google/GitHub sign-in apps |
| `deployer reset-password [email]` | forgot a password (default: the owner) |
| `deployer device status\|detach` | host device link ([DEVICES.md](DEVICES.md)) |
| `deployer compose -- <args>` | any `docker compose` command |
| `deployer uninstall [--keep-data]` | remove Deployer (asks first) |

Most commands end with a **Next:** block naming the command to run next, and errors say how to fix
them.

**Everyday work without sudo or a browser on the server (Linux):** `deployer login` prints a link and a
code; open it on your phone or laptop, approve, and the terminal keeps a token. Then `deployer apps`,
`deployer app create`, `deployer domain add`, `deployer env set` (prints a link where you type the value
on any device; `--prompt` asks here with hidden input, `--stdin` reads a piped value, `--generate` makes a
random secret), `deployer google-oauth` and `deployer deploy`. Everything is in [CLI.md](CLI.md).

### Every `deployer` command on Windows

Open a new terminal after installing. On Linux the same commands are `sudo deployer <command>`, and flags
are spelled `--yes`, `--follow`, `--ref`, `--keep-data` (the Windows spelling below works too).

| Command | What it does |
|---|---|
| `deployer status` | Runtime, containers, health |
| `deployer start` / `stop` / `restart [service]` | Control the stack |
| `deployer logs [service] [-Follow]` | Container logs (`api`, `worker`, `dashboard`, `caddy`, `mariadb`, `mongodb`, `redis`, `tunnel`) |
| `deployer update [-Ref v0.2.0]` | Offers a backup, downloads new deploy files (keeps `.env`), pulls images, upgrades managed MongoDB data if needed (from a version with MongoDB 5.0, run it twice: [BACKUPS.md](BACKUPS.md#mongodb-versions)), restarts |
| `deployer backup` | `mariadb-dump` + `mongodump` + a copy of `.env` into `backups\<timestamp>` |
| `deployer restore <folder>` | Loads a `deployer backup` folder (or just its `<timestamp>` name) back in, replacing the current databases; asks first and offers a backup of the current data. Only onto the install that made it: refuses other database passwords, and a different `MASTER_KEY` unless `-Force` |
| `deployer open` | Open the dashboard |
| `deployer config` | Show settings (secrets hidden) |
| `deployer compose -- <args>` | Any `docker compose` command, e.g. `deployer compose -- ps -a` |
| `deployer uninstall [-KeepData]` | Remove Deployer (asks you to confirm; restores your sleep settings if keep awake was on). `-KeepData` keeps `.env`, backups and the databases, with the WSL distro still registered on the install folder for the next install; to delete them later, run `wsl --unregister deployer` first, then delete the folder |
| `deployer set-port 8090` | Change the local port (not 8100-8199: those are the deployed apps' ports) |
| `deployer lan on\|off` | Allow / block other devices on your private network |
| `deployer autostart on\|off` | Start Deployer (and the tray icon) when you sign in |
| `deployer keepawake on\|off` | Keep this PC awake while plugged in, even with a laptop lid closed (off restores your previous settings) |
| `deployer status -Json` | Machine-readable status (used by Deployer Control) |
| `deployer device status` | Whether this PC is a host device, its connection and hosted databases |
| `deployer device detach [-Force]` | Forget the main Deployer this PC is attached to (asks you to confirm; `-Force` while it still hosts databases) |
| `deployer oauth status [-Json]` | Google/GitHub sign-in apps: Client IDs, whether a secret is saved, callback URLs |
| `deployer oauth set google\|github` | Save a Client ID and secret (asks for them; the secret is never put on a command line) |
| `deployer oauth clear google\|github` | Remove a sign-in app |
| `deployer reset-password [email]` | Forgot a password? Set a new one for that account (no email = the owner) and sign it out everywhere. Also in *Deployer Control → Settings → Reset a password* |

### Starting automatically, and where files live

Autostart is a scheduled task named **Deployer** that runs at sign-in of the account that installed
it. WSL distros belong to a single Windows account, so with the WSL runtime Deployer runs while that
account is signed in (locking the screen is fine; signing out stops it). Docker Desktop is per-account too.
After a restart - including an overnight Windows Update - it stays down until that account signs in
again. For a PC that acts as a server, turn on automatic sign-in for that account or check Deployer
after Windows updates (setup and *Deployer Control* say this too).
While it runs, the task brings Deployer back after sleep or a WSL restart (and, with LAN access on,
points the port forwarding at the WSL address, which changes on every restart). When WSL is busy
updating itself (the Store app does this on its own; `wsl.exe` cannot run for a while and running
distros stop), the task keeps trying - after 15 s, then 30 s, up to every 5 minutes - until it works
again, and with the WSL runtime it also runs every 5 minutes as a watchdog, so a sign-in task that was ended comes back
without a new sign-in. `deployer stop` (or *Deployer Control → Stop*) keeps it stopped until you
start it again or sign in next time. An install from before this watchdog gets it the next time setup
runs (an update with `DeployerSetup.exe`, or *Deployer Control → Settings → Run setup again*); the
`deployer update` that brings this version runs the old script and cannot add it, later updates do. The
watchdog repeats from the next sign-in after that.

Files live in `%ProgramData%\Deployer`: `docker-compose.yml`, `Caddyfile`, `mongodb\` and `tunnel\`
(sidecar files), `.env` (secrets, readable only by Administrators, SYSTEM and you), `runtime.json`,
`installer\`, `src\` (image sources when built locally), `backups\`, `logs\` and, for the WSL
runtime, the distro disk in `wsl\` (`backups\`, `logs\` and `wsl\` are private like `.env`; an older
install gets this at the next sign-in after updating, or when you re-run the installer). **Keep a copy of `.env`** - its `MASTER_KEY` decrypts secrets
stored in the database and the encrypted backup versions. To restore the daily platform snapshot
(users, projects, settings), see [BACKUPS.md](BACKUPS.md#restoring-platform-data).

On Linux, files live in `/opt/deployer` (the same layout without `runtime.json` and `wsl\`; `.env` is
root-only `0600`, `backups/` and `logs/` `0700`), the databases in Docker volumes under
`/var/lib/docker`, autostart is the systemd unit `/etc/systemd/system/deployer.service` (starts the
stack at boot, stops it cleanly at shutdown; `systemctl status deployer`), and the command is
`/usr/local/bin/deployer`. `deployer stop` keeps it stopped until `deployer start` or the next boot.

### Deployer Control (Windows)

`DeployerSetup.exe` doubles as **Deployer Control**, the app for managing Deployer without a terminal.
Setup copies it to `%ProgramData%\Deployer\DeployerControl.exe` and adds two Start menu entries:
**Deployer** (opens the dashboard in your browser) and **Deployer Control**.

- **Status** - running / starting / stopped, and the health of each service (web server, API,
  dashboard, background jobs, SQL database, NoSQL database, cache, remote access tunnel - shown as
  *Off* until you enable remote access).
- **Open Deployer**, **Start**, **Stop**, **Restart**.
- **Update** - takes a backup, then installs the latest release (`deployer update`); like **Back up now**
  it needs Deployer's database running (so not while stopped), but works while it is *Not responding*. This updates the
  services, not the Deployer Control app: to get a newer Deployer Control, run the newer release's
  `DeployerSetup.exe` and choose *Update Deployer to vX*.
- **Back up now** - database dumps plus a copy of `.env` in the `backups` folder (`deployer backup`).
- **View logs** - live logs for all services or one of them.
- **Copy diagnostics** - puts the status, the last error and recent log lines on the clipboard, ready to
  paste when you ask for help (no need to read the logs yourself).
- **Settings** - port, access from other devices on your network, keep this PC awake while plugged in,
  start at sign-in, and *Run setup again* (repairs shortcuts, the sign-in task and the Apps & Features
  entry; your data is kept). After an **Update** this Deployer Control is older than Deployer, so setup
  asks you to download the matching `DeployerSetup.exe` instead of installing the older version.
- **Host device** - shows whether this PC is attached to another Deployer as a host device and lets you
  detach it (`deployer device status` / `deployer device detach`).
- **Uninstall** - removes Deployer; your databases, `.env` and backups are kept unless you tick
  *Also delete all databases and backups*. Also available from *Settings → Apps* in Windows, even when
  setup stopped partway (ticking the box then also removes the half-created WSL distro and folder).

If you chose *Start Deployer when I sign in*, Deployer Control also sits in the notification area next
to the clock (right-click it for actions) and tells you if Deployer stops unexpectedly.

| Command line | |
|---|---|
| `DeployerSetup.exe` | Setup wizard, or Deployer Control when Deployer is installed (a newer version offers to update it first) |
| `DeployerSetup.exe /setup` | Setup wizard (updates an existing installation) |
| `DeployerSetup.exe /dryrun` | Setup wizard in test mode: runs `install.ps1 -DryRun`, changes nothing |
| `DeployerControl.exe /control` / `/tray` | Deployer Control window / notification-area icon |
| `DeployerControl.exe /uninstall` | Uninstall (always shows its window; for a scripted uninstall run `deployer uninstall -Yes [-KeepData]`) |

## 9. Troubleshooting

Run `deployer status` (and on Linux `sudo deployer actions`), then look up the message in
[TROUBLESHOOTING.md](TROUBLESHOOTING.md). It covers [Windows](TROUBLESHOOTING.md#windows),
[Linux servers](TROUBLESHOOTING.md#linux-servers) and [common questions](TROUBLESHOOTING.md#common-questions).
