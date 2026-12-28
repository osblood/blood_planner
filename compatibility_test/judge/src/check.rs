//! What the SQLite of C says of a store: is the file whole, does the index agree with the rows, and
//! does each question of `lib/store/table.blood` go through an index.
use rusqlite::{Connection, OpenFlags};

pub fn check(file: &str) -> i32 {
    let c = Connection::open_with_flags(file, OpenFlags::SQLITE_OPEN_READ_ONLY).expect("open");
    let mut wrong = 0;
    let mut say = |ok: bool, what: String| {
        if !ok { wrong += 1; println!("WRONG: {what}"); }
    };
    let one = |sql: &str| c.query_row(sql, [], |r| r.get::<_, i64>(0)).unwrap_or_else(|e| panic!("{sql}: {e}"));
    let whole: String = c.query_row("PRAGMA integrity_check", [], |r| r.get(0)).unwrap();
    say(whole == "ok", format!("integrity_check: {whole}"));

    let rows = one("SELECT count(*) FROM osis_kv_set WHERE key NOT LIKE 'osis:_meta:%'");
    say(rows == one("SELECT count(*) FROM osis_kv_set s JOIN osis_kv k ON k.db = s.db AND k.key = s.key || ':' || s.member WHERE s.key NOT LIKE 'osis:_meta:%'"), "a sid without its row".into());

    let mut q = c.prepare("SELECT id, name, live FROM osis_ix_dbs ORDER BY id").unwrap();
    let all: Vec<(i64, String, i64)> = q.query_map([], |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?))).unwrap().map(Result::unwrap).collect();
    let mut indexed = 0;
    for (id, name, live) in &all {
        let there = one(&format!("SELECT count(*) FROM osis_ix_{id}_doc"));
        indexed += there;
        say(there == *live, format!("{name}: {there} rows in the index, and it says {live}"));
        say(there == one(&format!("SELECT count(DISTINCT _id) FROM osis_ix_{id}_doc")), format!("{name}: a row is in the index twice"));
        say(0 == one(&format!("SELECT count(*) FROM osis_ix_{id}_doc d WHERE NOT EXISTS (SELECT 1 FROM osis_kv k WHERE k.db = 0 AND k.key = 'osis:hero_planner:' || d._id)")), format!("{name}: a row in the index that is not in the store"));
        say(0 == one(&format!("SELECT count(*) FROM osis_ix_{id}_list l WHERE NOT EXISTS (SELECT 1 FROM osis_ix_{id}_doc d WHERE d.osis_docid = l.docid)")), format!("{name}: a list value of no row"));
        for sql in [
            format!("SELECT osis_docid FROM osis_ix_{id}_doc WHERE _id = 'a'"),
            format!("SELECT docid FROM osis_ix_{id}_list WHERE field = 7 AND value = 'a'"),
            format!("DELETE FROM osis_ix_{id}_list WHERE docid = 1"),
        ] { plan(&c, &sql, &mut say); }
        let mut f = c.prepare(&format!("SELECT name FROM pragma_table_info('osis_ix_{id}_doc') WHERE cid > 3")).unwrap();
        for field in f.query_map([], |r| r.get::<_, String>(0)).unwrap() {
            plan(&c, &format!("SELECT sid FROM osis_ix_{id}_doc WHERE _type = 'a' AND \"{}\" = 'b' ORDER BY osis_docid", field.unwrap()), &mut say);
        }
    }
    say(indexed == rows, format!("{rows} rows, and {indexed} in the indexes"));
    for sql in [
        "SELECT value FROM osis_kv WHERE db = 0 AND key = 'a'",
        "SELECT key, value FROM osis_kv WHERE db = 0 AND key >= 'a' AND key < 'b' ORDER BY key",
        "SELECT member FROM osis_kv_set WHERE db = 0 AND key = 'a' ORDER BY member",
    ] { plan(&c, sql, &mut say); }
    println!("SQLite of C: {rows} rows in {} domains, {wrong} wrong", all.len());
    wrong
}

/// SEARCH goes through an index; SCAN reads the whole table.
fn plan(c: &Connection, sql: &str, say: &mut impl FnMut(bool, String)) {
    let mut q = c.prepare(&format!("EXPLAIN QUERY PLAN {sql}")).unwrap();
    let steps: Vec<String> = q.query_map([], |r| r.get::<_, String>(3)).unwrap().map(Result::unwrap).collect();
    say(steps.iter().any(|s| s.starts_with("SEARCH")) && !steps.iter().any(|s| s.starts_with("SCAN")), format!("{sql}: {}", steps.join("; ")));
}
