//! `planner_judge FILE`: the SQLite of C looks at a file that Blood wrote. Blood has a SQLite of
//! its own, `bsqlite`, and that cannot be its own judge.
mod check;

fn main() {
    let Some(file) = std::env::args().nth(1) else {
        eprintln!("planner_judge FILE");
        std::process::exit(2);
    };
    std::process::exit(check::check(&file));
}
