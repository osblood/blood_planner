# The Schema

We follow the smallest domain, `todo`. Copy the schemas of the service into `services/<service>/oschemas/`, one folder for each domain. **Change nothing in them:** the Rust service and the Blood service have the same contract.

```
# Todo [rootobject]
Todo = {
  todo_list_sid: str @index @ref(TodoList, restrict) # ""=no list
  title:         str @nonblank @index
  done:          bool @index
  done_at?:      otime
  priority:      TodoPriority = "normal" @index
  tags:          [str] @index
}

service TodoService {
  todo_complete(todo_sid: str) -> Todo # sets done=true + first done_at
  todo_reopen(todo_sid: str)   -> Todo # sets done=false + clears done_at
}
```

## What each word gives you

| In the schema | You get, without writing it |
|---|---|
| `[rootobject]` | `todo_set`, `_get`, `_delete`, `_exists`, `_list`, `_list_full`, `_find`, `_page`, `_page_full`, all stored |
| `@index` | a column in the index, so `_find` and `_page` can filter on it |
| `@ref(TodoList)` | a write is refused when that list is not there |
| `restrict` | a list with todos in it cannot be deleted |
| `@nonblank`, `@unique` | a write that breaks it is refused, with the text that Rust gives |
| a line in `service` | a method **you** write |

So of the 24 methods of this domain, you write two.
