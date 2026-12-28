# The Store

**The rows are in one SQLite file, in the same form as the Rust library writes.** You never see SQL: all of it is in one file of the library, `lib/store/table.blood` of the repo `blood_lib`.

## Which SQLite

`bsqlite`: SQLite written in Blood, part of the Blood release. It reads and writes the normal file format, so `sqlite3` and Rust open the same file.

It has no `EXPLAIN`, and only simple subqueries. It is also young, so it is not its own judge: our tests let the SQLite of C check every file that Blood wrote.

## What is in the file

| Table | What it holds |
|---|---|
| `osis_kv` | each row, packed, under its type and sid |
| `osis_kv_set` | the sids of each type |
| `osis_ix_<n>_doc` | the index of a domain: one line for each row, one column for each `@index` field |
| `osis_ix_<n>_list` | the same for fields that are lists |
| `oschema_made_by` | which `oschema` wrote the rows of a domain, and in which form |

A row and its line in the index are written in one transaction. So they cannot differ.

## At every start

| The store finds | It does |
|---|---|
| rows of a **newer** `oschema` | it stops, and says so. Older code must not write there |
| another form of the types, or other `@index` fields | it makes the index again |
| an index that does not agree with the rows | it makes the index again |
| a row that cannot be read | it names the row, and goes on with the others |

Rust does not know the table `oschema_made_by`, and leaves it alone.

## When is a write safe

| What happens | What is lost |
|---|---|
| the program is killed | nothing that was answered |
| the machine loses its power | at most the last second, whole calls only |

The second one is the promise that Rust makes too. The first was tried with `kill -9` while 16 writers wrote. For the second nobody pulled the plug.

## Another database?

Not yet. The generated code names `sql.Db`, so it can only be a SQL database, and `lib/store/table.blood` is written for SQLite. For something else, such as the Foundry, `store` first needs a small service of its own in between.
