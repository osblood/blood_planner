# blood_planner

The service hero_planner, written in the language Blood: projects, boards, plans, money and time. It has the
same schemas, method ids, answers and stored file as the Rust one, and speaks binary RPC only. It has the name `hero_planner`, so it cannot run beside the Rust one: stop that first, and keep its entry in
hero_proc under another name, because `hplanner --start` takes an entry `hero_planner` away.

```bash
make            # shows all it can do
make check      # what must be good before a push
make run        # builds it, installs it as hplanner, and starts it under hero_proc. It answers as hero_planner
make happ-test  # the planner happ, used from start to end on that server, off the screen
make memory     # how much memory it uses, beside the Rust one
```

It needs Blood 0.0.29, and `blood_lib` and `blood_oschema` beside this repo. `make setup` installs what is missing.

| Folder | What it holds |
|---|---|
| `server` | the program: `<domain>_live.blood` are the methods, `<domain>_rules.blood` what a row must obey |
| `services/hero_planner` | the contract, copied from hero_planner: schemas and intents. `make contract` copies it again. Do not edit it here; the screens in `happs2` are ours: [the planner happ](docs/planner_happ.md) |
| [compatibility_test](compatibility_test/README.md) | a client in Rust and one in Blood: the same answers, and a file that is whole |
| [integration_test](integration_test/README.md) | the server under hero_proc, with many writers and a `kill -9` |

`server/gen/` and `lib/` are not in Git: `make gen` and `make libs` bring them.

All methods of hero_planner are written.

**Where the rows are:** in Foundry, in `default/_osis/planner/system`; SQLite is the working copy. Another vault has its own rows, and only this Hero and its admins may use it. Sharing with others works in the main vault only.

**Other services it asks:** Foundry, for the repositories behind a link (only read, at most 4 seconds for a question; when
it is down a link is *not reachable*), and `hero_doc_generator`, for a report as PDF, DOCX and ebook. Reports stand in
`~/hero/var/hero_planner/reports/`. The Rust planner asks for the three formats one by one, and the generator of today
then keeps only the last; this one asks for them in one call, so all three are there.

## Sharing a project with another Hero

What a person sees and does is the domain `share`, the same as in Rust. How the two planners talk is different: **not
by messages through a Communicator, but by direct calls**, to the domain `guest` of the other planner. So a project is
shared between two Blood planners, and not with a Rust one.

- The owner's project is the project. Everybody else has a copy, under sids of their own Hero.
- A change in a copy is kept there at once and sent to the owner, in order. When their Hero is off it waits, up to 7
  days; then it is undone, and said. What the owner refuses is put back with the reason.
- The owner keeps a log with a number for each change. A copy asks for what came after its own number; the owner only
  gives a sign that there is something. So a lost call loses nothing.
- `guest` is the only domain that another Hero can call. The router proves who that is; a stranger hears the same as
  for a project that does not exist. Only allowed contacts of `blood_communicator` are invited, on both sides.
- `guest` and `peers` (invitations, and calls that wait) are the only schemas here that are not from hero_planner. Of our own
  are also `plan.item_take` and `plan.item_restore` (an item that is deleted, and comes back with all that went with it
  under the same sids), and in `project` the methods for HFlow and Foundry: `make contract` would take these away.

| Different from Rust | |
|---|---|
| `service_message_receive` | takes nothing: it answers `refused` |
| `share_join` | asks the owner at once, so the project is there when their Hero is |
| focus sessions, purpose reviews and code links in a copy | work, as far as the role allows; Rust refuses them |
| a copy that is behind | can still be changed |
| a copy with the name of a project that is here already | gets ` (2)` behind it |

**To set on hero_router:** strangers get in only when a grant lets them call `guest` of `hero_planner`. Without it an
invitation waits and nothing arrives.

**Not tried yet:** two real Heroes. The tests play both sides on one. Each write looks at all shared projects before
and after, about 8 ms with one of some hundred rows; `store` has no place yet to hear of a write.

[From OSchema to Server](docs/blood_planner_tutorial/01_what_you_get.md) is the tutorial: this service, step by step.
This is research: no Hero runs on it.
