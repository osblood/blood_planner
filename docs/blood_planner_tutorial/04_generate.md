# Generate

```bash
make generator
../blood_oschema/target/bin/oschema gen services/hero_planner/oschemas hero_planner server planner
```

The four words are: where the schemas are, the name of the service, the folder to write in, and the name of the Blood package. The first time it says, for our domain:

```
todo: new, 24 methods
todo: made server/todo_rules.blood, write its rules there
todo: made server/todo_live.blood, write its methods there
```

The second time it says nothing, because nothing is new.

## What is generated and what is yours

| File | Who | When it is written |
|---|---|---|
| `gen/todo_api.blood` | `oschema` | every time: types, methods, their ids |
| `gen/todo_rows.blood` | `oschema` | every time: how the types are stored and found |
| `gen/all-domains.blood` | `oschema` | every time: which call goes where |
| `todo_live.blood` | **you** | once, when it is not there. Your methods |
| `todo_rules.blood` | **you** | once, when it is not there. What a row must obey |
| `main.blood`, `package.blood` | **you** | never by `oschema`; copy those of the planner |

**The rule: `gen/` is never edited, and your files are never touched.**

## Why `gen/` is not in git

It follows from the schemas and the generator, and both are in the repo. `make` builds the generator first, so the two always belong together.

Each generated file says which version wrote it:

```
/// oschema 2
```

An older generator refuses to write over the files of a newer one. A test fails when the generator writes something else and nobody raised the version.

## It builds at once

Before you write anything, the service builds and runs. Everything of `[rootobject]` works. Your own methods are there too, and answer *not made yet*:

```
pub layer TodoApi.Live: TodoApi {
    fn todo_complete(todo_sid: str) -> Todo fails { rpcbin.Fault } { rpcbin.not_made("todo_complete")? }
    fn todo_reopen(todo_sid: str) -> Todo fails { rpcbin.Fault } { rpcbin.not_made("todo_reopen")? }
}
```
