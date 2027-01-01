# Overview and Capabilities

Blood Planner (`hplanner`) is a single-binary project planning service and desktop workspace that connects strategic purpose to day-to-day execution. It combines Kanban boards, milestones, requirements, deliverables, SWOT risk tracking, team capacity, budgets, personal to-dos, and cross-Hero project sharing in one unified tool.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hplanner` is one of them.

## Two Native Desktop Experiences

You can open your live Planner workspace either inside **Blood Navigator** (`hnav`) or as a standalone native **BloodHeroUI** window (`hplanner_ui`). Both interfaces talk to the same local `hero_planner` binary RPC service, share identical views and keyboard shortcuts, and support instant Light and Dark theme switching.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Planner Today dashboard running in Blood Navigator (hnav, Light theme): live KPI cards, Needs attention alerts, Yours to do queue, and Active projects sidebar." -->
![Blood Planner Today dashboard in Blood Navigator (Light theme)](img/01_today_light.png)

<!-- mdbooklet:image width="100%" align="center" caption="Standalone native Blood Planner window (hplanner_ui, Dark theme) displaying the same live Today dashboard over binary RPC." -->
![Blood Planner native window in Dark theme](img/08_native_dark.png)

## What You Can Plan and Track

Every project in Blood Planner follows a connected chain from **why** the work exists to **what** ships and **how much** it costs. Because items are linked with typed relationships, the tracking engine continuously calculates schedule slips, overdue cards, unaddressed risks, person over-allocation, and budget overruns.

| Workspace Area | What It Covers | Key Benefit |
|---|---|---|
| **Today** | Cross-project attention signals, items assigned to you, due to-dos, and active projects | Start every morning knowing what is late, slipping, or waiting on you |
| **Projects** | Portfolio view with health badges, search filter, and one-click Maker Shop example | Spot healthy vs. at-risk initiatives at a glance |
| **To-dos** | Fast personal task capture with priority flags, due dates, and 8-second delete undo | Keep personal reminders right beside team projects |
| **Board** | Multi-board Kanban columns, WIP limits, checklists, drag-and-drop, and keyboard moves | Keep active work flowing without overloading your team |
| **Plan** | Milestones with nested requirements (acceptance criteria) and deliverables (checklists) | Trace every task back to what must be true on launch day |
| **SWOT** | Strengths, Weaknesses, Opportunities, Threats, response plans, and a 4×4 Risk Map | Surface unmitigated risks and link them directly to deliverables |
| **People** | Team roster, roles (`Lead`, `Member`, `Viewer`), and 30-day capacity load bars | Catch over-booked team members before deadlines slip |
| **Money** | Cost centers, revenue centers, planned/committed/done ledger, and Cost Over Time chart | Forecast final spend against budget in real time |

## Drop-In Compatibility and Direct Sharing

Blood Planner implements the full `hero_planner` contract—the same schemas, method IDs, answers, and SQLite database layout—while speaking binary RPC exclusively over `rpc_bin.sock`.

- **One service name:** Because `hplanner` registers as `hero_planner`, stop any running Rust `hero_planner` instance before starting `hplanner`.
- **Single-call multi-format reports:** Asking for a project report produces Markdown, PDF, DOCX, and HTML ebook outputs together in `~/hero/var/hero_planner/reports/`.
- **Direct peer-to-peer sharing:** Shared projects synchronize directly between Blood Planner instances over the `guest` RPC domain instead of routing through Communicator messages, keeping offline edits queued for up to 7 days.
