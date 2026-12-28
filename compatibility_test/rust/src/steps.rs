//! The steps. `compatibility_test/blood/steps.blood` has the same ones, in the same order.
macro_rules! steps {
    () => {
        use crate::text::{day, line};
        use serde_json::{Value, json};

        /// What was asked and what came back, and how many answers were not what they should be.
        struct Log { wrong: i32, steps: u32 }
        impl Log {
            fn say(&mut self, name: &str, r: Result<Value, String>) -> Value {
                self.steps += 1;
                match r {
                    Ok(v) => { println!("{name} = {}", line(&v)); v }
                    Err(e) => { println!("{name} ! {e}"); Value::Null }
                }
            }
            fn must(&mut self, what: &str, ok: bool) {
                if !ok { self.wrong += 1; println!("WRONG: {what}"); }
            }
        }

        /// One call: `ask!(log, "name", client.method, { input })`.
        macro_rules! ask {
            ($log:ident, $name:expr, $client:ident . $method:ident, $input:tt) => {{
                let r = match serde_json::from_value(json!($input)) {
                    Ok(input) => $client.$method(input).await.map(|v| serde_json::to_value(v).unwrap()).map_err(|e| e.to_string()),
                    Err(e) => Err(format!("input: {e}")),
                };
                $log.say($name, r)
            }};
        }

        fn text(v: &Value) -> String { v.as_str().unwrap_or("").to_string() }
        fn sid(v: &Value) -> String { text(&v["sid"]) }

        pub async fn run(fresh: bool) -> i32 {
            let board = board::Client::connect().await.expect("board");
            let money = money::Client::connect().await.expect("money");
            let plan = plan::Client::connect().await.expect("plan");
            let project = project::Client::connect().await.expect("project");
            let report = report::Client::connect().await.expect("report");
            let resource = resource::Client::connect().await.expect("resource");
            let system = system::Client::connect().await.expect("system");
            let todo = todo::Client::connect().await.expect("todo");
            let track = track::Client::connect().await.expect("track");
            let work = work::Client::connect().await.expect("work");
            let mut log = Log { wrong: 0, steps: 0 };

            // who and what
            ask!(log, "health", system.system_health, {});
            ask!(log, "system whoami", system.system_whoami, {});
            ask!(log, "project whoami", project.project_whoami, {});
            let info = ask!(log, "mcp info", system.system_mcp_info, {});
            log.must("12 domains", info["domains"].as_array().map(|a| a.len()) == Some(12));

            // a project
            ask!(log, "create without a name", project.project_create, { "req": { "name": " \u{200b}", "description": "", "currency": "", "lead": { "name": "", "about": "", "email": "", "pubkey": "" }, "from_template": "" } });
            let p = ask!(log, "create", project.project_create, { "req": { "name": "test_ Shop", "description": "A test", "currency": " usd ", "lead": { "name": "Ana", "about": "Lead", "email": "ana@test.example", "pubkey": "" }, "from_template": "" } });
            let ps = sid(&p);
            log.must("its currency is upper case", p["currency"] == "USD");
            let ms = ask!(log, "its members", project.member_find, { "params": { "project_sid": { "op": "eq", "value": ps } } });
            let ana = text(&ms[0]);
            ask!(log, "the lead", project.member_get, { "sid": ana });
            ask!(log, "its board", board.board_page_full, { "req": { "filter": { "project_sid": { "op": "eq", "value": ps } } } });

            // rows of money and people
            let center = text(&ask!(log, "cost center", money.cost_center_set, { "data": { "project_sid": ps, "name": "Development", "description": "", "kind": "department", "owner_sid": ana, "budget": 9000.0, "currency": "" } }));
            let income = text(&ask!(log, "revenue center", money.revenue_center_set, { "data": { "project_sid": ps, "name": "Sales", "description": "", "kind": "", "owner_sid": "", "expected": 20000.0, "currency": "eur" } }));
            ask!(log, "rate", money.currency_rate_set, { "data": { "project_sid": ps, "code": " eur ", "name": "Euro", "rate": 0.8 } });
            ask!(log, "rate twice", money.currency_rate_set, { "data": { "project_sid": ps, "code": "EUR", "name": "", "rate": 0.9 } });
            ask!(log, "rate of zero", money.currency_rate_set, { "data": { "project_sid": ps, "code": "chf", "name": "", "rate": 0.0 } });
            let ben = text(&ask!(log, "member", project.member_set, { "data": { "project_sid": ps, "name": "Ben", "about": "Backend", "email": "", "pubkey": "", "role": "member", "state": "active", "capacity_days": 10.0, "rate": 400.0, "rate_unit": "day", "currency": "eur", "cost_center_sid": center, "person": "", "address": "", "invite_sid": "" } }));
            ask!(log, "member without a name", project.member_set, { "data": { "project_sid": ps, "name": "", "about": "", "email": "", "pubkey": "", "role": "member", "state": "active", "capacity_days": 1.0, "currency": "", "cost_center_sid": "", "person": "", "address": "", "invite_sid": "" } });
            ask!(log, "member of no project", project.member_set, { "data": { "project_sid": "zzzz", "name": "X", "about": "", "email": "", "pubkey": "", "role": "member", "state": "active", "capacity_days": 1.0, "currency": "", "cost_center_sid": "", "person": "", "address": "", "invite_sid": "" } });
            ask!(log, "member with a made up sid", project.member_set, { "data": { "sid": "zzzz", "project_sid": ps, "name": "X", "about": "", "email": "", "pubkey": "", "role": "member", "state": "active", "capacity_days": 1.0, "currency": "", "cost_center_sid": "", "person": "", "address": "", "invite_sid": "" } });
            let van = text(&ask!(log, "resource", resource.resource_set, { "data": { "project_sid": ps, "name": "Van", "description": "", "kind": "equipment", "capacity": 2.0, "capacity_unit": "days", "rate": 100.0, "rate_unit": "day", "currency": "", "owner_sid": "", "address": "", "cost_center_sid": center } }));

            // the plan
            let code = ask!(log, "code", project.project_code_next, { "req": { "project_sid": ps, "kind": "milestone", "prefix": "" } });
            ask!(log, "next code", project.project_code_next, { "req": { "project_sid": ps, "kind": "milestone", "prefix": "" } });
            ask!(log, "own code", project.project_code_next, { "req": { "project_sid": ps, "kind": "card", "prefix": "t" } });
            log.must("the first milestone is M1", code == "M1");
            let measure = text(&ask!(log, "measure", project.measure_set, { "data": { "project_sid": ps, "code": "P1", "name": "Makers", "target": "100", "by": day(60), "current": "", "position": 0 } }));
            ask!(log, "measure nobody proves", project.measure_set, { "data": { "project_sid": ps, "code": "P2", "name": "Fee", "target": "< 3 %", "current": "", "position": 1 } });
            let threat = text(&ask!(log, "swot", plan.swot_set, { "data": { "project_sid": ps, "code": "T1", "kind": "threat", "title": "Two developers | only", "description": "", "impact": 4, "likelihood": 4, "response": "none", "response_note": "", "owner_sid": ana, "state": "open", "position": 0 } }));
            ask!(log, "old swot", plan.swot_set, { "data": { "project_sid": ps, "code": "W1", "kind": "weakness", "title": "No name yet", "description": "", "impact": 2, "likelihood": 2, "response": "mitigate", "response_note": "Ads", "owner_sid": "", "review_by": day(-9), "state": "open", "position": 1 } });
            let m1 = text(&ask!(log, "milestone", plan.milestone_set, { "data": { "project_sid": ps, "code": "M1", "title": "Beta", "description": "", "kind": "release", "target_date": day(20), "owner_sid": ana, "budget": 100.0, "state": "in_progress" } }));
            let m2 = text(&ask!(log, "late milestone", plan.milestone_set, { "data": { "project_sid": ps, "code": "M2", "title": "Alpha", "description": "", "kind": "gate", "target_date": day(-5), "owner_sid": "", "state": "planned" } }));
            let r1 = text(&ask!(log, "requirement", plan.requirement_set, { "data": { "project_sid": ps, "code": "R1", "title": "Pay out", "description": "", "kind": "function", "priority": "must", "criteria": [{ "text": "in EUR", "accepted": true, "accepted_by": ana, "accepted_at": day(-1) }, { "text": "in USD", "accepted": false, "accepted_by": "" }], "owner_sid": ben, "state": "open" } }));
            let r2 = text(&ask!(log, "requirement with a gap", plan.requirement_set, { "data": { "project_sid": ps, "code": "R2", "title": "Log in", "description": "", "kind": "function", "priority": "must", "criteria": [], "owner_sid": "", "state": "open" } }));
            let d1 = text(&ask!(log, "deliverable", plan.deliverable_set, { "data": { "project_sid": ps, "code": "D1", "title": "Bridge", "description": "", "kind": "release", "version": "0.1", "start": day(-20), "due": day(15), "owner_sid": ben, "checklist": [{ "text": "a", "done": true }, { "text": "b", "done": false }, { "text": "c", "done": false }, { "text": "d", "done": false }], "state": "in_progress" } }));
            let d2 = text(&ask!(log, "deliverable without links", plan.deliverable_set, { "data": { "project_sid": ps, "code": "D2", "title": "Text", "description": "", "kind": "document", "version": "", "owner_sid": "", "checklist": [], "state": "planned" } }));

            // links
            let l = ask!(log, "link", plan.link_add, { "req": { "project_sid": ps, "from": { "kind": "milestone", "sid": m1 }, "rel": "needs", "to": { "kind": "requirement", "sid": r1 } } });
            let again = ask!(log, "link twice", plan.link_add, { "req": { "project_sid": ps, "from": { "kind": "milestone", "sid": m1 }, "rel": "needs", "to": { "kind": "requirement", "sid": r1 } } });
            log.must("a link twice is one link", sid(&l) == sid(&again) && !sid(&l).is_empty());
            ask!(log, "link to itself", plan.link_add, { "req": { "project_sid": ps, "from": { "kind": "card", "sid": "a" }, "rel": "related", "to": { "kind": "card", "sid": "a" } } });
            ask!(log, "link with one end", plan.link_add, { "req": { "project_sid": ps, "from": { "kind": "card", "sid": "a" }, "rel": "related", "to": { "kind": "card", "sid": " " } } });
            for (name, fk, from, rel, tk, to) in [
                ("needs r2", "milestone", &m1, "needs", "requirement", &r2), ("met by", "requirement", &r1, "met_by", "deliverable", &d1),
                ("ships in", "deliverable", &d1, "ships_in", "milestone", &m1), ("proves", "milestone", &m1, "proves", "measure", &measure),
                ("addressed by", "swot", &threat, "addressed_by", "milestone", &m2), ("related", "milestone", &m1, "related", "milestone", &m2),
            ] {
                ask!(log, name, plan.link_add, { "req": { "project_sid": ps, "from": { "kind": fk, "sid": from }, "rel": rel, "to": { "kind": tk, "sid": to } } });
            }
            ask!(log, "note", plan.note_set, { "data": { "project_sid": ps, "item_kind": "deliverable", "item_sid": d1, "author_sid": ana, "body": "Ask the bank é✓" } });

            // boards
            let b = text(&ask!(log, "boards", board.board_find, { "params": { "project_sid": { "op": "eq", "value": ps } } })[0]);
            let mut cards = Vec::new();
            for (i, column) in ["Backlog", "Doing", "Doing", "Doing", "Doing", "Done"].iter().enumerate() {
                let owner = if i % 2 == 0 { &ben } else { &ana };
                let due = if i == 1 { json!(day(-3)) } else if i == 2 { json!(day(4)) } else { Value::Null };
                cards.push(text(&ask!(log, &format!("card {i}"), board.card_set, { "data": { "project_sid": ps, "board_sid": b, "code": format!("C{i}"), "column": column, "position": i as f64, "title": format!("Card {i}"), "notes": "", "owner_sid": owner, "due": due, "checklist": [], "archived": false } })));
            }
            ask!(log, "move a card to the end", board.card_move, { "req": { "card_sid": cards[0], "column": "Doing", "position": -1.0 } });
            ask!(log, "move a card", board.card_move, { "req": { "card_sid": cards[5], "column": "Review", "position": 2.5 } });
            ask!(log, "move to no column", board.card_move, { "req": { "card_sid": cards[0], "column": "Nowhere", "position": 0.0 } });
            ask!(log, "move no card", board.card_move, { "req": { "card_sid": "zzzz", "column": "Doing", "position": 0.0 } });

            // find and pages
            ask!(log, "find in a column", board.card_find, { "params": { "project_sid": { "op": "eq", "value": ps }, "column": { "op": "eq", "value": "Doing" } } });
            ask!(log, "find by part of a title", board.card_find, { "params": { "title": { "op": "contains", "value": "Card" } } });
            ask!(log, "page 1", board.card_page, { "req": { "filter": { "project_sid": { "op": "eq", "value": ps } }, "limit": 4 } });
            ask!(log, "page 2", board.card_page_full, { "req": { "filter": { "project_sid": { "op": "eq", "value": ps } }, "limit": 4, "offset": 4 } });
            ask!(log, "last first", board.card_page, { "req": { "filter": { "project_sid": { "op": "eq", "value": ps } }, "limit": 2, "order": "sid_desc" } });
            ask!(log, "too large a page", board.card_page_full, { "req": { "limit": 201 } });
            ask!(log, "exists", board.card_exists, { "sid": cards[0] });
            ask!(log, "does not exist", board.card_exists, { "sid": "zzzz" });
            ask!(log, "get what is not there", board.card_get, { "sid": "zzzz" });
            ask!(log, "get no sid", board.card_get, { "sid": "a/b" });

            // bookings and the ledger
            ask!(log, "booking", resource.booking_set, { "data": { "project_sid": ps, "item_kind": "deliverable", "item_sid": d1, "target": "member", "target_sid": ben, "amount": 12.0, "unit": "days", "from": day(2), "to": day(12), "note": "" } });
            ask!(log, "booking of a thing", resource.booking_set, { "data": { "project_sid": ps, "item_kind": "milestone", "item_sid": m1, "target": "resource", "target_sid": van, "amount": 3.0, "unit": "day", "from": day(3), "to": day(6), "note": "" } });
            let n = ask!(log, "sync", money.booking_entries_sync, { "project_sid": ps });
            log.must("two entries were written", n == 2);
            let n = ask!(log, "sync again", money.booking_entries_sync, { "project_sid": ps });
            log.must("and none the second time", n == 0);
            ask!(log, "entries", money.entry_page_full, { "req": { "filter": { "project_sid": { "op": "eq", "value": ps } } } });
            for (name, kind, state, amount, currency, for_kind, for_sid, center) in [
                ("spent", "cost", "done", 5000.0, "", json!("milestone"), m1.as_str(), &center), ("committed", "cost", "committed", 3600.5, "eur", Value::Null, "", &center),
                ("unknown money", "cost", "done", 10.0, "chf", Value::Null, "", &center), ("income", "revenue", "done", 800.0, "eur", Value::Null, "", &income),
            ] {
                ask!(log, name, money.entry_set, { "data": { "project_sid": ps, "date": day(-10), "title": format!("Entry {name}"), "kind": kind, "state": state, "amount": amount, "currency": currency, "center_sid": center, "for_kind": for_kind, "for_sid": for_sid, "resource_sid": "", "source": "manual", "booking_sid": "", "reference": "", "note": "" } });
            }

            // what is worked out of it
            let ps_ = ps.clone();
            let mut views = vec![("shop", ps_)];
            let demo = ask!(log, "demo", system.system_demo_project, {});
            if !text(&demo).is_empty() { views.push(("demo", text(&demo))); }
            for (name, at) in &views {
                let o = ask!(log, &format!("{name} overview"), track.track_overview, { "project_sid": at });
                log.must("the money of an overview", o["money"]["budget"].as_f64().unwrap_or(0.0) > 0.0);
                ask!(log, &format!("{name} signals"), track.track_signals, { "project_sid": at });
                // Items of different kinds have the same sids, in any order.
                let items = track.track_items(serde_json::from_value(json!({ "project_sid": at })).unwrap()).await.map(|v| {
                    let v = serde_json::to_value(v).unwrap();
                    let mut all: Vec<String> = v.as_array().unwrap().iter().map(line).collect();
                    all.sort();
                    json!(all)
                });
                log.say(&format!("{name} items"), items.map_err(|e| e.to_string()));
                ask!(log, &format!("{name} load"), track.track_load, { "req": { "project_sid": at, "days": 0 } });
                ask!(log, &format!("{name} load of 90 days"), track.track_load, { "req": { "project_sid": at, "days": 90 } });
                ask!(log, &format!("{name} money"), track.money_summary, { "project_sid": at });
                ask!(log, &format!("{name} months"), track.money_over_time, { "project_sid": at });
                for kind in ["weekly", "status", "full"] { ask!(log, &format!("{name} {kind} report"), report.report_markdown, { "req": { "project_sid": at, "kind": kind } }); }
            }
            ask!(log, "chain of a milestone", track.track_chain, { "item": { "kind": "milestone", "sid": m1 } });
            ask!(log, "chain of a deliverable", track.track_chain, { "item": { "kind": "deliverable", "sid": d1 } });
            ask!(log, "chain of nothing", track.track_chain, { "item": { "kind": "deliverable", "sid": "zzzz" } });
            ask!(log, "overview of nothing", track.track_overview, { "project_sid": "zzzz" });
            ask!(log, "my work", work.work_mine, {});

            // what the server keeps for itself
            ask!(log, "purpose review", project.purpose_review, { "req": { "project_sid": ps, "by": [ana], "note": "" } });
            let mut row = ask!(log, "project", project.project_get, { "sid": ps });
            row["counters"] = json!({ "M": 99 });
            row["purpose"]["statement"] = json!("Makers sell without fees.");
            row["purpose"]["reviewed_by"] = json!([]);
            ask!(log, "save the project", project.project_set, { "data": row });
            let row = ask!(log, "project after that", project.project_get, { "sid": ps });
            log.must("the counters stay", row["counters"]["M"] == 2);
            log.must("the purpose changed since its review", row["purpose"]["changed_since_review"] == true);
            let s = sid(&ask!(log, "focus open", project.focus_open, { "req": { "project_sid": ps, "participants": [ana, ben], "closes_at": day(3) } }));
            for (who, first) in [(&ana, &m1), (&ben, &m2), (&ana, &m2)] {
                ask!(log, "focus rank", project.focus_rank, { "req": { "session_sid": s, "ballot": { "member_sid": who, "now": [{ "kind": "milestone", "sid": first }], "next": [], "later": [] } } });
            }
            ask!(log, "focus close", project.focus_close, { "req": { "session_sid": s, "now": [{ "kind": "milestone", "sid": m2 }], "next": [{ "kind": "milestone", "sid": m1 }], "later": [], "title": "Alpha first", "note": "", "by": [] } });
            ask!(log, "focus close twice", project.focus_close, { "req": { "session_sid": s, "now": [], "next": [], "later": [], "title": "X", "note": "", "by": [] } });
            ask!(log, "focus rank after it", project.focus_rank, { "req": { "session_sid": s, "ballot": { "member_sid": ana, "now": [], "next": [], "later": [] } } });
            ask!(log, "project with a focus", project.project_get, { "sid": ps });

            // one's own tasks
            let list = text(&ask!(log, "todo list", todo.todo_list_set, { "data": { "name": "test_ list" } }));
            let t = text(&ask!(log, "todo", todo.todo_set, { "data": { "title": "Call", "todo_list_sid": list } }));
            let done = ask!(log, "todo complete", todo.todo_complete, { "todo_sid": t });
            log.must("it is done", done["done"] == true);
            ask!(log, "todo complete twice", todo.todo_complete, { "todo_sid": t });
            ask!(log, "todo reopen", todo.todo_reopen, { "todo_sid": t });
            ask!(log, "complete no todo", todo.todo_complete, { "todo_sid": "zzzz" });
            ask!(log, "remove a list in use", todo.todo_list_delete, { "sid": list });
            ask!(log, "remove the todo", todo.todo_delete, { "sid": t });
            ask!(log, "remove the list", todo.todo_list_delete, { "sid": list });
            ask!(log, "remove the list twice", todo.todo_list_delete, { "sid": list });

            // copies
            let export = project.project_export(serde_json::from_value(json!({ "project_sid": ps })).unwrap()).await.map(|v| text(&serde_json::to_value(v).unwrap())).unwrap_or_default();
            log.say("export", serde_json::from_str(&export).map_err(|e| e.to_string()));
            let mut made = vec![ps.clone()];
            if !text(&demo).is_empty() { made.push(text(&demo)); }
            for (name, r) in [
                ("clone", ask!(log, "clone", project.project_clone, { "req": { "project_sid": ps, "name": "test_ Clone", "structure_only": false } })),
                ("structure", ask!(log, "structure", project.project_clone, { "req": { "project_sid": ps, "name": "test_ Structure", "structure_only": true } })),
                ("import", ask!(log, "import", project.project_import, { "req": { "json": export, "name": "" } })),
                ("part", ask!(log, "import of a part", project.project_import, { "req": { "json": "{\"project\":{\"name\":\"test_ Part\"},\"members\":[{\"sid\":\"q\",\"name\":\"Q\"}],\"cards\":[]}", "name": "" } })),
                ("template", ask!(log, "from a template", project.project_create, { "req": { "name": "test_ From", "description": "New", "currency": "", "lead": { "name": " ", "about": "", "email": "", "pubkey": " key " }, "from_template": ps } })),
            ] {
                let at = sid(&r);
                let copy = project.project_export(serde_json::from_value(json!({ "project_sid": at })).unwrap()).await.map(|v| text(&serde_json::to_value(v).unwrap())).unwrap_or_default();
                log.say(&format!("export of {name}"), serde_json::from_str(&copy).map_err(|e| e.to_string()));
                if !at.is_empty() { made.push(at); }
            }
            log.must("five copies", made.len() == 7);
            let bad = project.project_import(serde_json::from_value(json!({ "req": { "json": "{", "name": "" } })).unwrap()).await;
            log.must("no export is refused", bad.is_err_and(|e| e.to_string().contains("not a project export")));

            // Last of the links: the Rust server uses up a sid for this, and Blood does not.
            ask!(log, "link twice with set", plan.link_set, { "data": { "project_sid": ps, "from_kind": "milestone", "from_sid": m1, "rel": "needs", "to_kind": "requirement", "to_sid": r1 } });

            // removing
            ask!(log, "remove a deliverable", plan.item_remove, { "item": { "kind": "deliverable", "sid": d1 } });
            ask!(log, "remove a loose deliverable", plan.item_remove, { "item": { "kind": "deliverable", "sid": d2 } });
            ask!(log, "remove a board", plan.item_remove, { "item": { "kind": "board", "sid": b } });
            ask!(log, "remove a member", plan.item_remove, { "item": { "kind": "member", "sid": ben } });
            ask!(log, "remove what is gone", plan.item_remove, { "item": { "kind": "board", "sid": b } });
            ask!(log, "remove a project as an item", plan.item_remove, { "item": { "kind": "project", "sid": ps } });
            ask!(log, "counts", system.system_counts, { "project_sid": ps });
            ask!(log, "counts of nothing", system.system_counts, { "project_sid": "zzzz" });
            if fresh { ask!(log, "counts of all", system.system_counts, { "project_sid": "" }); }
            for at in made.iter().skip(if fresh { 2 } else { 0 }) { ask!(log, "remove a project", project.project_remove, { "project_sid": at }); }
            ask!(log, "remove no project", project.project_remove, { "project_sid": "zzzz" });
            if fresh {
                ask!(log, "reset", system.system_reset, {});
                let left = ask!(log, "projects after it", project.project_list, {});
                log.must("nothing is left", left.as_array().is_some_and(|a| a.is_empty()));
            }
            eprintln!("{} steps, {} wrong", log.steps, log.wrong);
            log.wrong
        }
    };
}
pub(crate) use steps;
