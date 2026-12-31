# CLI and Service Operations

Blood Planner ships as two installed binaries in `~/hero/bin`: **`hplanner`** (the one-binary service with embedded schemas and happs) and **`hplanner_ui`** (the standalone native BloodHeroUI desktop window).

## Standard One-Binary Service Commands

`hplanner` implements the standard Hero one-binary CLI contract. Every inspection command (`--status`, `--list`, `--health`, `--version`, `--info`) also accepts `--json` for scripting.

| Command | Description |
|---|---|
| `hplanner --start` | Start `hplanner` under `hero_proc` (or in `screen` if `hero_proc` is unavailable) |
| `hplanner --stop` | Stop the running service gracefully |
| `hplanner --restart` | Stop and start the service cleanly |
| `hplanner --status` | Check whether the service is running (exit code `0` = running, `3` = stopped) |
| `hplanner --health` | Query the live service over its socket and verify responsiveness |
| `hplanner --logs -n 200` | Print the last 200 lines of service logs (add `-f` to follow live) |
| `hplanner --info` | Display service name, version, and embedded commit hash |
| `hplanner --meta` | Print embedded `oschemas`, `happs`, `happs2`, and flows as JSON |
| `hplanner --register` | Register the service entry in `hero_proc` without starting it |
| `hplanner --delete` | Stop and remove the `hero_proc` entry while preserving binary and database files |
| `hplanner --server` | Run the server directly in the foreground against the default SQLite file |

### Running an Isolated Test Instance

To run a second, isolated planner instance for testing or migration dry runs without touching your live database, pass a custom service name, SQLite file path, and optional Foundry repository name:

```bash
hplanner --server planner_test /tmp/planner_test.sqlite
```

When the optional third repository argument is omitted, the test instance stores rows only in the specified SQLite file and skips Foundry persistence.

## Building, Testing, and Documentation Targets

From the `blood_planner` repository root, use `make` to build, verify, run, and benchmark both the server and native UI:

| Make Target | What It Does |
|---|---|
| `make run` | Build release `hplanner` and `hplanner_ui`, install to `~/hero/bin`, and restart `hplanner` |
| `make app-run` | Build and launch the standalone native `hplanner_ui` window against the running server |
| `make check` | Regenerate contract bindings, verify `gen-check` and linter rules, and run all Blood unit tests |
| `make test-integration` | Run multi-writer and crash-recovery (`kill -9`) integration tests under `hero_proc` |
| `make test-compat` | Run side-by-side Blood vs. Rust contract compatibility checks |
| `make app-test` | Drive the live `hplanner_ui` window off-screen against the real service via `blood-ui-mcp` |
| `make ui-qa` | Capture deterministic Light and Dark QA PNGs and loading strips into `target/snaps/` |
| `make memory` | Benchmark `hplanner` memory footprint beside the Rust `hero_planner` service |
| `make docs-check` | Validate page ordering and link/name hygiene for this manual via `hdocs check` |
| `make docs-build` | Compile this manual to PDF and HTML ebook with strict link and image checks |

## Data Locations and Troubleshooting

| Artifact | Location | Notes |
|---|---|---|
| SQLite working database | `~/hero/var/hero_planner/hero_planner.sqlite` | Created automatically on first start |
| Foundry durable rows | `default/_osis/planner/system` | Authoritative store for main vault (`vid = 0`) |
| Generated reports | `~/hero/var/hero_planner/reports/` | Holds PDF, DOCX, and ebook outputs from `report_build` |
| Binary RPC socket | `$PATH_SOCKETS/local/hero_planner/rpc_bin.sock` | Binary RPC endpoint used by `hnav`, `hplanner_ui`, and `hero_router` |

<!-- mdbooklet:avoid-break-start -->

### Common Operational Issues

- **Service name conflict with Rust `hero_planner`:** Both binaries claim the service name `hero_planner`. Stop and rename or remove the Rust `hero_planner` entry in `hero_proc` before running `hplanner --start`.
- **UI shows offline banner:** Verify `hplanner --status` and `hplanner --health`. If connecting to a custom test instance, set `PLANNER_SERVICE=<name>` before launching `hplanner_ui`.
- **Shared project invitations stay pending:** Confirm that `hero_router` grants the remote Hero peer permission to call `hero_planner/guest` and that both sides are allowed contacts in `blood_communicator`.
- **Foundry links show *not reachable*:** Check that `hero_foundry` is running and healthy; Planner times out Foundry reads after 4 seconds so planning stays responsive.

<!-- mdbooklet:avoid-break-end -->
