# Test It

| Command | What it shows | Needs |
|---|---|---|
| `make test` | the parts: packing, parser, store, index, versions | nothing |
| `make test-integration` | the service under hero_proc, many writers, a `kill -9` | hero_proc, hero_router |
| `make test-compat` | Blood and Rust are the same | the same, and hero_planner in `~/hero/code` |
| `make memory` | how much memory it uses, beside the Rust one | hero_proc, hero_router |

## The client is generated too

The declarations of the server are also the client. Name another layer, and the same call goes over the socket:

```
provide { planner.todo.TodoApi.Remote(peer) } {
    planner.todo.TodoApi.todo_complete(sid)?
}
```

In Rust the macro makes it from the same schema:

```rust
herolib_macros::binary_client!("oschemas/todo",
    service = "hero_planner", domain = "todo", name = "Client");
```

## The same steps, twice

The test client exists in Blood and in Rust, with the same 150 steps in the same order. Each prints every answer. So the two servers and the two clients are compared line by line, and nobody has to think of what to look at.

What this found, that the tests of the parts did not:

- every write failed, because of one pair of brackets too many in the SQL
- amounts in a report had no cents
- a filter on a field without `@index` gave the keys of its error in another order

## How long

| | Time |
|---|---|
| `integration_test`, without building | 9 s |
| `compatibility_test`, without building | about 45 s, most of it the Rust server |
