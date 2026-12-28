# Wire and Serve

`main.blood` says which layer does the work of which domain, opens the file, and serves. Copy the one of the planner and change the names. It is about 90 lines for 13 domains.

## 1. Name the layers

```
provide {
    planner.todo.TodoRows.Stored,   // made by oschema
    planner.todo.TodoApi.Live,      // yours
} { rpc_dispatch(index, who, params)? }
```

Forget one, and it does not build: the compiler names the one that is missing.

## 2. Open the store

```
provide { sql.sqlite.Open(file, readers: 4), store.Place.Is(CONTRACT, 0) } {
    store.make_tables()?
    planner.todo.open_rows()?
    run(server)
}
```

`open_rows` is generated. It makes the index of the domain, and makes it again when it has to.

## 3. Serve

`rpcbin.serve_until_told(server, bus, watch)` listens on the socket, asks the router who calls, runs your methods, and stops on a signal. `store.keep_on_disk()` runs beside it.

`watch` comes from `rpcbin.stop_signals()`. **Call that before you start any task.** A task that was there before does not know of it, and then a stop breaks off the program and leaves its socket.

## 4. Put it under hero_proc

The library `command_line` does it. First in `main`:

```
if command_line.standard(about(), args) is .Some(code) { return code }
```

Then the program has `--start`, `--stop`, `--status`, `--logs` and the others, and you only write `--server`. `make run` uses this for the planner.

## 5. Keep little memory

Copy `memory.blood`, and call `keep_little()` before the first task starts. Without it every thread keeps what a large call has used.

## 4. Carry the schemas and the screens

A Hero service has its own `services/<name>/` inside the program: schemas, happs and flows. hero_router needs it to call the service.

```
let about = about(provide { Inside } { carried() })
```

`carried()` is in `gen/carried.blood`, made by `oschema meta`. The server gets it in `rpcbin.Server { .., carried }`, and the command line in `About { .., carried }`. `package.blood` names the C file that holds the bytes. See what is in it with `blood_planner --meta`.
