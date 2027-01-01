# The Planner Happ

`services/hero_planner/happs2/planner` is the planner for the Blood Navigator, written in hview, on the live service.
It goes in the binary, and hnav opens it out of there:

```bash
hnav --app blood_planner/planner
```

| File | What is in it |
|---|---|
| `views/main.hview` | The window: which page shows, the shortcuts and the search |
| `widgets/data.hview` | What is asked of the service, and how it is sorted and counted |
| `widgets/sidebar.hview` | Pages and projects on the left |
| `widgets/pages.hview` | Today, Projects, To-dos |
| `widgets/project.hview` | The head and tabs of one project, its overview and its people |
| `widgets/share.hview` | People on other Heroes: invitations, notes, what is shared |
| `widgets/copies.hview` | Copy a project, make a template of it, save it as a file and read it in again |
| `widgets/board.hview` | The board, with cards that are dragged |
| `widgets/plan.hview` | Milestones, SWOT and risks |
| `widgets/ways.hview` | The plan by state, over time, and from purpose to code |
| `widgets/money.hview` | Budget, costs and revenue |
| `widgets/code.hview` | The repos of a project, and their issues |
| `widgets/report.hview` | The report, to read and as files |
| `widgets/vault.hview` | The planner itself: who you are, how it is, what it holds |
| `widgets/editor.hview` | The panel in which a card is written |
| `widgets/parts.hview` | Small pieces that all of them use |

Another happ opens one item with `hero.planner/?at_project=SID&at_kind=milestone&at_item=SID`; without `at_kind` it is the
project. The kinds are `card`, `milestone`, `requirement`, `deliverable`, `swot`, `entry` and the others of the contract.

`make happ-test` uses it from start to end, on the real service and off the screen: `integration_test/window_test.py` is the
main work, `integration_test/happ_test.py` the rest. The first is also run by blood_navigator, in `examples/test/planner_test.py`.
