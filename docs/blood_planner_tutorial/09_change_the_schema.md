# Change the Schema

**What you wrote stays, because `oschema` never opens your files again.** We add one method to `todo`:

```
TodoSnooze = {
  todo_sid: str
  days:     u32
}

service TodoService {
  todo_snooze(req: TodoSnooze) -> Todo # moves due_at
```

`make gen` gives you the line to paste:

```
todo: + todo_snooze is new, add to your layer:
    fn todo_snooze(req: TodoSnooze) -> Todo fails { rpcbin.Fault } { rpcbin.not_made("todo_snooze")? }
todo: 24 methods are the same
```

Until you paste it, `make check` fails and names the method that is missing.

## What else can change

| In the schema | What happens |
|---|---|
| a method takes or gives something else | the compiler points at your method. An old caller gets *unknown method*, never wrong bytes |
| a method goes | the compiler says that your layer has one too many |
| a field gets `@index` | the index is made again at the next start |
| a new field, or another order | old rows are read as before. The new field is empty in them |
| a field goes, or gets another name | old rows are read without it. **Its value is gone at the next write of that row** |
| a field gets another type | **old rows may not be readable.** Move the data first |

A row holds the names of its fields, in a short form, and so an older row can be read by newer code. It is the stored form of Rust.

## In a check

```bash
make gen-check
```

It writes nothing, and fails when `gen/` is not what the schemas say.
