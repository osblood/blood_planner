# Run It First

You need Blood 0.0.26 in `~/.local/blood`, and hero_proc and hero_router running, as on every Hero.

```bash
lab repo pull blood_code/blood_planner
cd ~/hero/code/blood_planner
make            # shows all it can do
make run        # build the planner, install it and start it under hero_proc
make status
make stop
```

It runs as `blood_planner`, on a socket and a file of its own. A real hero_planner beside it is not touched.

## Ask it something

`compat` is a client in Blood that goes through every domain. It leaves its test rows in the planner:

```bash
make start tools
target/compat run blood_planner | head
```

## How long it takes

| | Time |
|---|---|
| the planner, for release | 19 to 25 s |
| the planner, for debug, first time | 26 s |
| the same after a change in one file | 6 s |
| only checking types and ownership, after one change | 4 s |

Measured on 28 December 2026, on a machine that was busy with other work. While you write, use `make check`.
