# What You Get

**You give a schema and the methods. The rest is made for you.** This book shows it with a real service: hero_planner, which has projects, plans, boards, money and todos.

![A call goes through what is generated and shared, and only the methods are yours](images/one_call.svg)

## In numbers

| Part of the planner | Lines | Who writes it |
|---|---|---|
| the schemas, 13 domains | 1,000 | they were there already |
| `gen/`: types, 344 methods, client, rows | 6,400 | `oschema` |
| packing, server, store (`rpcbin`, `store`) | shared | one library for all services |
| what the planner does | 2,400, with its tests | **you** |

## What is the same as in Rust

- **The wire.** A client in Rust, made by our macro from the same schemas, gets the same 150 answers from both servers.
- **The file.** Rust opens a store that Blood wrote, reads the same and writes in it, and the other way round.

## What is not made yet

17 methods answer *not made yet*: `share` (it needs the Communicator), the files of the Foundry in `code`, and the PDF of a report. So do the bulk methods `export`, `seed`, `apply` and `plan` of each domain.
