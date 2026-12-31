# Getting Started: 5-Minute Walkthrough

Get Blood Planner running, explore a complete sample project, and create your first board, milestone, and budget in under five minutes.

## Step 1: Start the Service and Open the App

Make sure `hplanner` is running under `hero_proc`, then launch either the embedded Blood Navigator happ or the standalone native window.

```bash
# Check that the Planner service is running (or start it)
hplanner --status || hplanner --start

# Option A: Open inside Blood Navigator (hnav) from the embedded happ
hnav --app blood_planner/planner

# Option B: Open the standalone native window
hplanner_ui
```

When the service is unreachable, Planner displays an offline banner with a retry button rather than losing your place. Pressing `⌘R` reconnects and reloads all active views.

## Step 2: Explore the Built-In Example Project

If you are opening Planner for the first time with no projects yet, click **Show me an example** on the welcome card (or click **Example** on the **Projects** page).

Planner creates **Maker Shop**—a complete, date-shifted project with two Kanban boards, three milestones, nine requirements, eight deliverables, a nine-item SWOT analysis, five team members, resource bookings, three cost centers, and a full financial ledger. You can click through every tab safely and delete the example project whenever you finish exploring.

## Step 3: Read the Project Overview

Click **Maker Shop** in the left sidebar under **Active projects** to open the **Overview** tab. Every project header shows its live health pill (`On track`, `Needs you`, or `At risk`), a pencil button to edit project metadata, and a primary `+` button whose action adapts to the active tab (`+ Card`, `+ Milestone`, `+ SWOT item`, `+ Person`, or `+ Entry`).

<!-- mdbooklet:image width="100%" align="center" caption="Project Overview for Maker Shop: Cards done progress ring, Next milestone forecast with slip warning, Spent and committed budget bar, Purpose statement, and prioritized Needs attention signals." -->
![Project Overview for Maker Shop](img/02_project_overview.png)

The three summary tiles answer the three executive questions immediately:

1. **Cards done:** Percentage and ratio of non-archived cards sitting in any column marked as done.
2. **Next milestone:** Upcoming target date, met vs. total requirements, and computed slip in days when a linked deliverable forecasts late.
3. **Spent and committed:** Combined spent and committed cost against the project's total cost-center budget.

## Step 4: Create Your First Real Project

1. Click **+ New project** in the top-right corner (or press `⌘N` from **Today** or **Projects**).
2. Enter a **Name**—a name alone is enough to get started. Optionally fill in **Why do we do this?** (your one-sentence purpose), **Who leads it?**, **Currency** (default `EUR`), and **Description**.
3. Click **Create** (or press `⌘S`).

Planner immediately provisions a default Kanban board with five columns (`Backlog`, `This week`, `Doing` with WIP limit 3, `Review`, and `Done`) and opens it so you can add your first card right away.

## Step 5: Navigate Faster with Keyboard Shortcuts

Planner is built for rapid keyboard navigation across both `hnav` and `hplanner_ui` (on Linux and Windows, substitute `Ctrl` for `⌘` and `Alt` for `⌥`).

| Shortcut | Action | Where It Works |
|---|---|---|
| `⌘K` | Open the Command Palette to jump to any page, project, card, milestone, or theme toggle | Anywhere |
| `⌘N` | Create a new project, card, or to-do depending on the current page | Anywhere |
| `⌘S` | Save and close the active right-hand editor drawer | Editor drawer |
| `⌘R` | Reload all live project, board, tracking, and budget data from `hero_planner` | Anywhere |
| `⌥←` / `⌥→` | Move the focused Kanban card one column left or right | Board tab |
| `Enter` | Quickly add a new to-do item or checklist step without leaving the input field | To-dos and checklists |

<!-- mdbooklet:page-break -->
