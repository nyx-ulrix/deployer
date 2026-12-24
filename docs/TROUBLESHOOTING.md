# Troubleshooting

Start with `deployer status`, which shows every container and whether the public address answers. On Linux, `sudo deployer actions` also lists what to fix next.

- [Windows](#windows)
- [Linux servers](#linux-servers)
- [Common questions](#common-questions)
- [Asking for help](#asking-for-help)

Backup and restore problems are covered in [BACKUPS.md](BACKUPS.md), remote access in [REMOTE_ACCESS.md](REMOTE_ACCESS.md) and command-line sign-in in [CLI.md](CLI.md).

## Windows

| Problem | What to do |
|---|---|
| `https://<your domain>` shows Cloudflare *error 1033* / *530* | The tunnel is not connected: Deployer is stopped, or the PC is off, asleep or signed out. Start it (*Deployer Control → Start*, or `deployer start`), then check `deployer logs tunnel`. |
| *"Windows protected your PC"* when opening `DeployerSetup.exe` | The exe isn't code-signed yet. Click **More info → Run anyway**, or install with PowerShell instead. |
| *Setup is running as another account, not as you* | Your account isn't an administrator, so Windows ran setup as the account whose password you typed, and Deployer would be installed (and only run) for that account. Cancel, make your account an administrator (*Settings → Accounts → Other users*) and run setup again, or sign in as the administrator and install there. |
| *Virtualization is turned off* | Restart, open the BIOS/UEFI setup (usually F2, F10, Del or Esc while the PC starts), enable *Intel Virtualization Technology* (VT-x) or *SVM Mode* (AMD), save and run setup again. |
| *Forgot your password* | On the Deployer PC open *Deployer Control → Settings → Reset a password*, or run `deployer reset-password` (add the email to reset a member instead of the owner). |
| *Port 8080 is used by another program* | Setup picks a free port for you; to choose one yourself, open *Advanced options* on its Options page, or later use *Deployer Control → Settings* (`deployer set-port 8090`). Ports 8100-8199 are kept for deployed apps, so setup also stops if another program listens there and names it. |
| *Your processor can't run MongoDB (no AVX)*, or on Linux *MongoDB 8 cannot start here* | Everything else works. Use an external MongoDB such as a free [MongoDB Atlas](https://www.mongodb.com/atlas) cluster for NoSQL. On Linux the second one is the kernel (6.19 to 7.0.13, [SERVER-121912](https://jira.mongodb.org/browse/SERVER-121912)): after a kernel update to 7.0.14+, `sudo deployer update` turns managed MongoDB back on. |
| Setup stopped with an error | Click **Try again** - setup continues where it stopped and never overwrites your `.env`. **Copy details** puts the full log on the clipboard. Logs: `%ProgramData%\Deployer\logs`. |
| *Restart needed* | Restart Windows and sign in again; setup continues on its own (approve the administrator prompt). |
| Images can't be downloaded | Check your internet connection or proxy. On forks, make the GHCR packages public (see [DEVELOPMENT.md](DEVELOPMENT.md#releases)). |
| A deploy fails with *exit code 137* / *Out of memory* | The build or app ran out of memory. WSL2 gives Deployer about half the PC's RAM; stop other apps or projects, or add RAM (8 GB is recommended). |
| The dashboard says *Deployer is starting...* | Normal for a minute or two after the PC starts; the page reconnects on its own. If it stays, see the next row. |
| Deployer went down on its own and only came back after you signed in again | WSL updated itself: `logs\deployer.log` shows *The WSL keep-alive ended* and then *Access to %1 has been restricted by your Administrator by policy rule %2* (`wsl.exe` cannot run while the WSL Store app is being updated). Versions before this fix gave up there; now the sign-in task keeps trying and also runs every 5 minutes as a watchdog. Update Deployer, then run setup again (*Deployer Control → Settings → Run setup again*) so the sign-in task gets the watchdog. |
| Deployer isn't responding | *Deployer Control → Restart*. If it still isn't responding, click *Copy diagnostics* and paste the result when you ask for help (for yourself: *View logs* or `deployer logs api`; `deployer status` shows every container). |
| Deployer Control says *Couldn't check Deployer's services* | The status check itself failed (usually WSL or Docker is broken). Click *Start* or *Restart*; if that fails, *Show details* has the error to share. |
| Docker Desktop was closed, crashed or the PC woke from sleep, and Deployer is down | `deployer start` (or *Deployer Control → Start*) starts Docker Desktop if needed, repairs it when it crashes on its leftover socket files, and brings Deployer back. With *Start Deployer when I sign in* on (`deployer autostart on`) this happens on its own at sign-in. |
| *Docker Desktop cannot start until Windows is restarted* | After sleep/wake Windows sometimes can no longer create Docker Desktop's socket files (*"The file cannot be accessed by the system"*); Docker Desktop then crashes on every start. Restart Windows. To stop it recurring, move to the **Free Docker Engine** (WSL2), which does not use Docker Desktop at all: export everything (dashboard *Settings -> Export & import*), uninstall, install again choosing *Free Docker Engine*, then pick *Restore from export*. |
| Docker Desktop asks you to sign in | Only needed if your organisation requires a paid Docker subscription. Otherwise skip it, or reinstall with the free Docker Engine. |

## Linux servers

| Problem | What to do |
|---|---|
| `https://<your domain>` shows Cloudflare **error 1033 / 530** | The tunnel is not connected: Deployer is stopped, or the computer is off or asleep. `deployer status`; start it with `deployer start`; then `deployer logs tunnel`. |
| Linux: *Port 8080 is already used* | Install with `--port 8090`, or later `sudo deployer set-port 8090`. |
| Linux: *Docker Compose ... is too old* / *compose plugin is missing* | Install Docker from Docker's repository (`docker-compose-plugin`), or Ubuntu's `docker-compose-v2`. |
| Linux: *Docker is not installed* on a non-Debian distribution | Install Docker Engine and its compose plugin ([docs.docker.com](https://docs.docker.com/engine/install/)), then run the installer again. |
| Linux: the dashboard does not open from my laptop | Deployer answers on the server only: use the SSH tunnel from step 3, the Cloudflare domain from step 4, or `sudo deployer lan on`. |
| Linux: it does not come back after a reboot | `systemctl status deployer`; `sudo deployer autostart on`. |
| Forgot the owner password | `deployer reset-password` on the Deployer computer. |
| Linux: *Managed MongoDB is turned off: MongoDB 8 cannot start here* | MongoDB 8 refuses Linux kernels 6.19 to 7.0.13 ([SERVER-121912](https://jira.mongodb.org/browse/SERVER-121912)). Everything else works; use an external MongoDB (e.g. Atlas) meanwhile. After a kernel update to 7.0.14 or newer and a reboot, `sudo deployer update` turns managed MongoDB back on (its data stays in the Docker volume). |

## Common questions

- **Why does my app show "Starting..." for a few seconds?** It has `DEPLOYER_ON_DEMAND=1` and was
  stopped after 10 minutes without visitors. Apps without that variable run all the time. The first visit starts it; the page opens the app by itself.
- **Visitors see "All demo slots are in use".** `ONDEMAND_MAX_RUNNING` on-demand apps are already running. Each
  stops after `ONDEMAND_IDLE_MINUTES` without traffic; raise the cap only if the machine has the memory
  (`ONDEMAND_MAX_RUNNING × APP_MEM_LIMIT`).
- **An on-demand app never stops.** "Idle" means no network traffic at all; an app that polls an API or
  keeps a WebSocket open by itself stays up. Make it quiet, or accept it as always on.
- **Where is the API reference?** [API.md](API.md) (dashboard API), [DATA_API.md](DATA_API.md)
  (project data with API keys), [MCP.md](MCP.md) (AI agents) and `/v1/docs` on your own instance
  (OpenAPI).
- **Can I move everything to another computer?** Yes: *Settings → Export & import* writes one encrypted
  file with settings, users, projects and database contents; restore it with *Restore from export* during
  setup on the new machine.

## Asking for help

Include the output of `deployer status` and the latest `install-*.log` from `%ProgramData%\Deployer\logs` (Linux: `/opt/deployer/logs`). They never contain your passwords, but check before sharing. *Copy diagnostics* in Deployer Control collects the status, the last error and recent log lines for you.

Report security problems privately: see [SECURITY.md](../SECURITY.md).
