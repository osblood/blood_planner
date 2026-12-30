# Compatibility test

Shows what the planner in Blood is to the outside: a client in Rust and a client in Blood get the same answers from
it, and the SQLite of C finds its file whole.

The planner in Rust, which this one was made after, is archived. Until 30 December 2026 this test also compared the
two servers; the answers were the same then.

```bash
make          # build everything, then all parts: about a minute
make run      # the answers
make files    # the store
make meta     # what is in the program: needs blood_oschema beside this repo
make stop     # when a run was broken off
```

Do not try it with `make -n`: that starts the server all the same, as its line also calls `make`.

## The answers: `make run`

One server, two clients, 150 steps each, and a new store for each client. The steps go through every domain:
projects, plans, boards, money, resources, todos, links, reports, export and import, and all the refusals.

- The **Rust client** (`rust/`) is made by the macro `herolib_macros::binary_client!` from the schemas.
- The **Blood client** (`blood/`) is made by `oschema` from the same schemas.

Each step prints one line: its name and the whole answer, or the whole error with its code and data. A step also
says what must be true of the answer, so an answer that is wrong for both is found too.

One number depends on the second it was asked: in `shop months`, what is still planned for this month. It may
differ by a cent, so that one number is not compared; the rest of its line is.

What was printed stays in `../target/compat_out/`, one file for each client.

## The store: `make files`

1. The server fills a store: the demo project, and 160 rows by 16 writers at once.
2. It prints everything it has, also what it finds through its index, and stops.
3. The file is checked twice.
4. The server starts again on that file and prints everything again. It must be the same.
5. It writes the same amount again, and the file is checked twice once more.

| Who checks | What |
|---|---|
| `planner_judge` | the SQLite of C: the file is whole, the index agrees with the rows, and every question goes through an index (`EXPLAIN QUERY PLAN` shows no scan) |
| `planner_check` | each row is read and written again with the same bytes, and is found by each of its indexed values |

The first one matters most. Blood has a SQLite of its own, written in Blood, so it cannot be its own judge.

## The folders

| Folder | What |
|---|---|
| `blood/` | the client in Blood; the integration test uses it too |
| `rust/` | the same steps in Rust |
| `judge/` | checks a file with the SQLite of C |

`blood/steps.blood` and `rust/src/steps.rs` have the same steps in the same order. Change both.

Each run has files of its own in `~/hero/var/test_hero_planner_blood/`. They stay, so a wrong one can be looked
at; that folder may be emptied at any time.
