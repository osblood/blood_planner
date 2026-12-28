# Write the Methods

This is all of `todo` that was written by hand:

```
pub layer TodoApi.Live: TodoApi needs { sql.Db, store.Place, std.sys.Clock } {
    fn todo_complete(todo_sid: str) -> Todo fails { rpcbin.Fault } {
        let t = todo_of(todo_sid)?
        // Done twice keeps the first time.
        if !t.done { t.done = true; t.done_at = .Some(planner.at(planner.now())); let _ = store.set(t)? }
        t
    }
    fn todo_reopen(todo_sid: str) -> Todo fails { rpcbin.Fault } {
        let t = todo_of(todo_sid)?
        if t.done { t.done = false; t.done_at = .None; let _ = store.set(t)? }
        t
    }
}

priv fn todo_of(sid: str) -> Todo needs { sql.Db, store.Place } fails { rpcbin.Fault } {
    if std.text.trim(sid).len() == 0 { fail store.refused("todo_sid is required") }
    if store.find<Todo>(sid)? is .Some(t) { t } else { fail planner.missing("todo `$sid`") }
}
```

`needs` says what a method may touch. A method that has no `sql.Db` in it cannot reach the store, and the compiler sees to that.

## What you have at hand

| Call | What it does |
|---|---|
| `store.get<T>(sid)?` | the row, or the error *not found* |
| `store.find<T>(sid)?` | the row, or nothing |
| `store.set(x)?` | makes or changes a row, and gives its sid |
| `store.put(x)?` | the same, and gives the row as it is stored |
| `store.delete<T>(sid)?` | whether it was there |
| `store.refused(text)` | the error *invalid params* |
| `rpcbin.Caller.who()` | who asks; the router was asked already |

## A call is whole or not at all

You do not write transactions. A call that writes runs in one: when your method fails halfway, nothing of it is kept.

## Rules of a row

What the schema cannot say goes in `todo_rules.blood`. It holds for every write, also for the generated `_set`. This one is from `money`:

```
impl store.Rules for CurrencyRate {
    /// `usd` and `USD ` are one currency, and a rate converts something.
    fn before(mut x: Self) fails { rpcbin.Fault } {
        x.code = std.text.upper(std.text.trim(x.code))
        if !(x.rate > 0.0 && x.rate <= std.f64.MAX) { fail store.refused("rate: must be above zero") }
    }
}
```

A second rule, `same`, says when two rows are the same one. The planner uses it for links: the same link twice is one row.
