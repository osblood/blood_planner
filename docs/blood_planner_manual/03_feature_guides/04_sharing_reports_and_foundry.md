# Cross-Hero Sharing, Reports, and Foundry Links

Beyond local planning, Blood Planner collaborates directly with other Heroes, generates publication-ready reports in multiple formats, and links planning items to live Hero Foundry code repositories.

## Sharing a Project with Another Hero

Blood Planner uses a direct owner-and-copy synchronization model between Heroes over the `share` (local management) and `guest` (remote peer) domains.

### How Synchronization Works

- **Single source of truth:** The inviting Hero owns the canonical project. Every invited peer receives a full local copy under their own Hero's identifiers.
- **Role-scoped edits:** Contributors (`Member` or `Lead`) can edit cards, deliverables, focus sessions, purpose reviews, and code links on their local copy immediately.
- **Offline tolerance (7 days):** Local edits persist at once and queue in order for the owner. If the owner's Hero is offline, edits wait up to 7 days before rolling back with a clear notice.
- **Conflict and refusal clarity:** If the owner rejects a change (for example, due to a role downgrade or rule conflict), the copy reverts that change and records the exact refusal reason.
- **Name collision safety:** Joining a shared project whose name matches an existing local project automatically appends ` (2)` to the local copy name.
- **Contact gating:** Invitations only succeed between allowed contacts registered in `blood_communicator`, verified cryptographically by `hero_router`.

### Required Router Grant for Incoming Peers

External Heroes are blocked by default from every domain except `guest`. To allow another Hero to send invitations and sync changes to your planner, grant that peer access to `hero_planner/guest` in `hero_router`. Without that grant, invitations wait safely and strangers receive the same response as for a non-existent project.

## Generating Project Reports

Use the `report` domain (`report_build`) to compile a project into stakeholder-ready documentation at any point in its lifecycle.

| Report Kind | Intended Audience | What It Includes |
|---|---|---|
| **Weekly** | Core delivery team | Recent progress, upcoming deadlines, open blockers, and active focus items |
| **Status** | Sponsors and stakeholders | Executive health summary, milestone forecasts, budget status, and open risks |
| **Full** | Audits and handoffs | Complete project dossier covering purpose, SWOT, plan, boards, resources, and finances |

Blood Planner requests **PDF, DOCX, and HTML ebook** formats from `blood_doc_generator` (`hdocs`) in a single call, saving all generated artifacts together under `~/hero/var/hero_planner/reports/`.

## Linking Plan Items to Hero Foundry

Through the `code` domain, you can attach any requirement, deliverable, milestone, or card to a **Hero Foundry** repository, file path, milestone, or issue number.

- **Live read-only verification:** Planner queries Foundry read-only with a 4-second timeout per check to display current issue states and repository reachability.
- **Graceful degradation:** If Foundry is temporarily offline or unreachable, Planner marks the link as *not reachable* without blocking edits to your project plan.
- **Project Foundry sync:** In addition to automatic background persistence of rows into Foundry (`default/_osis/planner/system`), explicit `project_foundry_push` and `project_foundry_pull` methods let operators synchronize outside write transactions.
