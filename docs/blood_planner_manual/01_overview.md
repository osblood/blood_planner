# Overview and Capabilities

**Blood Planner keeps your projects, and tells you what goes wrong before somebody asks.** It has boards, plans, risks, people and money, and it knows how these hang together. The program is called `hplanner`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hplanner` is one of them.

## Why we made it

A list of tasks says what has to be done. It does not say what follows. The delivery of a part is late. Which milestone needs that part? Who waits for it, and what does it cost? Somebody works that out by hand, often on the evening before the meeting.

When the plan, the tasks, the risks and the money are in four places, nobody sees it in time. Here they are in one place and linked to each other, so that the planner can work it out.

## What it does

| Page | What you see or do there |
|---|---|
| **Today** | what needs you, from all projects, and your own work |
| **Board** | cards in columns, with a limit for each column |
| **Plan** | milestones, what must be true for each, and what you deliver |
| **SWOT** | strengths, weaknesses, opportunities and threats, and what answers each risk |
| **People** | who does what, and who has too much in the next 30 days |
| **Money** | planned, spent and expected, and where it will end |
| **To-dos** | your own small tasks, outside the projects |
| **Projects** | all projects, and how each is doing |

## One Window, in Blood Navigator

You open your live Planner workspace inside **Blood Navigator** (`hnav`). It talks to the local `hero_planner` binary RPC service, fits a narrow window too, and switches between Light and Dark at once.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Planner Today dashboard running in Blood Navigator (hnav, Light theme): live KPI cards, Needs attention alerts, Yours to do queue, and Active projects sidebar." -->
![Blood Planner Today dashboard in Blood Navigator (Light theme)](img/01_today_light.png)

<!-- mdbooklet:image width="100%" align="center" caption="The same Today dashboard in the Dark theme." -->
![Blood Planner Today dashboard in the Dark theme](img/08_today_dark.png)

It also makes a report of a project, as PDF, Word and ebook. And you can share a project with another Hero.

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="One planner for your window, the Navigator and agents. Another Hero can have a copy of a project" -->
![Who uses the planner, where the rows are, and how another Hero takes part](svg/parts.svg)

1. You use the window `hplanner_ui`, or the same pages in the Navigator. An agent makes the same calls. All see the same data.
2. `hplanner` is the service on your Hero. It works out what is late and what it will cost from the dates, links and costs that are there. It stores none of that, so it is never old.
3. The rows are in Foundry, the store of a Hero. SQLite has a working copy, for quick answers.
4. For a report it asks the document generator of your Hero.
5. When you share a project, the other Hero gets a copy. Your project stays the real one: changes of the others come to you, in order.

## What makes it different

- **It works out what follows.** A deliverable will be late, so the milestone that needs it moves. The planner says by how many days.
- **A risk leads somewhere.** You attach the work that answers it. A risk without an answer stands at the top, until it has one.
- **Money belongs to the work.** A cost can point at a milestone, a deliverable or a risk. So you see what something costs, and not only how much is gone.
- **You share without a server in between.** The two planners call each other directly. Somebody who is off works on in the copy, and the changes wait up to 7 days.
- **People and agents use the same methods**, and the same rules count for both.

Others do other things better. A planner on the web opens on any computer and on a phone, and you invite somebody with a mail address. Here each of you needs a Hero, or a place on the same one.

## How far it is

- **It works:** all methods of our planner in Rust are written here. Until 30 December 2026 a test compared the two, and the answers were the same.
- **It was killed while 16 programs wrote to it.** What it had answered was still there. When the power of a machine goes, the last second may be lost.
- **Never tried:** a shared project between two real machines. The tests play both sides on one.
- **Sharing needs two settings:** the router of each Hero must let the other in, and both must be contacts of each other. It works only between two Blood planners.

## Where to go

| You want to | Read |
|---|---|
| try it with an example project | [Getting Started](02_getting_started.md) |
| work with cards and to-dos | [Boards and To-dos](03_feature_guides/01_boards_and_todos.md) |
| make a plan, and answer the risks | [Milestones and SWOT](03_feature_guides/02_plans_milestones_and_swot.md) |
| plan people and money | [Team Capacity, Resources, and Budgets](03_feature_guides/03_people_resources_and_money.md) |
| share a project, or make a report | [Sharing, Reports, and Foundry Links](03_feature_guides/04_sharing_reports_and_foundry.md) |
| know how it is made | [Architecture and Data Flow](04_architecture.md) |
| start, stop and repair it | [CLI and Service Operations](05_cli_and_operations.md) |
