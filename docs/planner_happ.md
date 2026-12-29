# The Planner Happ

`services/hero_planner/happs2/planner` is the planner for the Blood Navigator: the same screens as the native window in
`desktop/`, written in hview, on the live service. It goes in the binary, and hnav opens it out of there:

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
| `widgets/board.hview` | The board, with cards that are dragged |
| `widgets/plan.hview` | Milestones, SWOT and risks |
| `widgets/money.hview` | Budget, costs and revenue |
| `widgets/editor.hview` | The panel in which a card is written |
| `widgets/parts.hview` | Small pieces that all of them use |

`python3 examples/test/planner_test.py` in blood_navigator does with it what `desktop/test/window_test.py` does here.
