# Compatibility test

Shows that the planner in Blood and the planner in Rust are the same to the outside: the same answers on the
wire, and the same file on the disk.

```bash
make          # build everything, then both parts: about a minute
make run      # the answers
make files    # the store
make meta     # what is in the program: needs blood_oschema beside this repo
make stop     # when a run was broken off
```

A real `hero_planner` may not run at the same time: the Rust server of this test uses its name and socket.

## The answers: `make run`

Two servers, two clients, 150 steps each. The steps go through every domain that both have: projects, plans,
boards, money, resources, todos, links, reports, export and import, and all the refusals.

| | Rust server | Blood server |
|---|---|---|
| **Rust client** | the judge | must give the same |
| **Blood client** | must give the same | must give the same |

- The **Rust server** is the real planner, branch `development` of hero_planner, with SQLite as its store. `judge/` only starts it.
- The **Rust client** (`rust/`) is made by the macro `herolib_macros::binary_client!` from the same schemas.
- The **Blood client** (`blood/`) is made by `oschema` from the same schemas.

Each step prints one line: its name and the whole answer, or the whole error with its code and data. A step also
says what must be true of the answer, so two servers that are wrong in the same way are found too.

One number depends on the second it was asked: in `shop months`, what is still planned for this month. It may
differ by a cent, so that one number is not compared; the rest of its line is. To keep the difference small, the
two servers are asked at the same moment.

What was printed stays in `../target/compat_out/`, one file for each client and server.

## The store: `make files`

1. Each server fills a store of its own: the demo project, and 160 rows by 16 writers at once.
2. Each prints everything it has, also what it finds through its index.
3. **They change files.** Blood opens the file of Rust, Rust that of Blood, and each prints everything again. It
   must be what the maker of the file said.
4. Each writes the same amount again into the file of the other.
5. Both files are checked twice.

| Who checks | What |
|---|---|
| `planner_judge check` | the SQLite of C: the file is whole, the index agrees with the rows, and every question goes through an index (`EXPLAIN QUERY PLAN` shows no scan) |
| `planner_check` | each row is read and written again with the same bytes, and is found by each of its indexed values |

The first one matters most. Blood has a SQLite of its own, written in Blood, so it cannot be its own judge.

## The folders

| Folder | What |
|---|---|
| `blood/` | the client in Blood; the integration test uses it too |
| `rust/` | the same steps in Rust |
| `judge/` | starts the real Rust planner, and checks a file with the SQLite of C |

`blood/steps.blood` and `rust/src/steps.rs` have the same steps in the same order. Change both.

Each run has files of its own in `~/hero/var/test_hero_planner_blood/`. They stay, so a wrong one can be looked
at; that folder may be emptied at any time.
