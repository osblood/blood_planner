# blood_planner

The service hero_planner, written in the language Blood: projects, boards, plans, money and time. It has the
same schemas, method ids, answers and stored file as the Rust one, and speaks binary RPC only.

```bash
make            # shows all it can do
make check      # what must be good before a push
make run        # builds it, installs it as blood_planner, and starts it under hero_proc
make app-run    # the planner in a window, on that server
make memory     # how much memory it uses, beside the Rust one
```

It needs Blood 0.0.25, and `blood_lib` and `blood_oschema` beside this repo. `make setup` installs what is missing.

| Folder | What it holds |
|---|---|
| `server` | the program: `<domain>_live.blood` are the methods, `<domain>_rules.blood` what a row must obey |
| [desktop](desktop/README.md) | the planner in a window, made with BloodHeroUI |
| `services/hero_planner` | the contract, copied from hero_planner: schemas, screens and intents. `make contract` copies it again. Do not edit it here |
| [compatibility_test](compatibility_test/README.md) | Blood and Rust, each way round: the same answers, the same file |
| [integration_test](integration_test/README.md) | the server under hero_proc, with many writers and a `kill -9` |

`server/gen/` and `lib/` are not in Git: `make gen` and `make libs` bring them.

**Not written yet,** 19 methods that need another service: the domain `share` (11), Foundry repositories and links
in `code` (6), and building a report file in `report` (2). They answer *not written yet*.

[From OSchema to Server](docs/blood_planner_tutorial/01_what_you_get.md) is the tutorial: this service, step by step.
This is research: no Hero runs on it.
