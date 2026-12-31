# Team Capacity, Resources, and Budgets

Keeping a project healthy requires balancing who does the work with what the work costs. Blood Planner connects team capacity, bookings, cost centers, and revenue streams directly to deliverables and milestones.

## Team Roster and 30-Day Capacity Load

Open the **People** tab to manage project members, assign roles, and monitor near-term utilization across the next 30 days.

<!-- mdbooklet:image width="100%" align="center" caption="People tab for Maker Shop: team member cards with roles (Lead, Viewer), open item counts, and 30-day capacity load bars highlighting Ben Okafor over-booked at 116%." -->
![People tab showing team roles and 30-day capacity load bars](../img/06_people_capacity.png)

### Managing People and Bookings

- **Roles:** Assign each member as `Lead` (full ownership), `Member` (active contributor), or `Viewer` (read-only stakeholder such as legal or executive advisers).
- **Monthly capacity:** Set **Days available a month** (default `20`) and optional day/hour rates in the member editor.
- **Overload warnings:** Planner sums active bookings over the upcoming 30-day window and compares them against each person's monthly capacity. Members below 100% display a green or amber progress bar; anyone over 100% (like Ben Okafor at `116%`) turns red and emits a bottleneck signal on **Overview** and **Today**.
- **Non-human resources:** Through the `resource` domain, projects also track places (venues, desks), equipment (card readers, hardware), and external services (hosting nodes, payment providers) with bookings that automatically generate planned cost entries.

## Budgets, Ledger Entries, and Cost Forecasting

Open the **Money** tab for a real-time financial picture of the project in its base currency.

<!-- mdbooklet:image width="100%" align="center" caption="Money tab for Maker Shop: Budget, Spent, Expected overrun, and Revenue KPI tiles, cumulative Cost Over Time area chart, per-department Budgets progress bars, and chronological Costs and revenue ledger." -->
![Money tab with Cost Over Time chart, cost centers, and financial ledger](../img/07_money_budgets.png)

### Understanding the Four Financial Views

1. **Top KPI row:** Compares total **Budget** across all cost centers against **Spent** (`done` entries), **Expected at the end** (spent + committed + planned booking/manual costs, flagging any overrun in red), and **Revenue so far**.
2. **Cost over time chart:** Plots cumulative monthly **Planned** (dashed), **Actual** (solid accent), and **Expected** (forecast curve) spend so you can spot burn-rate divergence months before cash runs out.
3. **Budgets (Cost Centers):** Organize spend into pots such as `Development`, `Marketing`, and `Operations`. Each bar displays remaining funds (`6,000 EUR left`) or highlights overruns in red (`-6,800 EUR left`). Click `+ Budget` to add a new cost center.
4. **Costs and revenue ledger:** Click `+ Entry` to record an expense or switch **This is revenue** on to record income. Every entry tracks its lifecycle state (`Planned`, `Committed`, or `Done`), links to a cost or revenue center, and can be attributed to a specific milestone, deliverable, or SWOT response.

### Multi-Currency Entries

Projects store a base currency (for example, `EUR`) and optional exchange rates in the `money` domain (such as `USD -> 1.08`). If an entry uses a currency that has no configured rate yet, Planner displays a warning banner listing the unconverted currency codes so figures are never silently skewed.
