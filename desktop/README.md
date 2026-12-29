# The planner in a window

`planner_app`, a native window on the service `blood_planner` of this Hero, made with
[BloodHeroUI](https://porabuild.com/bloodheroui/).

```bash
make run        # the server, under hero_proc
make app-run    # builds the window and opens it
make app-test   # does the main work in it, on the real server, in a window that is not on the screen
```

| Page | What it is for |
|---|---|
| Today | what is late, at risk or without an answer, over all projects, and what is yours to do |
| Projects | all of them, with how each does |
| To-dos | type, press Enter, tick. A deleted one can be brought back for a few seconds |
| Overview, Board | how the project does; cards that are dragged from column to column |
| Plan, SWOT | milestones with what they need and what ships in them; where the project stands, with a map of the risks |
| People, Money | who has how much time; budgets, costs and revenue over time |

**Attach** links things: a SWOT item with the deliverable that answers it, a deliverable with its milestone. It
works from both ends, in the list and in the editor: type a few letters and press Enter.

`⌘K` finds everything, `⌘N` makes something new, `⌘S` saves the editor, `⌘R` reads again. With `⌥←` and `⌥→` the
card that has the focus goes to the next column. `PLANNER_SERVICE` names another service than `blood_planner`.

| File | What it holds |
|---|---|
| `main.blood` | the session with the service, and what happens when it is away |
| `model.blood` | what the window shows, and every message |
| `update.blood` | what each message does |
| `calls.blood` | what is asked of the service. A row is read again before it is written, so changes of others stay |
| `window`, `pages`, `project`, `swot`, `editor`, `look` | the views, and the pieces they are made of |
