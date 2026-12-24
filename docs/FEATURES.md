# Feature reference

What Deployer can do, with a link to the full specification of each part. For a shorter overview, see the [README](../README.md#features). For how it works inside, read [ARCHITECTURE.md](ARCHITECTURE.md) and [API.md](API.md).

- **Accounts** - email + password, **Google** and **GitHub** sign-in, and **account linking**
  (link Google/GitHub to an existing account from *Settings -> Account*; never linked automatically).
- **Collaboration** - invite people to projects with roles (`owner`, `admin`, `developer`, `viewer`),
  single-use invite links (optionally locked to an email), audit log.
- **SQL + NoSQL per project** - managed MariaDB and MongoDB databases on this PC, each with its own
  restricted database user, or attach **external** databases (MySQL, PostgreSQL, MariaDB, MongoDB Atlas...).
- **Schema viewer** - ER diagrams (crow's-foot notation) across SQL and NoSQL, convention checks,
  cross-database links, and **DDL export** (`.sql`, `mongosh` script, or a bundle; SQL covers tables and indexes, and
  names any views, triggers or routines it skipped).
- **Data browser** for tables and collections.
- **API keys** - give your apps a project-scoped key (`anon` read-only but reads all project data,
  `service` read/write) and use the same rows, documents, query and schema endpoints from curl,
  JavaScript or Python; download a ready-made config JSON per key ([DATA_API.md](DATA_API.md)).
- **AI-agent skill** - the `deploy-website` skill, on [Agensi](https://www.agensi.io), teaches agents
  such as Claude Code how to back a site with Deployer; it always asks which platform to deploy to,
  ordered by your past deployments.
- **MCP server for AI agents** - connect Claude Code or any MCP client to a project with an API key:
  it can read the schema, rows and documents, run queries, and (with a `service` key) change data and
  deploy apps. Copy-ready config under API keys → *Show usage* → *AI agents (MCP)* ([MCP.md](MCP.md)).
- **Command line for headless servers** - `deployer login` prints a link and a code; approve it from
  your phone through the public URL and the terminal (or an AI agent on it) keeps a revocable token:
  create apps, add hostnames, set secrets by typing them on a link it prints (any device), a hidden
  prompt or `--generate`, deploy. No browser or sudo on the server ([CLI.md](CLI.md)).
- **Query console** - SQL and MongoDB shell (`mongosh`) in the browser, per database, with the
  project's roles (viewers are limited to read-only queries) ([QUERY_CONSOLE.md](QUERY_CONSOLE.md)).
- **Full export / import** - one encrypted JSON file with settings, users, projects **and the data
  in your databases**; restore a whole installation or selected projects on another device. Not
  carried: MariaDB views, triggers, routines and events (the import summary lists any left out),
  backup / point-in-time history, deployment history and the audit log.
- **Backups and point-in-time recovery** - every managed database gets a daily encrypted snapshot (the
  newest two are kept). Turn on point-in-time recovery for a data source to restore it to any moment in
  a 7-day window. Risky actions take a safety snapshot first ([BACKUPS.md](BACKUPS.md)).
- **Host devices** - attach spare PCs running Deployer and place managed databases on them; devices
  connect outbound, so no port forwarding ([DEVICES.md](DEVICES.md)).
- **Remote access with your own domain** - link your Cloudflare account and Deployer creates a tunnel
  and DNS records for `https://deployer.example.com` (or a throwaway quick tunnel for testing)
  ([REMOTE_ACCESS.md](REMOTE_ACCESS.md)).
- **Push-to-deploy** - connect GitHub once, pick a repository and Deployer detects how to build it
  (static site, Node, Python or your own Dockerfile) and adds the webhook; every push builds it on this PC and swaps it in behind Caddy with zero downtime,
  rollbacks, build and runtime logs, and `https://shop.example.com` through the same Cloudflare
  tunnel ([DEPLOYMENTS.md](DEPLOYMENTS.md)).
- **On-demand apps for low-power servers** - apps run all the time by default. Give a server app the
  variable `DEPLOYER_ON_DEMAND=1` and it starts when someone visits (a short
  *Starting...* page, then the app), stop after 10 idle minutes, and at most 5 run at once; a 6th visitor
  gets a friendly *All demo slots are in use* page. Static sites and Unity WebGL builds are served as
  plain files with the right `Content-Encoding` and never count. Repositories can describe themselves in
  a `deploy/deployer.json` manifest ([DEPLOYMENTS.md](DEPLOYMENTS.md#on-demand-apps-start-on-visit-stop-when-idle)).
- **Cloud hosting on your own AWS or Firebase account** - pick per app where it runs: this PC, AWS
  (static sites on S3 + CloudFront, full apps on App Runner) or Firebase (Hosting, full apps on Cloud
  Run). Cloud apps keep serving when this PC is off, get custom domains (DNS records created in
  Cloudflare when linked) and are billed by AWS / Google to you; connect an account under
  *Settings → Cloud accounts* ([CLOUD.md](CLOUD.md)). Databases can live there too: create
  or connect an AWS RDS / Aurora database (SQL) or DynamoDB tables (NoSQL, browsed and queried like
  MongoDB, with on-demand backups) from *Add database → In your AWS account*, or connect your Firebase
  project's Cloud Firestore database (collections, subcollections, JSON queries, JSON export) or its
  Realtime Database (a JSON tree browsed branch by branch, edited by path, Firebase's path queries; the
  default one can be created for you) from *Add database → In your Firebase project*; Firebase full apps
  get them with *Database access*. Cloud databases stay up when this PC is off, work with the data API,
  query console and MCP tools like any other database, and deleting a project asks whether to delete or
  keep what Deployer created in your cloud account.
- **Monitoring and alerts** - CPU, memory, disk, every container and app, API traffic and error
  rate on *Settings → Monitoring*; alerts for low disk, crash-looping containers, failed backups, a
  down tunnel and more, sent to your own webhook (Slack, Discord, ntfy)
  ([MONITORING.md](MONITORING.md)).
- **Windows or Linux** - on Windows, Docker Engine in WSL2 by default; on a Linux server (headless is
  fine) straight on Docker with a systemd service and the same `deployer` command. Sized for 4 GB RAM
  machines ([SETUP.md](SETUP.md)).
