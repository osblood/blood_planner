# Integration test

The Blood planner as a real service: hero_proc runs it, hero_router says who calls, and a client asks everything.

```bash
make          # a release build, then the test
make run      # only the test: 9 seconds
```

## What it does

| | Step | What must be true | Time |
|---|---|---|---|
| 1 | hero_proc starts the server | it answers on its socket | 1.3 s |
| 2 | every step of the client | 149 answers are what they should be | 0.3 s |
| | what needs Foundry and `hero_doc_generator` | links to a repo that is there and to one that is not; a report in three formats, which then goes. The repo is `test_planner_links` in `blood_foundry`, made for the test and taken away after it. hero_planner is not compared here: it asks the Foundry in Rust | 1 s |
| | sharing | the test is Bob on another Hero: he is invited, joins, changes and is removed, and invites Ann. `blood_communicator` must run: Bob is a contact in it meanwhile | 5 s |
| 3 | 16 writers write 4000 rows at once | each has a sid of its own, none is lost | 2.6 to 4 s |
| 4 | `kill -9` while they write | hero_proc starts it again, and every row that was answered is there | 2.5 s, 2 of them waiting for the kill |
| 5 | the file is checked by Blood, and by the SQLite of C | the file is whole, the index agrees with the rows | 0.2 s |

Measured on 28 December 2026 on a machine that was busy with other work. Step 5 uses the SQLite of C when
`make build` was done in `../compatibility_test`.

`make run ROWS=20000` writes more rows.

## By hand

```bash
make start    # as `test_hero_planner_blood`, on a new file each time
make logs
make stop     # stops it and takes it out of hero_proc
```

`make run` in the root of the repo is something else: that installs the planner and starts it as `blood_planner`.
The files are in `~/hero/var/test_hero_planner_blood/`; that folder may be emptied at any time.

## Memory

`make memory` starts the planner under hero_proc, gives it work, and looks after each step. When `../compatibility_test` was built, the Rust planner gets the same work. About a minute.

| MB of its own | Blood | Rust |
|---|---|---|
| started | 4 | 5 |
| after every step of the client | 19 | 15 |
| after 4000 rows by 16 writers | 27 | 22 |
| after 16,000 more | 39 | 30 |
| after a call of 4 MB | 86 | refused |

"Its own" is what cannot be read back from a file. hero_proc shows the total (RSS): 15 MB for Blood at the start and 51 MB after the 20,000 rows, 23 and 65 MB for Rust. Measured on 28 December 2026.

The Rust planner here was built with a library from before large local calls were allowed.

`server/memory.blood` keeps this low. Without it each of the 44 threads kept what large calls had used: 467 MB after eight calls of 4 MB, where it is 71 MB now.

## What it does not show

- **A machine that loses its power.** A killed program loses nothing. When the power goes, the last second may be
  lost: that is what the server promises, as the Rust one does, and nobody pulled the plug here.
- **A call from another Hero**, through two routers.
