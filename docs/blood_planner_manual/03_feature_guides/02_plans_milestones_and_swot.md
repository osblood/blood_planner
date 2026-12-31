# Milestones, Requirements, Deliverables, and SWOT

Blood Planner enforces traceability between high-level goals, risk management, and concrete shipping work. Instead of static documents that go stale, milestones, requirements, deliverables, and SWOT items live in one linked graph.

## Planning Milestones, Requirements, and Deliverables

Open the **Plan** tab inside any project to view every milestone together with the requirements it needs and the deliverables that ship in it.

<!-- mdbooklet:image width="100%" align="center" caption="Plan tab for Maker Shop: Milestones M1 Private beta and M2 Public launch with nested Requirements (criteria counts), Deliverables (checklist counts), and computed On track / At risk / Late status pills." -->
![Plan tab showing Milestones, Requirements, and Deliverables](../img/04_plan_milestones.png)

### How the Method Chain Connects

| Item Code | Entity | What Defines Completion | How It Links |
|---|---|---|---|
| `M1`, `M2` | **Milestone** | Target date and all linked requirements met | `needs` Requirements; `proves` Measures |
| `R1`, `R2` | **Requirement** | Acceptance criteria ticked off (`accepted`) | `met_by` Deliverables or Resources |
| `D1`, `D2` | **Deliverable** | Checklist items completed (`done`) and target due date | `ships_in` Milestones; linked from Cards (`about`) |
| `C1`, `C2` | **Card** | Moved into a Kanban `done` column | `about` Deliverables, Requirements, or Milestones |

- **Add inline under a milestone:** Click `+ Requirement` or `+ Deliverable` inside a milestone panel to create the item and automatically attach it to that milestone.
- **Catch unattached work:** Any requirement or deliverable not yet linked to a milestone appears automatically in a **Not in a milestone** panel at the bottom of the **Plan** tab.
- **Live slip forecasting:** When a deliverable forecasts completion past its milestone's target date (such as `D2 Payments bridge 0.9` pushing `M1 Private beta`), Planner computes the slip in days and elevates the milestone pill to **At risk**.

## SWOT Analysis and Risk Mapping

Switch to the **SWOT** tab to track internal **Strengths** and **Weaknesses** alongside external **Opportunities** and **Threats**.

<!-- mdbooklet:image width="100%" align="center" caption="SWOT tab for Maker Shop: unaddressed risk warning banner, four SWOT quadrants with Risk scores, linked deliverables/milestones, and one-click Attach buttons." -->
![SWOT quadrants with unaddressed risk alerts and linked deliverables](../img/05_swot_risks.png)

### Closing Risk Gaps with Attach

Every weakness and threat can be scored from `1` to `4` on **It matters** (impact) and **It is likely** (likelihood), producing a composite **Risk** score from `1` to `16`.

1. **Gap detection:** Any open weakness or threat with no linked answer and no explicit `Accept` response triggers the top warning banner (**N risks have no answer yet**) and marks the item with *Nothing answers it yet*.
2. **One-click Attach:** Click **Attach** on a SWOT row to open the Command Palette filtered to linkable deliverables, requirements, and milestones. Type a few letters and press `Enter` to link an existing item—or select **New deliverable for this** to create and link one in one step.
3. **Bi-directional navigation:** Linked pills (such as `D2 Payments bridge 0.9` under `T1`) appear directly below each SWOT row. Clicking a pill jumps straight to that deliverable's editor drawer, where the link also appears in reverse.
4. **4×4 Risk Map:** Scroll below the four quadrants to see the color-coded Likelihood × Impact grid plotting every scored risk code (`W1`, `T1`, `W2`, `T2`) so high-priority threats in the top-right corner command attention first.
