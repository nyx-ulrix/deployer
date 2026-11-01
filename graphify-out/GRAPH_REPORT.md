# Graph Report - deployer  (2026-11-01)

## Corpus Check
- 525 files · ~650,891 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 11, .conf 2, .toml 1)

## Summary
- 9747 nodes · 34820 edges · 268 communities (236 shown, 32 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 3391 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `764920c2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Ui
- react
- tests/test_query_console.py
- types.ts
- App
- test_auth.py
- Badge
- device_host.py
- test_source_sync.py
- FlatButton
- Device
- routers/transfer.py
- utcnow
- routers/cli_tokens.py
- rtdb.py
- DevicesPage.tsx
- docs/PLATFORMS.md - Platforms and accounts this project uses
- SchemaTab.tsx
- CloudflareSetup.tsx
- source_sync.py
- deploys.ts
- GcpClient
- mcp.py
- services/remote_access.py
- test_monitoring.py
- ControlForm
- routers/cloud.py
- Publish
- provisioning.py
- conftest.py
- firestore.py
- .RenderChildren
- CloudflareClient
- shell_runner.py
- deployer.sh
- PageSpinner
- WizardForm
- Firestore backups as built: new databases, managed exports, scheduled backups, restores
- cn
- dynamo.py
- re
- MongoStore
- terminal.ts
- firestore_admin.py
- source_ops.py
- MCP.md
- README.md
- connections.py
- record
- services/backups.py
- json.ts
- ddl_export.py
- ErrorState
- ThemedForm
- BackupExecutor
- aws_statements
- User
- Job
- Deployer HTTP API v1
- IShellLinkW
- github.py
- User
- JobContext
- NotebookConsole.tsx
- get_sessionmaker
- common.ps1
- App
- react
- docker-compose.yml
- environment
- data.py
- run_query
- DockerCli
- rtdb.ts
- deployer_cli.py
- test_firestore.py
- metrics.py
- services
- create_transfer
- test_cohosting_api.py
- Cloud hosting and databases (AWS, Firebase)
- query_console.py
- JobProgress.tsx
- pytest
- routers/remote_access.py
- test_oauth.py
- deployer.ps1
- UninstallForm
- caddy
- options
- Install-WslEngine
- get_redis
- get_source
- introspection.py
- .feed
- dependencies
- migrate
- test_backups_engine.py
- .TestMarkers
- with
- test_data_sources.py
- test_backup_crypto.py
- add_hostname
- conventions.py
- ApiError
- saved_queries.py
- test_github_actions.py
- C2-3 as built: Cloud Firestore
- query-shell
- .Ask
- QueryEditor.tsx
- test_repo_detect.py
- FakeDynamo
- Query Console
- keepalive.tests.ps1
- AwsClient
- schema.py
- run_local
- crypto.py
- G3 as built: a permissions boundary for the roles Deployer creates
- with
- compilerOptions
- set_transport
- FakeRtdb
- data_sources.py
- test_jobs.py
- sql_read_only_refusal
- useTerminalConsole.ts
- test_cli_client.py
- test_github_integration.py
- test_backups_pitr.py
- devDependencies
- Get-DeployerSource
- mongodb
- compilerOptions
- results.ts
- register_copy_target
- worker
- integration/test_query_console.py
- AuditLog
- create_app
- perform_snapshot
- MarkerKind
- docs/ARCHITECTURE.md - Deployer Architecture
- Core.cs
- supervisor.sh
- Backup
- mongo_snapshot
- images
- FakeCloudflare
- TerminalConsole.tsx
- cli
- sample
- Remote Access & Custom Domains (Cloudflare)
- mongo_snapshot
- apiSnippets.ts
- HANDOVER.md
- active
- backup_engine.py
- find_app
- test_cli_tokens.py
- mariadb_restore
- LocalExecutor
- services
- run_mongosh
- cancel_job
- test_mysql_canceller_kills_the_query_from_a_private_pool
- wslplatform.tests.ps1
- volumes
- steps
- bundle
- test_clean_up_slot_kills_a_real_process
- client.test.ts
- images
- SetupOptions
- By section
- api
- lan.tests.ps1
- jobs
- CONTRIBUTING.md
- healthcheck
- redis
- steps
- WizardPage
- _cloud_cleanup
- test_transfer_stream.py
- models.py
- test_device_rpc.py
- alerts.py
- Backup
- mariadb
- mongodb-upgrade-6
- env
- mongodb-upgrade-8
- json.ts
- error
- Invoke-Preflight
- test_sweep_leftovers_removes_stale_partials_and_temp_databases
- eslint.config.js
- test_container_config.py
- Usability for non-experts
- test_webhook
- linux-installer
- setup-exe
- setup-engine.sh
- test_argon2_runs_at_most_two_at_once
- test_nat_network_runs_against_the_real_botocore_models
- test_real_aws_client_lists_only_tagged_github_roles
- env
- CloudflareError
- _delivery
- cloud_secrets.py
- scripts
- package.json
- _Watchdog
- _find_stale
- CliError
- .stats
- services/__init__.py
- DockerError
- test_dead_code.py
- read_sql_changes
- tsconfig.json
- FakeExecutor
- Invoke-DeployerNative
- query/diff.ts
- install.ps1
- RequestMetricsMiddleware
- docker-entrypoint.sh
- read_mongo_changes
- vite.config.ts
- Firestore point-in-time recovery and deletes (as built)
- .set_aliases
- API runtime dependencies (requirements.txt)
- ThemeProvider.tsx
- Settings
- repoLinks.ts
- entrypoint.sh
- upgrade.sh
- build_image
- _DeployLog
- m_tunnel
- Data API with API keys
- test_cli_provider_tools.py
- CaddyProxyHeaders
- test_api_docs_routes.py
- ci.yml
- release.yml
- deployer-api
- test_release_workflow.py
- Commands
- C2-4 as built: Firebase Realtime Database
- x-mongodb-upgrade
- check
- test_query_docs.py
- cloud_env
- save_state
- 0012_datetime_microseconds.py
- .__getattr__
- driver_kwargs
- test_invite_says_whether_the_link_opens_elsewhere
- main

## God Nodes (most connected - your core abstractions)
1. `ApiError` - 545 edges
2. `DataSource` - 378 edges
3. `App` - 232 edges
4. `Button` - 225 edges
5. `utcnow()` - 204 edges
6. `cn()` - 158 edges
7. `useToast()` - 156 edges
8. `Alert()` - 155 edges
9. `errorMessage()` - 150 edges
10. `User` - 148 edges

## Surprising Connections (you probably didn't know these)
- `Cloud connections` --references--> `encrypt_json()`  [INFERRED]
  docs/CLOUD.md → api/app/crypto.py
- `Data model` --references--> `encrypt_json()`  [INFERRED]
  docs/CLOUD.md → api/app/crypto.py
- `Co-hosted apps (docs/COHOSTING.md "Websites on both PCs")` --references--> `deploy()`  [INFERRED]
  docs/DEPLOYMENTS.md → api/app/routers/apps.py
- `Checked and found OK` --references--> `deploy()`  [INFERRED]
  docs/SECURITY_REVIEW.md → api/app/routers/apps.py
- `How it works` --references--> `logout()`  [INFERRED]
  docs/CLI.md → api/app/routers/auth.py

## Import Cycles
- 3-file cycle: `api/app/services/deployments.py -> api/app/services/jobs.py -> api/app/services/transfer.py -> api/app/services/deployments.py`
- 3-file cycle: `api/app/services/device_host.py -> api/app/services/transfer.py -> api/app/services/devices.py -> api/app/services/device_host.py`
- 4-file cycle: `api/app/services/cloud_deploy.py -> api/app/services/jobs.py -> api/app/services/transfer.py -> api/app/services/deployments.py -> api/app/services/cloud_deploy.py`
- 4-file cycle: `api/app/services/deployments.py -> api/app/services/github_actions.py -> api/app/services/jobs.py -> api/app/services/transfer.py -> api/app/services/deployments.py`
- 4-file cycle: `api/app/services/cohosting.py -> api/app/services/devices.py -> api/app/services/device_host.py -> api/app/services/source_ops.py -> api/app/services/cohosting.py`
- 4-file cycle: `api/app/services/backups.py -> api/app/services/source_ops.py -> api/app/services/cohosting.py -> api/app/services/device_moves.py -> api/app/services/backups.py`
- 4-file cycle: `api/app/services/cohost_apps.py -> api/app/services/cohosting.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/cohost_apps.py`
- 5-file cycle: `api/app/services/cloud_db.py -> api/app/services/jobs.py -> api/app/services/transfer.py -> api/app/services/deployments.py -> api/app/services/cloud_deploy.py -> api/app/services/cloud_db.py`
- 5-file cycle: `api/app/services/cloud_deploy.py -> api/app/services/github_actions.py -> api/app/services/jobs.py -> api/app/services/transfer.py -> api/app/services/deployments.py -> api/app/services/cloud_deploy.py`
- 5-file cycle: `api/app/services/backups.py -> api/app/services/devices.py -> api/app/services/device_host.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/backups.py`
- 5-file cycle: `api/app/services/cli_tokens.py -> api/app/services/devices.py -> api/app/services/device_host.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/cli_tokens.py`
- 5-file cycle: `api/app/services/cohost_apps.py -> api/app/services/device_apps.py -> api/app/services/device_host.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/cohost_apps.py`
- 5-file cycle: `api/app/services/cohost_apps.py -> api/app/services/devices.py -> api/app/services/device_host.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/cohost_apps.py`
- 5-file cycle: `api/app/services/backups.py -> api/app/services/source_ops.py -> api/app/services/cohosting.py -> api/app/services/source_sync.py -> api/app/worker.py -> api/app/services/backups.py`

## Hyperedges (group relationships)
- **Backup protection layers for a managed database** — docs_backups_snapshots, docs_backups_pitr, docs_backups_safety_snapshots, docs_backups_recently_deleted, docs_backups_platform_backup, docs_backups_verification [EXTRACTED 1.00]
- **Device runtime protocol (control channel, RPC routing, methods, transfers)** — docs_devices_control_channel, docs_devices_rpc_routing, docs_devices_rpc_methods, docs_devices_bulk_transfers [EXTRACTED 1.00]
- **Secrets encrypted at rest with MASTER_KEY** — docs_platforms_master_key, docs_platforms_table_instance_settings, docs_platforms_table_github_connections, docs_platforms_table_apps, docs_platforms_table_cloud_connections, docs_platforms_table_data_sources [EXTRACTED 1.00]
- **MCP billable tools gated by confirm_billing** — docs_mcp_confirm_billing_pattern, docs_mcp_tool_set_app_target, docs_mcp_tool_create_cloud_database, docs_mcp_tool_set_build_location, docs_mcp_tool_set_app_secrets_store, docs_mcp_tool_set_app_internet_access [EXTRACTED 1.00]
- **Cloudflare tunnel stack (link, sidecar, supervisor, handshake files, Caddy 8081)** — docs_remote_access_link_step, docs_remote_access_tunnel_sidecar, docs_remote_access_supervisor, docs_remote_access_desired_status_files, docs_remote_access_caddy_8081 [INFERRED 0.85]

## Communities (268 total, 32 thin omitted)

### Community 0 - "Ui"
Cohesion: 0.07
Nodes (15): Card, BorderColor, Fill, Radius, Glyphs, InputBox, Invalid, ProgressLine (+7 more)

### Community 1 - "react"
Cohesion: 0.05
Nodes (174): refresh(), errorMessage(), invalidateProjectSources(), usePlacementOptions(), useProjects(), Backup, BackupSchedule, CloudDatabaseOptions (+166 more)

### Community 2 - "tests/test_query_console.py"
Cohesion: 0.08
Nodes (30): run_sql(), _timeout_statement(), mongo_config(), _fake_proc(), run_fake(), test_mongosh_cursor_batch_and_truncation(), test_mongosh_errors_are_in_band(), test_mongosh_missing_in_sidecar_or_sidecar_down() (+22 more)

### Community 3 - "types.ts"
Cohesion: 0.02
Nodes (159): ApiKey, ApiKeyConfig, ApiKeyCreateResponse, ApiKeyRole, App, AppBuild, AppCloud, AppCreated (+151 more)

### Community 4 - "App"
Cohesion: 0.04
Nodes (65): ProjectAccess, _actions_report(), _add_cloud_domain(), add_domain(), AppCreate, AppFields, AppUpdate, _audit_cohost() (+57 more)

### Community 5 - "test_auth.py"
Cohesion: 0.04
Nodes (67): change_password(), LinkIn, login(), LoginIn, logout(), me(), MeUpdate, oauth_callback() (+59 more)

### Community 6 - "Badge"
Cohesion: 0.06
Nodes (103): useApp(), useDeployment(), useDeployments(), useSyncConflict(), useSyncConflicts(), useSyncHistory(), JsonObject, SyncConflict (+95 more)

### Community 7 - "device_host.py"
Cohesion: 0.03
Nodes (72): ApiError, check_status(), try_source(), _app_id(), _bad(), _check_deploy(), m_logs(), run_device_job() (+64 more)

### Community 8 - "test_source_sync.py"
Cohesion: 0.07
Nodes (30): _merge_warnings(), sync_round(), test_mongodb_two_way_sync(), test_sync_warnings_are_capped(), _conflicts(), _fake_binlog(), gtid(), __init__() (+22 more)

### Community 9 - "FlatButton"
Cohesion: 0.03
Nodes (40): CheckOption, CheckColor, Checked, Description, CheckRow, Detail, SingleLine, State (+32 more)

### Community 10 - "Device"
Cohesion: 0.04
Nodes (71): random_token(), sha256_hex(), CliLogin, CliToken, Device, DeviceEnrollment, DeviceProjectGrant, DeviceUpdate (+63 more)

### Community 11 - "routers/transfer.py"
Cohesion: 0.07
Nodes (28): approve_enrollment(), create_enrollment(), deny_enrollment(), EnrollmentApprove, EnrollmentCreate, EnrollmentDeny, MoveInput, cancel_transfer() (+20 more)

### Community 12 - "utcnow"
Cohesion: 0.03
Nodes (54): QueryRun, RefreshToken, utcnow(), _record_heartbeat(), prune(), delete_before(), get_run(), list_runs() (+46 more)

### Community 13 - "routers/cli_tokens.py"
Cohesion: 0.20
Nodes (13): approve_login(), create_login(), deny_login(), list_tokens(), login_by_code(), LoginAction, LoginCreate, LoginPoll (+5 more)

### Community 14 - "rtdb.py"
Cohesion: 0.10
Nodes (27): _as_doc(), call(), check(), check_key(), check_path(), check_value(), _child(), connection_info() (+19 more)

### Community 15 - "DevicesPage.tsx"
Cohesion: 0.09
Nodes (37): Device, DeviceCapabilities, DeviceMetrics, DeviceRole, DeviceSharingMode, EngineAvailability, ManagedEngine, PlacementOption (+29 more)

### Community 16 - "docs/PLATFORMS.md - Platforms and accounts this project uses"
Cohesion: 0.20
Nodes (24): Cloud phases C1-C3 (AWS, Firebase, cloud databases, Actions builds), docs/PLATFORMS.md - Platforms and accounts this project uses, AWS hosting and databases, deployer-boundary IAM permissions boundary, Three AWS IAM policies: DeployerHosting, DeployerDatabases, DeployerRoles, Cloudflare tunnel and DNS, Cloudflare API token (four permissions), Connect GitHub (push-to-deploy) and webhooks (+16 more)

### Community 17 - "SchemaTab.tsx"
Cohesion: 0.05
Nodes (78): ConventionIssue, LinkCardinality, RelationshipCardinality, SchemaTab, CompareSide, DiagramPane(), edgeTypes, nodeTypes (+70 more)

### Community 18 - "CloudflareSetup.tsx"
Cohesion: 0.07
Nodes (69): CloudflareZone, Domain, ProviderName, ProviderSettings, PublicUrlRequest, PublicUrlResponse, RemoteAccess, RemoteAccessMode (+61 more)

### Community 19 - "source_sync.py"
Cohesion: 0.03
Nodes (65): SourceReplica, SyncConflict, SyncVersion, allocate_offset(), _check_value(), cohost_problem(), conflict_out(), diff() (+57 more)

### Community 20 - "deploys.ts"
Cohesion: 0.07
Nodes (65): useApps(), AppDetectDraft, AppPreset, AppReplica, AppTarget, DeploymentStatus, DeploymentTrigger, DnsRecord (+57 more)

### Community 21 - "GcpClient"
Cohesion: 0.05
Nodes (11): CloudError, _api_error(), GcpClient, _name(), _secret_id(), teardown_steps(), remove_file(), handle() (+3 more)

### Community 22 - "mcp.py"
Cohesion: 0.07
Nodes (64): _call_tool(), _check_args(), _confirmed(), Ctx, _dispatch(), _error_result(), handle(), _limit() (+56 more)

### Community 23 - "services/remote_access.py"
Cohesion: 0.14
Nodes (30): m_tunnel(), get_value(), set_value(), _active_hostnames(), _cached_zones(), _client(), connector_state(), desired_state() (+22 more)

### Community 24 - "test_monitoring.py"
Cohesion: 0.18
Nodes (13): evaluate(), _minute(), record_request(), factory(), host_point(), put_host(), test_alerts_open_hold_and_resolve(), test_backup_failure_and_api_error_rules() (+5 more)

### Community 25 - "ControlForm"
Cohesion: 0.05
Nodes (22): ControlForm, IsBusy, State, LogWindow, ToolbarHeight, OutputWindow, ToolbarHeight, RunState (+14 more)

### Community 26 - "routers/cloud.py"
Cohesion: 0.06
Nodes (54): _audit(), AwsCredentials, _billing(), check_connection(), CloudBackupCreate, CloudDatabaseConnect, CloudDatabaseCreate, CloudRestore (+46 more)

### Community 27 - "Publish"
Cohesion: 0.11
Nodes (7): cache_control(), content_type(), _export(), Publish, poll(), poll(), poll()

### Community 28 - "provisioning.py"
Cohesion: 0.06
Nodes (44): ensure_database(), m_drop(), m_provision(), save_credentials(), drop_copy(), _forget_lock(), provision_target(), _run_move() (+36 more)

### Community 29 - "conftest.py"
Cohesion: 0.06
Nodes (35): get_engine(), set_redis(), _check_mariadb(), _check_mongodb(), _check_redis(), health(), _mongo_client(), auth_headers() (+27 more)

### Community 30 - "firestore.py"
Cohesion: 0.08
Nodes (42): _and(), _bad(), call(), check_path(), collection_entity(), collection_ids(), composite_indexes(), _count() (+34 more)

### Community 32 - "CloudflareClient"
Cohesion: 0.09
Nodes (13): _create_cf_records(), _delete_cf_records(), CloudflareClient, _cname_body(), test_bearer_header_and_verify(), test_check_permissions_all_ok(), test_check_permissions_missing(), test_check_permissions_no_zones_and_no_accounts() (+5 more)

### Community 33 - "shell_runner.py"
Cohesion: 0.09
Nodes (14): _as_uid(), _child_env(), _field(), _kill(), make_server(), do_POST(), _reply(), mongosh_command() (+6 more)

### Community 34 - "deployer.sh"
Cohesion: 0.11
Nodes (78): api_cli(), ask(), assert_restore_folder(), check_port(), cmd_actions(), cmd_autostart(), cmd_backup(), cmd_cli_token() (+70 more)

### Community 35 - "PageSpinner"
Cohesion: 0.05
Nodes (100): ApiClientOptions, client, DownloadResult, FetchFn, isApiError(), isApiStarting(), QueryValue, RequestOptions (+92 more)

### Community 36 - "WizardForm"
Cohesion: 0.09
Nodes (22): SettingsDialog, Autostart, KeepAwake, Lan, Port, IconBadge, Color, Kind (+14 more)

### Community 37 - "Firestore backups as built: new databases, managed exports, scheduled backups, restores"
Cohesion: 0.25
Nodes (8): API, Firestore backups as built: new databases, managed exports, scheduled backups, restores, Managed exports and imports (Backups tab -> Exports to Cloud Storage), MCP, New databases, Not verified against real clouds, Permissions added (Settings -> Cloud accounts guide), Scheduled backups and restores (Backups tab)

### Community 38 - "cn"
Cohesion: 0.06
Nodes (74): saveBlob(), useQueryLog(), useSavedQueries(), useSavedQueryVersion(), useSavedQueryVersions(), BackupCopy, BackupTrigger, useCurrentUser() (+66 more)

### Community 39 - "dynamo.py"
Cohesion: 0.10
Nodes (42): aws_for(), backup_name(), _backup_out(), _bad(), call(), check(), create_backups(), _cursor_in() (+34 more)

### Community 40 - "re"
Cohesion: 0.03
Nodes (89): encrypt_json(), conflict(), CloudConnection, _bad(), check_connection(), config_of(), connection_out(), create_connection() (+81 more)

### Community 41 - "MongoStore"
Cohesion: 0.12
Nodes (5): MongoStore, unext(), _valid_collection(), WriteRejected, FakeStore

### Community 42 - "terminal.ts"
Cohesion: 0.11
Nodes (43): MongoQueryResponse, SqlStatementResult, BOM, Cell, csvField(), exportCsv(), exportFilename(), exportJson() (+35 more)

### Community 43 - "firestore_admin.py"
Cohesion: 0.07
Nodes (36): backup_delete_summary(), backup_out(), bucket_location(), _call(), check_input_uri(), clone_spec(), collection_ids(), create_schedule() (+28 more)

### Community 44 - "source_ops.py"
Cohesion: 0.11
Nodes (36): DataSource, _schema_snapshot(), cloud_out(), get_mongo_db(), introspect_sources(), connection_info(), create_collection(), create_table() (+28 more)

### Community 45 - "MCP.md"
Cohesion: 0.14
Nodes (31): CI job: Linux installer (install, CLI, update, uninstall), anon API key (read-only but reads all project data), mcp.call audit logging (tool name, key id, outcome, never arguments), Connecting, JSON-RPC errors, Limits, Per-project MCP server (POST /v1/projects/<id>/mcp), MCP server for AI agents (+23 more)

### Community 46 - "README.md"
Cohesion: 0.06
Nodes (55): Docker Engine inside the deployer WSL distro (default runtime), Linux server platform (alternative to Windows PC), Windows PC platform (required unless Linux), docs/SETUP.md - Setting up Deployer, Open from any device with your own domain (Cloudflare tunnel), Deploy an app and connect an AI agent (MCP), The deployer command (CLI reference), deployer guide and deployer actions (Linux next-step checks) (+47 more)

### Community 47 - "connections.py"
Cohesion: 0.08
Nodes (26): _require_tls(), build_mongo_client(), build_sql_engine(), cloud_engine(), connection_info(), display_for(), _fingerprint(), friendly_error() (+18 more)

### Community 48 - "record"
Cohesion: 0.11
Nodes (28): backup_schema(), BackupPatch, create_backup(), _decrypted_download(), delete_backup(), diff_backups(), download_backup(), download_deleted_project_backup() (+20 more)

### Community 49 - "services/backups.py"
Cohesion: 0.05
Nodes (68): validation_error(), any_copy(), archive_source_logs(), _artifact_host(), _bucket_keys(), consistent_at(), _default_policy(), _delete_copy_bytes() (+60 more)

### Community 50 - "json.ts"
Cohesion: 0.05
Nodes (26): _connector(), process_redirect(), _describe(), DeviceAgent, _load_link(), read_status(), run_agent(), _send() (+18 more)

### Community 51 - "ddl_export.py"
Cohesion: 0.08
Nodes (32): build_bundle(), _comment_safe(), _commented(), ejson(), export_mongo_source(), export_source(), export_sources(), export_sql_source() (+24 more)

### Community 52 - "ErrorState"
Cohesion: 0.07
Nodes (68): isDeviceOffline(), qk, hasLiveReplica(), useCohostEligibility(), useDataSources(), useDataSourcesWithReplicas(), useProject(), useSchema() (+60 more)

### Community 53 - "ThemedForm"
Cohesion: 0.10
Nodes (7): Json, ThemedForm, IsForcedScale, ResetPasswordDialog, SignInAppsDialog, Current, ProviderName

### Community 55 - "aws_statements"
Cohesion: 0.11
Nodes (17): aws_statements(), requirements(), _actions(), _resources(), test_boundary_document_caps_roles_to_deployer_resources(), test_deployer_user_may_only_write_roles_that_carry_the_boundary(), test_policy_covers_databases_and_scopes_the_firewall(), _size() (+9 more)

### Community 56 - "User"
Cohesion: 0.03
Nodes (125): Base, check_api_key_rate(), load_api_key_access(), load_project_access(), KeyRoutesCORS, ApiKey, InstanceSetting, Project (+117 more)

### Community 57 - "Job"
Cohesion: 0.06
Nodes (36): Job, receive_messages(), _record_progress(), create_move_job(), run_move(), device_source(), fake_client(), test_prune_deletes_old_finished_jobs() (+28 more)

### Community 58 - "Deployer HTTP API v1"
Cohesion: 0.11
Nodes (36): Data sources endpoints and DataSourceInput, Error envelope and common error codes, Health and setup endpoints, Backups, Versions & Recovery, Backups API, Backup data model (jobs, backup_policies, backups, segments, copies), Backup storage and encryption (chunked AES-256-GCM, HKDF), Backups error codes (+28 more)

### Community 59 - "IShellLinkW"
Cohesion: 0.09
Nodes (5): IShellLinkW, ShellLinkCoClass, MEMORYSTATUSEX, NativeMethods, RECT

### Community 60 - "github.py"
Cohesion: 0.05
Nodes (51): GitHubConnection, github_app_forget(), github_connect(), github_disconnect(), github_repos(), github_status(), clone_token(), check_can_build() (+43 more)

### Community 61 - "User"
Cohesion: 0.05
Nodes (54): CliInput, cancel_input(), _cli_row(), create_input(), get_input(), InputCreate, InputField, InputSubmit (+46 more)

### Community 62 - "JobContext"
Cohesion: 0.07
Nodes (49): _job_archive(), _job_copy(), _job_drop(), _job_finalize_delete(), _job_platform_snapshot(), _job_prune(), _job_restore(), _job_snapshot() (+41 more)

### Community 63 - "NotebookConsole.tsx"
Cohesion: 0.13
Nodes (44): useSourceSchema(), SavedQuery, newId(), attachSaved(), CELL_PERSIST_MAX, closeTab(), detachSaved(), EMPTY_NOTEBOOK (+36 more)

### Community 64 - "get_sessionmaker"
Cohesion: 0.06
Nodes (32): _detach(), _find_user(), main(), _oauth_set(), _oauth_write(), _platform_list(), _platform_restore(), _read_json_stdin() (+24 more)

### Community 65 - "common.ps1"
Cohesion: 0.08
Nodes (38): Invoke-StatusJson(), Invoke-Update(), Add-DeployerUserPath(), Assert-DeployerMongoRef(), Assert-DeployerRestoreFolder(), ConvertTo-DeployerStateTable(), Get-DeployerComposeServices(), Get-DeployerHealth() (+30 more)

### Community 66 - "App"
Cohesion: 0.03
Nodes (148): encrypt_secret(), App, AppReplica, Deployment, get_docker(), set_docker(), cloud_url(), out() (+140 more)

### Community 67 - "react"
Cohesion: 0.03
Nodes (74): User, App(), AuthContext, AuthContextValue, AuthStatus, AuthProvider(), { api }, noop() (+66 more)

### Community 68 - "docker-compose.yml"
Cohesion: 0.10
Nodes (39): CI workflow (ci.yml), CI job: API (pytest, ruff), CI job: compose file validation, CI job: dashboard lint, typecheck, test, build, CI job: dashboard and tunnel Docker images, CI job: API image + integration tests (MariaDB, MongoDB, Docker), MongoDB 5.0 to 8.0 upgrade path test, Checks to run before opening a PR (CI runs the same) (+31 more)

### Community 69 - "environment"
Cohesion: 0.13
Nodes (38): environment, ALLOW_SIGNUP, APP_DB_NETWORK, APP_MEM_LIMIT, APP_NETWORK, BACKUP_DIR, CADDY_APPS_DIR, DEPLOYER_ALLOW_INSECURE_PRIMARY (+30 more)

### Community 70 - "data.py"
Cohesion: 0.11
Nodes (24): delete_document(), delete_row(), DocumentInsert, DocumentUpdate, insert_document(), insert_row(), _json_or_text(), list_documents() (+16 more)

### Community 72 - "DockerCli"
Cohesion: 0.08
Nodes (13): DockerCli, on(), _kill(), _watch(), _git_env(), reserved_env(), _checkout(), _drop_build() (+5 more)

### Community 73 - "rtdb.ts"
Cohesion: 0.29
Nodes (13): childPath(), cleanRtdbPath(), isBranch(), isRtdbKey(), parentPath(), preview(), Actions, Branch() (+5 more)

### Community 74 - "deployer_cli.py"
Cohesion: 0.11
Nodes (30): api_from_config(), app_path(), _app_status(), _apply_hint(), ask_secret(), _ask_values(), cmd_alerts(), cmd_app_create() (+22 more)

### Community 75 - "test_firestore.py"
Cohesion: 0.16
Nodes (3): FakeAdmin, FakeFirestore, gcp()

### Community 76 - "metrics.py"
Cohesion: 0.18
Nodes (15): _avg(), container_problem(), containers(), current_host(), _hist(), host_points(), metrics(), p95() (+7 more)

### Community 77 - "services"
Cohesion: 0.07
Nodes (30): build, extra_hosts, image, mem_limit, networks, restart, volumes, context (+22 more)

### Community 78 - "create_transfer"
Cohesion: 0.03
Nodes (42): download_transfer(), iterate(), copy_artifact(), DeviceExecutor, _sized(), _TempArtifact, dump_source(), restore_into() (+34 more)

### Community 79 - "test_cohosting_api.py"
Cohesion: 0.14
Nodes (17): _replica(), team(), test_conflict_list_diff_and_suggestion(), test_copy_job_with_fake_device(), test_create_replica_validation(), test_history_and_restore(), test_manually_paused_copy_still_gets_schema_changes(), test_member_cohost_flag_roles() (+9 more)

### Community 80 - "Cloud hosting and databases (AWS, Firebase)"
Cohesion: 0.06
Nodes (37): enabled(), AppSecrets, Add database -> In your AWS account -> NoSQL, API, API, API, dashboard, MCP, Apps on App Runner, AWS policy split as built: purpose-sized managed policies (+29 more)

### Community 81 - "query_console.py"
Cohesion: 0.16
Nodes (11): _enter_read_only(), _error_text(), _first_keyword(), _is_blank(), _is_timeout(), _leading_keyword(), _ms(), _names_re() (+3 more)

### Community 82 - "JobProgress.tsx"
Cohesion: 0.11
Nodes (28): isJobFinished(), useJob(), ImportJobResult, ImportSummary, JobStatus, JobRow(), JobStatusBadge(), JOB_LABELS (+20 more)

### Community 83 - "pytest"
Cohesion: 0.03
Nodes (68): Domain, create(), env(), sign(), test_app_hostnames(), test_create_list_get_and_roles(), test_database_access_is_admin_only(), test_delete_app_when_cloudflare_fails() (+60 more)

### Community 84 - "routers/remote_access.py"
Cohesion: 0.22
Nodes (17): add_hostname(), delete_stale_records(), get_remote_access(), HostnameBody, link(), LinkBody, PublicUrlBody, quick() (+9 more)

### Community 85 - "test_oauth.py"
Cohesion: 0.20
Nodes (18): _callback(), _error_of(), _link_state(), _start(), test_callback_invalid_or_reused_state(), test_callback_provider_error(), test_callback_requires_same_browser(), test_github_requires_primary_verified_email() (+10 more)

### Community 86 - "deployer.ps1"
Cohesion: 0.17
Nodes (44): Assert-Admin(), Get-Context(), Get-OnOffArgument(), Initialize-Engine(), Invoke-Autostart(), Invoke-Backup(), Invoke-Compose(), Invoke-Config() (+36 more)

### Community 87 - "UninstallForm"
Cohesion: 0.06
Nodes (11): Payload, ProcessResult, ScriptOutput, Integration, StartMenuDir, Phase, Confirm, Done (+3 more)

### Community 88 - "caddy"
Cohesion: 0.10
Nodes (22): internal, internal, command, depends_on, entrypoint, image, mem_limit, networks (+14 more)

### Community 89 - "options"
Cohesion: 0.19
Nodes (19): logging, logging, logging, driver, options, logging, logging, logging (+11 more)

### Community 90 - "Install-WslEngine"
Cohesion: 0.12
Nodes (27): Get-UbuntuWslImage(), Initialize-WslPlatform(), Install-DockerDesktopRuntime(), Install-WslEngine(), Invoke-DryRun(), Test-ExistingRuntime(), Write-DryRunAction(), ConvertTo-DeployerRuntimePath() (+19 more)

### Community 91 - "get_redis"
Cohesion: 0.04
Nodes (42): get_redis(), device_status(), enroll_cancel(), enroll_start(), enroll_status(), EnrollStart, _ensure_poller(), _link_or_none() (+34 more)

### Community 92 - "get_source"
Cohesion: 0.12
Nodes (28): cohosting_eligibility(), create_replica(), delete_replica(), get_conflict(), _key_param(), list_conflicts(), list_replicas(), _replica() (+20 more)

### Community 93 - "introspection.py"
Cohesion: 0.09
Nodes (31): match_entity(), reference_base(), bad(), analyze_documents(), visit(), apply_mongo_indexes(), approximate_row_counts(), bson_type_name() (+23 more)

### Community 94 - ".feed"
Cohesion: 0.19
Nodes (9): count_insert_rows(), _count_row_tuples(), DumpScanner, test_count_insert_rows_ignores_parens_inside_strings(), test_dump_scanner_collects_point_and_counts(), _scan(), test_count_insert_rows_first_line_only(), test_multi_line_extended_insert_as_written_by_mariadb_11() (+1 more)

### Community 95 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, @codemirror/autocomplete@^6.20.3, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-sql@^6.10.0, @codemirror/language@^6.12.4, @dagrejs/dagre@^3.1.1, lucide-react@^1.46.0, react@^19.3.0 (+11 more)

### Community 96 - "migrate"
Cohesion: 0.11
Nodes (20): condition, depends_on, api, mariadb, migrate, mongodb, redis, condition (+12 more)

### Community 97 - "test_backups_engine.py"
Cohesion: 0.15
Nodes (10): binlog_name_with_seq(), binlog_seq(), feed(), name_rewriter(), parse_binlog(), rewrite_dump_line(), _event(), test_binlog_names() (+2 more)

### Community 98 - ".TestMarkers"
Cohesion: 0.11
Nodes (7): CheckResult, Ports, SystemChecks, SystemReport, HasBlocking, HasWarnings, SelfTest

### Community 99 - "with"
Cohesion: 0.10
Nodes (20): with, body, build-args, cache-from, cache-to, context, files, flavor (+12 more)

### Community 100 - "test_data_sources.py"
Cohesion: 0.09
Nodes (9): fake_connect(), project_setup(), sqlite_engine(), test_check_connection_and_delete(), test_deleting_source_removes_links(), test_internal_network_is_refused_for_non_owners(), test_managed_connection_hint_says_database_access_is_needed(), test_managed_create_drops_database_when_commit_fails() (+1 more)

### Community 101 - "test_backup_crypto.py"
Cohesion: 0.05
Nodes (35): body(), backup_key(), BackupCryptoError, DecryptingReader, derive_backup_key(), EncryptingWriter, export_key_material(), _hkdf() (+27 more)

### Community 102 - "add_hostname"
Cohesion: 0.12
Nodes (17): to_api_error(), tunnel_cname_target(), add_hostname(), apps_tunnel_name(), delete_stale_records(), ensure_apps_tunnel(), hostname_in_zone(), _ingress() (+9 more)

### Community 103 - "conventions.py"
Cohesion: 0.13
Nodes (38): check_conventions(), check_links(), check_naming(), check_structure(), _field_is_indexed(), _find_field(), is_boolean_type(), is_plural() (+30 more)

### Community 104 - "ApiError"
Cohesion: 0.08
Nodes (41): check_forbidden(), _coerce_for_column(), _collection(), _db_error(), decode_input(), delete_document(), delete_row(), encode_value() (+33 more)

### Community 105 - "saved_queries.py"
Cohesion: 0.12
Nodes (26): SavedQuery, SavedQueryVersion, _add_version(), _check_source(), _check_version(), create_saved_query(), delete_saved_query(), get_saved_query() (+18 more)

### Community 106 - "test_github_actions.py"
Cohesion: 0.14
Nodes (30): role_name(), role_name_for(), workflow_path(), aws(), by_run(), cloud_app(), committed(), connect_github() (+22 more)

### Community 107 - "C2-3 as built: Cloud Firestore"
Cohesion: 0.15
Nodes (15): cursor(), Add database -> In your Firebase project, Apps on Cloud Run, Browsing, editing, querying, Browsing, editing, querying, C2-3 as built: Cloud Firestore, Data model, MCP (+7 more)

### Community 108 - "query-shell"
Cohesion: 0.11
Nodes (18): cap_add, cap_drop, command, cpus, entrypoint, extra_hosts, image, init (+10 more)

### Community 109 - ".Ask"
Cohesion: 0.05
Nodes (34): AppInfo, DefaultInstallDir, ExePath, PowerShellExe, Ref, Repo, RepoUrl, TroubleshootingUrl (+26 more)

### Community 110 - "QueryEditor.tsx"
Cohesion: 0.09
Nodes (32): DataSourceKind, NotebookCell(), COLLECTION_METHODS, ConsoleAction, CURSOR_METHODS, cursorLine(), DB_METHODS, editorKeys (+24 more)

### Community 111 - "test_repo_detect.py"
Cohesion: 0.06
Nodes (46): provider(), detect(), _detect_dir(), has(), src(), static(), _dirs(), env_keys() (+38 more)

### Community 112 - "FakeDynamo"
Cohesion: 0.08
Nodes (5): aws(), FakeDynamo, _missing(), PitrFake, test_retried_delete_skips_the_protection_switch()

### Community 113 - "Query Console"
Cohesion: 0.10
Nodes (35): Project API keys (dpl_role_random), Data browser (SQL rows, MongoDB documents), Schema endpoints, SchemaLink and ConventionIssue, Platform data model (UUID-keyed MariaDB tables), Database Planning Conventions, Cross-database link (SQL to NoSQL), Cross-database link rules X1-X3, DDL export (SQL, MongoDB, bundle) (+27 more)

### Community 114 - "keepalive.tests.ps1"
Cohesion: 0.07
Nodes (3): Register-DeployerTask(), ConvertTo-DeployerWslPath(), Register-ScheduledTask()

### Community 115 - "AwsClient"
Cohesion: 0.05
Nodes (9): AwsClient, _code(), _unless_gone(), _wrap(), inner(), test_secrets_manager_calls_match_botocore_models(), Not verified against real clouds, Shared, reference-counted, removed with the last user (+1 more)

### Community 116 - "schema.py"
Cohesion: 0.14
Nodes (19): CollectionInput, ColumnReference, ColumnSpec, create_collection(), create_link(), create_table(), delete_link(), _drop() (+11 more)

### Community 117 - "run_local"
Cohesion: 0.12
Nodes (23): build_create_table(), check_collection_name(), check_identifier(), check_type(), _constraint_name(), create_collection(), create_table(), drop_collection() (+15 more)

### Community 118 - "crypto.py"
Cohesion: 0.05
Nodes (42): _b64d(), _b64e(), decrypt_secret(), decrypt_with_passphrase(), _derive(), encrypt_stream_with_passphrase(), chunks(), encrypt_with_passphrase() (+34 more)

### Community 119 - "G3 as built: a permissions boundary for the roles Deployer creates"
Cohesion: 0.67
Nodes (3): Dashboard, API, G3 as built: a permissions boundary for the roles Deployer creates, The threat

### Community 120 - "with"
Cohesion: 0.13
Nodes (15): with, cache, cache-dependency-path, cache-from, cache-to, context, if-no-files-found, load (+7 more)

### Community 121 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection, moduleResolution (+13 more)

### Community 122 - "set_transport"
Cohesion: 0.15
Nodes (8): set_transport(), test_secret_manager_rest_shapes(), test_real_client_admin_and_storage_urls(), handle(), test_real_client_storage_objects(), test_real_client_builds_firestore_urls_and_shares_tokens(), handle(), test_real_client_rtdb_urls_scopes_errors_and_size_cap()

### Community 123 - "FakeRtdb"
Cohesion: 0.24
Nodes (3): _fail(), FakeRtdb, by()

### Community 124 - "data_sources.py"
Cohesion: 0.12
Nodes (20): check_data_source(), _config_hosts(), create_data_source(), data_source_connection(), DataSourceInput, DataSourceUpdate, delete_data_source(), _ensure_name_free() (+12 more)

### Community 125 - "test_jobs.py"
Cohesion: 0.06
Nodes (38): claim(), _clamp(), finish(), handler_for(), HandlerSpec, heartbeat(), Heartbeat, heartbeat_key() (+30 more)

### Community 126 - "sql_read_only_refusal"
Cohesion: 0.19
Nodes (9): mongo_read_only_refusal(), split_sql(), sql_read_only_refusal(), test_mongo_read_only_accepts(), test_mongo_read_only_refuses(), test_read_only_refusals_name_the_word(), test_split_sql_respects_strings_and_comments(), test_sql_read_only_accepts() (+1 more)

### Community 127 - "useTerminalConsole.ts"
Cohesion: 0.16
Nodes (27): QueryRequest, addHistoryEntry(), HISTORY_LIMIT, HistoryEntry, historyKey(), isEntry(), loadHistory(), DEFAULT_PREFS (+19 more)

### Community 128 - "test_cli_client.py"
Cohesion: 0.10
Nodes (30): env_of(), _fill(), _login(), call(), _no_input_request(), _pipe(), test_a_deleted_app_stops_the_wait_and_cancels(), test_alerts_set_on_the_web_then_clear() (+22 more)

### Community 130 - "test_backups_pitr.py"
Cohesion: 0.36
Nodes (11): invalidate(), _iso(), _pause(), _restore(), _run_all(), _snapshot(), _source(), _t_between() (+3 more)

### Community 131 - "devDependencies"
Cohesion: 0.14
Nodes (14): devDependencies, eslint@^10.10.0, jsdom@^30.0.1, tailwindcss@^4.3.3, @types/react@^19.3.0, @types/react-dom@^19.3.0, vite@^8.3.0, vitest@^5.0.1 (+6 more)

### Community 132 - "Get-DeployerSource"
Cohesion: 0.12
Nodes (12): Get-BuildSource(), Get-LocalDeploySource(), Remove-InstallerTempFiles(), Resolve-Source(), Copy-DeployerFiles(), Get-DeployerSource(), Invoke-DeployerRobocopy(), Resolve-DeployerRef() (+4 more)

### Community 133 - "mongodb"
Cohesion: 0.15
Nodes (13): MONGO_INITDB_ROOT_PASSWORD, MONGO_INITDB_ROOT_USERNAME, command, entrypoint, environment, image, mem_limit, networks (+5 more)

### Community 134 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 135 - "results.ts"
Cohesion: 0.15
Nodes (25): SqlQueryResponse, CellOutput(), CellResult, response, addPrimaryKeyQuery(), base64Size(), CellKind, describeQueryError() (+17 more)

### Community 136 - "register_copy_target"
Cohesion: 0.25
Nodes (4): register_copy_target(), register(), register_device_executor_factory(), test_executor_for_routes_devices()

### Community 137 - "worker"
Cohesion: 0.15
Nodes (13): disable, worker, command, entrypoint, extra_hosts, healthcheck, image, mem_limit (+5 more)

### Community 138 - "integration/test_query_console.py"
Cohesion: 0.16
Nodes (19): mariadb(), mongo(), run(), sh(), test_mariadb_error_mid_way_keeps_earlier_results(), test_mariadb_multi_statement_script(), test_mariadb_read_only_session(), test_mariadb_session_state_does_not_leak() (+11 more)

### Community 139 - "AuditLog"
Cohesion: 0.02
Nodes (168): decrypt_json(), AuditLog, set_factory(), instance_role_name(), resource_name(), site_id(), set_factory(), set_enabled() (+160 more)

### Community 140 - "create_app"
Cohesion: 0.08
Nodes (24): seal_process(), _body(), install_error_handlers(), _api_error(), _http(), _unhandled(), _validation(), create_app() (+16 more)

### Community 141 - "perform_snapshot"
Cohesion: 0.09
Nodes (18): _copy_destination(), _final_snapshot_detached(), progress(), perform_snapshot(), _record_snapshot(), replicate(), _snapshot_failed(), _try_copy() (+10 more)

### Community 142 - "MarkerKind"
Cohesion: 0.17
Nodes (11): Marker, MarkerKind, Check, Done, Error, None, Other, RebootRequired (+3 more)

### Community 143 - "docs/ARCHITECTURE.md - Deployer Architecture"
Cohesion: 0.18
Nodes (14): Deployer HTTP API v1, Auth endpoints (signup, login, refresh, OAuth), Export and import endpoints, Members and invites endpoints, OAuth callback redirect flow, Projects endpoints, Role hierarchy viewer<developer<admin<owner, docs/ARCHITECTURE.md - Deployer Architecture (+6 more)

### Community 144 - "Core.cs"
Cohesion: 0.15
Nodes (4): DeployerSetup, DeployerCli, Internet, Shell

### Community 145 - "supervisor.sh"
Cohesion: 0.37
Nodes (17): capture_quick_url(), child_alive(), forward_file(), forward_logs(), log(), now_epoch(), now_iso(), pid_alive() (+9 more)

### Community 146 - "Backup"
Cohesion: 0.11
Nodes (27): BackupLogSegment, BackupPolicy, new_id(), _columns(), contiguous(), _covers(), covers_anchor(), _follows() (+19 more)

### Community 147 - "mongo_snapshot"
Cohesion: 0.10
Nodes (22): BackupEngineError, _check_exit(), _fetch_binlog(), mariadb_defaults_file(), mongo_config_file(), mongo_root_uri(), _mongorestore(), _option_value() (+14 more)

### Community 148 - "images"
Cohesion: 0.18
Nodes (12): name, runs-on, steps, strategy, component, context, images, strategy (+4 more)

### Community 149 - "FakeCloudflare"
Cohesion: 0.15
Nodes (5): set_transport(), fake_cf(), fake_cf(), FakeCloudflare, _ok()

### Community 150 - "TerminalConsole.tsx"
Cohesion: 0.17
Nodes (20): ModeSwitch(), PendingWriteAlert(), ReadOnlyBadge(), RowsSelect(), TimeoutSelect(), withCurrent(), MAX_ROWS_OPTIONS, TIMEOUT_OPTIONS (+12 more)

### Community 151 - "cli"
Cohesion: 0.12
Nodes (9): cli(), urlopen(), _fail_on(), _http_error(), test_ctrl_c_cancels_the_request(), interrupt(), test_ctrl_c_exits_130_even_when_the_cancel_fails(), test_poll_gives_up_on_a_404_and_cancels() (+1 more)

### Community 152 - "sample"
Cohesion: 0.20
Nodes (6): _iso(), sample(), sample_loop(), FakeDocker, test_docker_stats_parses_ps_inspect_and_stats(), test_sample_writes_bounded_host_series_and_containers()

### Community 153 - "Remote Access & Custom Domains (Cloudflare)"
Cohesion: 0.21
Nodes (18): Instance settings and users endpoints, Remote Access & Custom Domains (Cloudflare), Add hostname (ingress rules and proxied CNAME), Remote access API, Cloudflare API token requirements, Remote access data model (settings, domains), desired.json / status.json handshake, Remote access error codes (+10 more)

### Community 154 - "mongo_snapshot"
Cohesion: 0.21
Nodes (14): ArtifactWriter, compare_counts(), _index_path(), _load_index(), mariadb_archive_logs(), mariadb_current_point(), _mariadb_log_bin_enabled(), mariadb_snapshot() (+6 more)

### Community 155 - "apiSnippets.ts"
Cohesion: 0.23
Nodes (13): buildSnippets(), joinUrl(), KEY_PLACEHOLDER, McpInput, render(), Req, requests(), Snippet (+5 more)

### Community 156 - "HANDOVER.md"
Cohesion: 0.09
Nodes (33): Release workflow (release.yml), Release job: build and push GHCR images, Release job: build, self-test and sign DeployerSetup.exe, Release job: CI gate (calls ci.yml), Notes for AI agents (skill copy, MCP, graphify), Everyday commands, Fable 5.1 vetting pass (Fix V-01..V-07, L-01..L-09), For AI agents (+25 more)

### Community 157 - "active"
Cohesion: 0.18
Nodes (11): dismiss_alert(), get_metrics(), get_summary(), list_alerts(), snooze_alert(), SnoozeBody, WebhookTestBody, active() (+3 more)

### Community 158 - "backup_engine.py"
Cohesion: 0.10
Nodes (24): ensure_mongo_replica_set(), _latest_oplog_ts(), mongo_archive_logs(), _mongo_build_oplog(), _mongo_client(), _mongo_collections(), _mongo_load_archive(), _mongo_replay() (+16 more)

### Community 159 - "find_app"
Cohesion: 0.14
Nodes (11): all_apps(), Api, ask_web(), _cancel_input(), _cloudflare_stale(), cmd_ask(), find_app(), find_project() (+3 more)

### Community 160 - "test_cli_tokens.py"
Cohesion: 0.19
Nodes (14): _approve(), bearer(), _login(), _poll(), test_deny_and_expiry(), test_disabled_user_and_unknown_tokens_are_refused(), test_full_login_flow(), test_list_and_revoke() (+6 more)

### Community 161 - "mariadb_restore"
Cohesion: 0.20
Nodes (18): check_db_name(), _load_dump(), _managed_user_for(), _mariadb_clear(), _mariadb_create_db(), _mariadb_drop_db(), _mariadb_exec(), _mariadb_objects() (+10 more)

### Community 162 - "LocalExecutor"
Cohesion: 0.14
Nodes (5): node_for(), backup_root(), LocalExecutor, _load_plugins(), main()

### Community 163 - "services"
Cohesion: 0.18
Nodes (10): command, volumes, volumes, volumes, services, api, migrate, query-shell (+2 more)

### Community 164 - "run_mongosh"
Cohesion: 0.13
Nodes (12): _call_shell(), _clamp(), _connect_uri(), _first_line(), parse_shell_output(), run_mongosh(), run_query(), _shell_error_message() (+4 more)

### Community 165 - "cancel_job"
Cohesion: 0.23
Nodes (4): cancel_job(), get_job(), _get_job(), list_jobs()

### Community 168 - "volumes"
Cohesion: 0.18
Nodes (11): volumes, backups, caddy_apps, caddy_config, caddy_data, mariadb_conf, mariadb_data, mongodb_config (+3 more)

### Community 169 - "steps"
Cohesion: 0.36
Nodes (11): steps, steps, steps, steps, steps, steps, if, name (+3 more)

### Community 170 - "bundle"
Cohesion: 0.20
Nodes (11): name, needs, permissions, runs-on, jobs, bundle, tests, contents (+3 more)

### Community 172 - "client.test.ts"
Cohesion: 0.16
Nodes (14): ApiError, buildQuery(), codeForStatus(), createApiClient(), download(), emit(), request(), send() (+6 more)

### Community 173 - "images"
Cohesion: 0.18
Nodes (11): name, needs, permissions, runs-on, strategy, component, context, images (+3 more)

### Community 174 - "SetupOptions"
Cohesion: 0.18
Nodes (8): SetupOptions, Autostart, DesktopShortcut, EnableLan, InstallDir, KeepAwake, Port, Runtime

### Community 175 - "By section"
Cohesion: 0.15
Nodes (12): _outcome(), 11. Docs and the deploy-website skill vs the code, 12. Test suite, CI health, dead code, 13. Non-expert usability walkthrough, 1. API core: auth, sessions, OAuth, invites, members, setup, instance settings, errors, rate limits, 2. Data sources, connections, provisioning, schema, data browser, DDL export, 3. Query console, query log, saved queries, 4. Backups, PITR, jobs, worker, export/import (+4 more)

### Community 176 - "api"
Cohesion: 0.20
Nodes (10): defaults, name, runs-on, defaults, name, runs-on, run, api (+2 more)

### Community 177 - "lan.tests.ps1"
Cohesion: 0.18
Nodes (5): Add-DeployerFirewallRule(), Enable-DeployerLanAccess(), Get-DeployerNonPrivateNetworks(), Write-DeployerNetworkProfileWarning(), Get-NetConnectionProfile()

### Community 178 - "jobs"
Cohesion: 0.20
Nodes (10): name, runs-on, name, runs-on, name, runs-on, jobs, compose (+2 more)

### Community 179 - "CONTRIBUTING.md"
Cohesion: 0.15
Nodes (14): CI job: Windows installer checks and DeployerSetup.exe, Checks (run before opening a PR - CI runs the same), Commits and PRs (tests, Alembic migration, MIT license), Commits and pull requests, Contributing to Deployer, Development setup, Ground rules, Layout (+6 more)

### Community 180 - "healthcheck"
Cohesion: 0.53
Nodes (9): healthcheck, interval, retries, start_period, test, timeout, healthcheck, healthcheck (+1 more)

### Community 181 - "redis"
Cohesion: 0.22
Nodes (9): REDISCLI_AUTH, command, environment, image, mem_limit, networks, restart, volumes (+1 more)

### Community 182 - "steps"
Cohesion: 0.33
Nodes (9): steps, steps, steps, id, if, name, run, shell (+1 more)

### Community 183 - "WizardPage"
Cohesion: 0.22
Nodes (9): WizardPage, Checks, Docker, Error, Finish, Install, Options, Reboot (+1 more)

### Community 184 - "_cloud_cleanup"
Cohesion: 0.14
Nodes (10): _cloud_cleanup(), enqueue_delete(), is_created(), enqueue_teardown(), resources(), cancel_setup(), enqueue_removal(), resources() (+2 more)

### Community 185 - "test_transfer_stream.py"
Cohesion: 0.07
Nodes (16): invalid(), _JsonReader, read_data_entry(), _stream_parts(), _Writer, test_remove_or_demote_lists_keys_to_rotate(), make_key(), _dump() (+8 more)

### Community 186 - "models.py"
Cohesion: 0.02
Nodes (71): get_settings(), identity_out(), iso(), user_out(), _connect_args(), collect_metrics(), _cpu_percent(), disk_space() (+63 more)

### Community 187 - "test_device_rpc.py"
Cohesion: 0.22
Nodes (10): _fresh(), _hello(), test_call_offline_device(), test_call_timeout(), test_disabling_device_closes_socket(), test_websocket_call_flow(), caller(), test_websocket_progress_updates_job() (+2 more)

### Community 188 - "alerts.py"
Cohesion: 0.28
Nodes (13): _api_rule(), _backup_rules(), _cloud_cleanup_rule(), Condition, conditions(), _container_rules(), _fmt_age(), _fmt_gb() (+5 more)

### Community 189 - "Backup"
Cohesion: 0.05
Nodes (61): Backup, BackupCopy, sha256_file(), backup_out(), backups_out(), copies_by_artifact(), delete_artifact_rows(), delete_backup() (+53 more)

### Community 190 - "mariadb"
Cohesion: 0.29
Nodes (7): command, image, mem_limit, networks, restart, volumes, mariadb

### Community 191 - "mongodb-upgrade-6"
Cohesion: 0.13
Nodes (14): entrypoint, image, mem_limit, network_mode, profiles, volumes, entrypoint, image (+6 more)

### Community 192 - "env"
Cohesion: 0.25
Nodes (7): run(), env(), call(), rpc(), test_document_tools(), recorder(), fn()

### Community 193 - "mongodb-upgrade-8"
Cohesion: 0.29
Nodes (7): entrypoint, image, mem_limit, network_mode, profiles, volumes, mongodb-upgrade-8

### Community 194 - "json.ts"
Cohesion: 0.23
Nodes (10): JsonParse, cmd_login(), cmd_logout(), config_path(), _home(), _is_root(), load_config(), local_url() (+2 more)

### Community 195 - "error"
Cohesion: 0.17
Nodes (13): error(), primary(), 8. Windows setup wizard and Deployer Control (C# WinForms), API, C2-1 as built: cloud databases in AWS (RDS / Aurora), Data model, Networking (the trade-off), Not verified against real clouds (+5 more)

### Community 196 - "Invoke-Preflight"
Cohesion: 0.57
Nodes (5): Invoke-Preflight(), Get-DeployerAppPortUsers(), Test-DeployerAppPort(), Get-NetTCPConnection(), Get-Process()

### Community 198 - "eslint.config.js"
Cohesion: 0.18
Nodes (10): @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.7, globals@^17.12.0, typescript-eslint@^8.70.0, @eslint/js, eslint-plugin-react-hooks, eslint-plugin-react-refresh (+2 more)

### Community 199 - "test_container_config.py"
Cohesion: 0.24
Nodes (7): read(), test_api_healthcheck_and_backup_dir_live_in_compose_only(), test_caddy_lets_every_import_upload_through(), test_migrations_run_to_completion_before_the_api_starts(), test_query_shell_sidecar_holds_no_secrets(), test_security_headers_are_set_by_caddy_not_nginx(), test_untrusted_containers_share_no_network_with_the_api()

### Community 200 - "Usability for non-experts"
Cohesion: 0.09
Nodes (21): Checklist, Critical, Deployer audit - 2026-09-28, Executive summary, High, Journey 1: Install on an old PC, Journey 2: First run and owner account, Journey 3: Create a project, a table and some rows (+13 more)

### Community 201 - "test_webhook"
Cohesion: 0.20
Nodes (7): test_webhook(), deliver(), deliver_async(), post_webhook(), validate_webhook_url(), bad(), test_deliver_retries_with_backoff()

### Community 202 - "linux-installer"
Cohesion: 0.33
Nodes (6): NO_COLOR, linux-installer, env, name, runs-on, timeout-minutes

### Community 203 - "setup-exe"
Cohesion: 0.40
Nodes (5): HAS_SIGNING_CERT, setup-exe, env, name, runs-on

### Community 204 - "setup-engine.sh"
Cohesion: 0.47
Nodes (4): DEBIAN_FRONTEND, enable_unit(), log(), setup-engine.sh script

### Community 205 - "test_argon2_runs_at_most_two_at_once"
Cohesion: 0.83
Nodes (4): test_argon2_runs_at_most_two_at_once(), hash(), _track(), verify()

### Community 206 - "test_nat_network_runs_against_the_real_botocore_models"
Cohesion: 0.09
Nodes (14): free_blocks(), _nat_alive(), nat_name(), _ours(), _public_subnet(), test_ensure_vpc_connector_runs_against_the_real_botocore_models(), test_nat_helpers(), test_nat_network_runs_against_the_real_botocore_models() (+6 more)

### Community 208 - "env"
Cohesion: 0.67
Nodes (3): WINDOWS_SIGNING_PASSWORD, WINDOWS_SIGNING_PFX, env

### Community 210 - "_delivery"
Cohesion: 0.17
Nodes (5): _delivery(), github_app_created(), github_app_manifest(), github_app_status(), github_app_webhook()

### Community 211 - "cloud_secrets.py"
Cohesion: 0.23
Nodes (8): cleanup(), resources(), _save_stored(), secret_name(), split(), _stored(), sync(), teardown_steps()

### Community 212 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 213 - "package.json"
Cohesion: 0.22
Nodes (8): @types/node@^22.20.3, typescript@~6.0.3, name, private, type, version, @types/node, typescript

### Community 214 - "_Watchdog"
Cohesion: 0.29
Nodes (3): _Watchdog, 3. Running a query in the console or notebook, SQL

### Community 215 - "_find_stale"
Cohesion: 0.18
Nodes (5): fetch_zones(), _find_stale(), _record_host(), stale_records(), test_pagination_accounts_zones_and_records()

### Community 216 - "CliError"
Cohesion: 0.20
Nodes (7): test_conftest_removes_its_temp_dir_at_exit(), CliError, cmd_google_apis(), cmd_webhook(), _last_line(), _run(), _transient()

### Community 217 - ".stats"
Cohesion: 0.15
Nodes (10): parse_size(), _percent(), text(), Alerts, API, API key rate limit, Monitoring and alerts, Not covered (yet) (+2 more)

### Community 218 - "services/__init__.py"
Cohesion: 0.03
Nodes (91): _oauth_status(), _stored_secret(), api_key_not_allowed(), bearer_token(), client_ip(), decode_access_token(), get_current_user(), require_instance_owner() (+83 more)

### Community 219 - "DockerError"
Cohesion: 0.20
Nodes (8): DockerError, move_legacy_app_containers(), fail(), fail(), gone(), test_worker_moves_old_app_containers_off_the_api_network(), no_apps_network(), run()

### Community 220 - "test_dead_code.py"
Cohesion: 0.29
Nodes (5): test_a_name_used_only_by_tests_is_dead(), test_no_unreferenced_top_level_names(), _top_level_names(), _is_fixture(), test_no_fixture_is_imported_from_a_test_module()

### Community 221 - "read_sql_changes"
Cohesion: 0.05
Nodes (22): m_sync_mongo_apply(), m_sync_sql_apply(), _sync_database(), apply_local(), check_changes(), dec(), DeviceSide, enc() (+14 more)

### Community 224 - "Invoke-DeployerNative"
Cohesion: 0.11
Nodes (19): Find-Python(), Invoke-PythonCli(), Test-CliCommand(), Test-CliSignedIn(), ConvertTo-DeployerArgument(), Disable-DeployerLanAccess(), Get-DeployerAcPowerIndex(), Get-DeployerAcPowerTimeoutMinutes() (+11 more)

### Community 225 - "query/diff.ts"
Cohesion: 0.32
Nodes (9): DIFF_MAX_LINES, DiffLine, diffStats(), lineDiff(), lines(), render(), DiffDialog(), DiffView() (+1 more)

### Community 226 - "install.ps1"
Cohesion: 0.09
Nodes (17): Get-InstallerArgumentString(), Get-InstallerCliHint(), Get-SystemFacts(), Register-ResumeAfterReboot(), Request-Reboot(), Show-DockerDesktopNotice(), Write-CheckResult(), Write-InstallStep() (+9 more)

### Community 229 - "read_mongo_changes"
Cohesion: 0.17
Nodes (5): _dumps_token(), ext(), _mongo_change(), read_mongo_changes(), test_big_mongo_document_is_sent_in_a_batch_of_its_own()

### Community 230 - "vite.config.ts"
Cohesion: 0.40
Nodes (4): @tailwindcss/vite@^4.3.3, @vitejs/plugin-react@^6.1.1, @tailwindcss/vite, @vitejs/plugin-react

### Community 231 - "Firestore point-in-time recovery and deletes (as built)"
Cohesion: 0.33
Nodes (6): API, Deletes (Backups tab; typed name), Firestore point-in-time recovery and deletes (as built), MCP, Not verified against real clouds, Point-in-time recovery (Backups tab -> Point-in-time recovery)

### Community 233 - "API runtime dependencies (requirements.txt)"
Cohesion: 0.20
Nodes (12): API runtime dependencies (requirements.txt), alembic, argon2-cffi (password hashing), cryptography, API dev and test dependencies (requirements-dev.txt), fakeredis, pytest, ruff (+4 more)

### Community 234 - "ThemeProvider.tsx"
Cohesion: 0.26
Nodes (9): labels, next, initialMode(), subscribe(), ThemeProvider(), THEME_STORAGE_KEY, ThemeContext, ThemeContextValue (+1 more)

### Community 236 - "repoLinks.ts"
Cohesion: 0.50
Nodes (3): blob, raw, repoLinks()

### Community 239 - "build_image"
Cohesion: 0.20
Nodes (7): build_image(), API (`/v1/projects/{pid}`), Co-hosting: live two-way database copies and failover websites, Honest limits (phase 2), Honest limits (shown in the dashboard where they matter), Roles, Websites on both PCs (phase 2 - built)

### Community 241 - "m_tunnel"
Cohesion: 0.24
Nodes (7): fix_state_ownership(), _read_json(), read_status(), state_dir(), sync_desired(), sync_on_startup(), test_worker_gives_a_root_owned_state_volume_back_to_uid_10001()

### Community 242 - "Data API with API keys"
Cohesion: 0.22
Nodes (9): rows(), Calling from a browser, Config file, Data API with API keys, Queries, Rotating a key, Rows (SQL sources), Schema (+1 more)

### Community 243 - "test_cli_provider_tools.py"
Cohesion: 0.26
Nodes (7): _fake_run(), run(), test_google_apis_needs_gcloud_signed_in(), test_google_apis_takes_the_project_from_the_apps_client_id(), answers(), test_webhook_through_gh_sends_the_secret_on_stdin_only(), test_webhook_without_a_connection_or_gh_says_what_to_do()

### Community 245 - "CaddyProxyHeaders"
Cohesion: 0.22
Nodes (4): CaddyProxyHeaders, _is_ip(), test_forwarded_headers_count_only_from_caddy(), _through()

### Community 246 - "test_api_docs_routes.py"
Cohesion: 0.43
Nodes (5): _documented(), _norm(), _paths(), _routes(), test_documented_endpoints_exist()

### Community 247 - "ci.yml"
Cohesion: 0.17
Nodes (11): concurrency, cancel-in-progress, group, name, permissions, contents, branches, True (+3 more)

### Community 248 - "release.yml"
Cohesion: 0.33
Nodes (5): name, permissions, tags, True, push

### Community 251 - "test_release_workflow.py"
Cohesion: 0.33
Nodes (3): _permissions(), test_images_wait_for_ci_and_prereleases_skip_latest(), test_release_workflow_permissions_are_per_job()

### Community 252 - "Commands"
Cohesion: 0.29
Nodes (7): Commands, Google sign-in for your apps, How it works, Input requests, Instance settings without sudo, Sign in, The `deployer` command line (no browser, no sudo)

### Community 253 - "C2-4 as built: Firebase Realtime Database"
Cohesion: 0.22
Nodes (9): Add database -> In your Firebase project -> Realtime Database, API, Apps on Cloud Run, Browsing, editing, querying, C2-4 as built: Firebase Realtime Database, Data model, MCP, Not verified against real clouds (+1 more)

### Community 254 - "x-mongodb-upgrade"
Cohesion: 0.33
Nodes (6): x-mongodb-upgrade, entrypoint, mem_limit, network_mode, profiles, volumes

### Community 255 - "check"
Cohesion: 0.40
Nodes (3): check(), database_problem(), list_databases()

### Community 257 - "cloud_env"
Cohesion: 0.50
Nodes (3): cloud_env(), Apps, C2 - cloud databases (what is left)

### Community 259 - "0012_datetime_microseconds.py"
Cohesion: 0.83
Nodes (3): downgrade(), _set_fsp(), upgrade()

## Knowledge Gaps
- **145 isolated node(s):** `deployer-api`, `RFC-5987`, `RFC-4180`, `Checking`, `Running` (+140 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2579 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ApiError` connect `device_host.py` to `tests/test_query_console.py`, `App`, `test_auth.py`, `test_source_sync.py`, `Device`, `routers/transfer.py`, `utcnow`, `routers/cli_tokens.py`, `perform_snapshot`, `rtdb.py`, `integration/test_query_console.py`, `source_sync.py`, `mongo_snapshot`, `GcpClient`, `mcp.py`, `services/remote_access.py`, `routers/cloud.py`, `provisioning.py`, `active`, `backup_engine.py`, `firestore.py`, `conftest.py`, `Job`, `run_mongosh`, `dynamo.py`, `re`, `MongoStore`, `firestore_admin.py`, `source_ops.py`, `connections.py`, `record`, `services/backups.py`, `json.ts`, `By section`, `User`, `_cloud_cleanup`, `models.py`, `test_transfer_stream.py`, `github.py`, `User`, `alerts.py`, `Backup`, `get_sessionmaker`, `JobContext`, `App`, `test_device_rpc.py`, `data.py`, `run_query`, `test_webhook`, `create_transfer`, `test_cohosting_api.py`, `query_console.py`, `_delivery`, `pytest`, `services/__init__.py`, `get_redis`, `get_source`, `read_sql_changes`, `introspection.py`, `read_mongo_changes`, `add_hostname`, `ApiError`, `saved_queries.py`, `schema.py`, `run_local`, `crypto.py`, `data_sources.py`, `check`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Are the 153 inferred relationships involving `ApiError` (e.g. with `_oauth_set()` and `_platform_restore()`) actually correct?**
  _`ApiError` has 153 INFERRED edges - model-reasoned connections that need verification._
- **What connects `deployer-api`, `RFC-5987`, `RFC-4180` to the rest of the system?**
  _145 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Ui` be split into smaller, more focused modules?**
  _Cohesion score 0.074034902168165 - nodes in this community are weakly interconnected._
- **Why does `WizardForm` connect `WizardForm` to `Ui`, `.TestMarkers`, `FlatButton`, `.Ask`, `SetupOptions`, `Core.cs`, `ThemedForm`, `UninstallForm`, `ControlForm`, `models.py`, `IShellLinkW`, `WizardPage`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 300 inferred relationships involving `DataSource` (e.g. with `create_replica()` and `_replica()`) actually correct?**
  _`DataSource` has 300 INFERRED edges - model-reasoned connections that need verification._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.04534917415241959 - nodes in this community are weakly interconnected._