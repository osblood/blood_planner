//! `planner_judge FILE`: the real Rust planner, on a store of its own, at its standard socket.
//!
//! It is the judge: what it answers is right by definition. It runs the code of the checkout
//! hero_planner, branch `development`, unchanged.
//!
//! `planner_judge check FILE`: the SQLite of C looks at a file that Blood wrote. Blood has a SQLite of
//! its own, `bsqlite`, and that cannot be its own judge.
mod check;

#[tokio::main]
async fn main() {
    let Some(file) = std::env::args().nth(1) else {
        eprintln!("planner_judge FILE | planner_judge check FILE");
        std::process::exit(2);
    };
    if file == "check" {
        std::process::exit(check::check(&std::env::args().nth(2).expect("planner_judge check FILE")));
    }
    herolib_core::secrets::set("HERO_PLANNER_OSIS_MODE", "sqlite");
    herolib_core::secrets::set("HERO_PLANNER_OSIS_PATH", &file);
    hero_planner_server::run(hero_lifecycle::stamp!()).await.unwrap();
}
