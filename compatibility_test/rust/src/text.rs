//! An answer as one line of text that is the same from every server: names sorted, nothing for what
//! is not there, and no moment of the clock.
use serde_json::Value;

const DAY: i64 = 86_400;

pub fn now() -> i64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_secs() as i64
}

/// Midnight of the day that is `n` days from now.
pub fn day(n: i64) -> i64 {
    (now() / DAY + n) * DAY
}

/// A moment: just now, a midnight as it is, and of any other only the day.
fn moment(n: i64) -> String {
    if (now() - n).abs() < 600 { "now".into() } else if n % DAY == 0 { n.to_string() } else { format!("day {}", n / DAY) }
}

fn number(x: f64) -> String {
    if x.fract() == 0.0 {
        if (1e9..1e10).contains(&x) { moment(x as i64) } else { format!("{}", x as i64) }
    } else {
        let cents = (x * 100.0).round() as i64;
        format!("{}{}.{:02}", if x < 0.0 { "-" } else { "" }, cents.abs() / 100, cents.abs() % 100)
    }
}

pub fn line(v: &Value) -> String {
    match v {
        Value::Null => "null".into(),
        Value::Bool(b) => b.to_string(),
        Value::Number(n) => number(n.as_f64().unwrap()),
        Value::String(s) => match s.parse::<i64>() {
            Ok(n) if s.len() == 10 => format!("\"{}\"", moment(n)),
            _ => serde_json::to_string(s).unwrap(),
        },
        Value::Array(a) => format!("[{}]", a.iter().map(line).collect::<Vec<_>>().join(",")),
        Value::Object(o) => {
            let mut all: Vec<_> = o.iter().filter(|(_, v)| !v.is_null()).collect();
            all.sort_by(|a, b| a.0.cmp(b.0));
            format!("{{{}}}", all.iter().map(|(k, v)| format!("{k}:{}", line(v))).collect::<Vec<_>>().join(","))
        }
    }
}
