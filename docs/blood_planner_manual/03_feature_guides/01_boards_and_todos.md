# Kanban Boards and Personal To-dos

Kanban boards turn project strategy into visible, movable work, while the personal To-dos view keeps quick individual reminders out of your team's project boards.

## Working on a Kanban Board

Each project can hold multiple boards—for example, **Launch board** and **Design board**—accessible via the segmented switcher directly beneath the project tabs. Every column displays its card count, an optional Work-in-Progress (WIP) limit, and a `+` button to add a card directly into that lane.

<!-- mdbooklet:image width="100%" align="center" caption="Maker Shop Launch board: five workflow lanes, WIP limit indicator (Doing 6/3 highlighted in red), overdue card outlines, due-date badges, and assignee avatars." -->
![Kanban Board with WIP limits and overdue indicators](../img/03_kanban_board.png)

### Visual Signals on the Board

- **WIP limit alerts:** When a column exceeds its configured `wip_limit` (such as **Doing 6 / 3** above), its indicator dot and counter switch to red so the team sees the bottleneck immediately.
- **Overdue cards:** Any card past its due date outside a `done` column receives a red border and a relative late badge (for example, `6 days late` or `8 days late`).
- **Checklist counters:** Cards with sub-steps display a compact `✓ done/total` tally next to the card code or due date.
- **Assignee avatars:** Owner initials appear in the bottom-right corner of every assigned card.

### Moving and Editing Cards

- **Drag and drop:** Drag any card vertically to reorder it within a lane or horizontally to move it to another column. Positions renumber cleanly on the server.
- **Keyboard moves:** Focus a card and press `⌥←` or `⌥→` to step it across columns.
- **Slide-over editor:** Click any card to open the right-hand editor drawer. You can change its column, owner, due date, checklist steps, notes, and linked requirements or deliverables—then press `⌘S` to save. When saving, Planner re-reads the latest row first so edits made by teammates on other fields are preserved.

### Example Column Flow

```kanban
# Launch board
## Backlog
- Translate guide to NL @chloe #docs ~3h
## This week
- Sign the provider contract @ana #legal ~2h
## Doing
- SEPA mandate flow @ben #payments ~8h
- Currency switcher @chloe #ui ~4h
## Review
- Onboarding guide review @chloe #docs ~2h
## Done
- GDPR review @ana #legal ~4h
- Shop theme picker @chloe #ui ~6h
```

## Personal To-dos

Click **To-dos** in the left sidebar for a lightweight personal task list that spans outside individual projects.

- **Instant capture:** Type into **What has to be done?** and press `Enter` to add a task immediately.
- **Priority and deadlines:** Click any to-do row to open the editor drawer, set its priority (`Low`, `Normal`, `Urgent`), attach a due date, or add detailed notes. Urgent tasks float to the top of the list automatically.
- **Completion toggle:** Tick the checkbox beside any item to mark it done. Use the **Show N done / Hide done** button in the header to review completed items or reopen them.
- **Eight-second Undo:** Deleting a to-do displays a recovery bar at the top of the list for 8 seconds. Click **Undo** to restore the deleted item intact before the window expires.
