# Architecture and Data Flow

Blood Planner is engineered as a lean, single-binary service (`hplanner`) with one thin front end: a happ that it carries in it and that Blood Navigator (`hnav`) shows. All business logic, tracking calculations, storage, and peer synchronization live in the server so every client sees identical state.

## System Topology and Service Domains

Clients connect to `hplanner` over the Hero binary RPC Unix socket (`rpc_bin.sock`) authenticated through `hero_router`. Every write method runs inside a single SQLite write transaction (`sql.tx_write`) with four concurrent reader connections, while background tasks flush durable rows to Foundry (`_osis/planner/system`) and exchange change logs with remote peer planners.

```mindmap
# Blood Planner (hplanner)
- Planning & Delivery
  - project (purpose, members, decisions)
  - plan (milestones, requirements, deliverables, SWOT, links)
  - board (Kanban boards and cards)
  - todo (personal task lists)
  - work (cross-project assigned items)
- Resources & Finance
  - resource (places, equipment, services, bookings)
  - money (cost/revenue centers, ledger, currency rates)
  - track (signals, forecasts, load, money over time)
- Integrations & Output
  - code (Hero Foundry repo and issue links)
  - report (PDF, DOCX, and ebook generation via hdocs)
- Collaboration & Operations
  - share (owner invites, copies, refusals)
  - guest (direct peer-to-peer Hero sync endpoint)
  - peers (pending outbound calls and invitations)
  - system (health, demo project, counts, reset)
```

## The Same Contract as the Rust Planner

Blood Planner implements the full `hero_planner` contract: the same schemas, method IDs, answers, and SQLite database layout. It speaks binary RPC only, over `rpc_bin.sock`. It also has the same service name, `hero_planner`, so the two cannot run at the same time. The domains `guest` and `peers` are new here: with them two planners talk to each other directly, and not by messages through a Communicator.

## Storage, Vaults, and Security Boundaries

- **Durable store + fast working copy:** Rows are persisted in **Foundry** under `default/_osis/planner/system` while a local SQLite database at `~/hero/var/hero_planner/hero_planner.sqlite` serves low-latency reads and atomic transactions.
- **Vault isolation:** Requests carrying a non-zero vault ID (`X-VID`) operate in that vault's isolated rows and require Hero admin privileges. Cross-Hero sharing operates exclusively in the main vault (`vid = 0`).
- **Strict caller policy:** Remote Heroes may only invoke methods in the `guest` domain. Internal sharing state tables (`share`, `share_change`, `shared_copy`, `pending_change`, `share_refusal`, `invitation_in`, `telling`, `share_held`) are write-protected against direct RPC tampering; only Planner's own `share` and `guest` handlers mutate them.
- **Non-blocking external I/O:** Calls that talk to external services (`report_build`, `share_invite`, `share_join`, `invite_put`, `project_foundry_push`, `project_foundry_pull`) execute outside the SQLite write lock so local users never stall while waiting on the network.

## Financial Forecast Model

The `track` domain computes monthly cumulative burn and forecast curves directly from cost-center budgets, completed/committed ledger entries, and active resource bookings. The chart below illustrates the Maker Shop cumulative trajectory computed by `track.money_over_time`:

```chart
type    = "line"
title   = "Maker Shop Cumulative Cost Trajectory (EUR)"
x       = ["2026-09", "2026-10", "2026-11", "2026-12", "2027-01", "2027-03", "2027-06", "2027-10"]
y_label = "EUR"

[[series]]
name = "Planned"
data = [0, 14000, 26000, 38000, 50000, 74000, 98000, 123000]

[[series]]
name = "Actual"
data = [0, 28000, 58000, 92400, 110600, 110600, 110600, 110600]

[[series]]
name = "Expected"
data = [0, 28000, 60000, 128000, 148000, 148000, 149000, 149440]
```

## Service Domain Footprint

Blood Planner organizes its 14 OSchema domains (35 schema files in total) into five functional groups. The bar chart shows how schema files are distributed across the contract, with `plan` and `project` carrying the core planning model and `share`/`guest`/`peers` encapsulating peer-to-peer collaboration.

```chart
type  = "bar"
title = "OSchema Files per Functional Group (35 Total)"
x     = ["Plan & Project", "Boards & Tasks", "Money & Resources", "Sharing & Peers", "Track, Code, Report, Sys"]

[[series]]
name = "OSchema files"
data = [13, 7, 4, 7, 4]
```

<!-- mdbooklet:page-break -->
