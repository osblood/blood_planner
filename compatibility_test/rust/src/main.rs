//! `planner_test blood|rust [fresh]`: the planner test from Rust.
//!
//! It does the same steps as `compatibility_test/blood/steps.blood`, with the same names, and prints every answer
//! as one line. So the two clients can be compared, and the two servers. The clients are made by the
//! macro from `services/hero_planner/oschemas`. `fresh`: the database is only for this test, so all of it may go.
mod steps;
mod text;

macro_rules! client {
    ($module:ident, $service:literal) => {
        mod $module {
            pub mod board { herolib_macros::binary_client!("../../services/hero_planner/oschemas/board", service = $service, domain = "board", name = "Client"); }
            pub mod code { herolib_macros::binary_client!("../../services/hero_planner/oschemas/code", service = $service, domain = "code", name = "Client"); }
            pub mod money { herolib_macros::binary_client!("../../services/hero_planner/oschemas/money", service = $service, domain = "money", name = "Client"); }
            pub mod plan { herolib_macros::binary_client!("../../services/hero_planner/oschemas/plan", service = $service, domain = "plan", name = "Client"); }
            pub mod project { herolib_macros::binary_client!("../../services/hero_planner/oschemas/project", service = $service, domain = "project", name = "Client"); }
            pub mod report { herolib_macros::binary_client!("../../services/hero_planner/oschemas/report", service = $service, domain = "report", name = "Client"); }
            pub mod resource { herolib_macros::binary_client!("../../services/hero_planner/oschemas/resource", service = $service, domain = "resource", name = "Client"); }
            pub mod system { herolib_macros::binary_client!("../../services/hero_planner/oschemas/system", service = $service, domain = "system", name = "Client"); }
            pub mod todo { herolib_macros::binary_client!("../../services/hero_planner/oschemas/todo", service = $service, domain = "todo", name = "Client"); }
            pub mod track { herolib_macros::binary_client!("../../services/hero_planner/oschemas/track", service = $service, domain = "track", name = "Client"); }
            pub mod work { herolib_macros::binary_client!("../../services/hero_planner/oschemas/work", service = $service, domain = "work", name = "Client"); }
            crate::steps::steps!();
        }
    };
}
client!(blood, "test_hero_planner_blood");
client!(rust, "hero_planner");

#[tokio::main]
async fn main() {
    let args: Vec<String> = std::env::args().collect();
    let fresh = args.iter().any(|a| a == "fresh");
    let wrong = match args.get(1).map(String::as_str) {
        Some("blood") => blood::run(fresh).await,
        Some("rust") => rust::run(fresh).await,
        _ => { eprintln!("planner_test blood|rust [fresh]"); 2 }
    };
    std::process::exit(wrong);
}
