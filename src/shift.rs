use std::fmt::Write;

const SHIFT_END: u32 = 60;
const DISPATCH_MINUTES: [u32; 2] = [0, 20];
const FLOOD_LIMIT_L: u32 = 200_000;

#[derive(Clone, Copy)]
struct Bench {
    id: &'static str,
    tonnes: u32,
    grade: u32,
    recovery: u32,
    haul_minutes: u32,
}

fn benches() -> [Bench; 2] {
    let mut rows = include_str!("../fixtures/shift.csv").lines().skip(1);
    let result = ["lower", "west"].map(|id| {
        let mut columns = rows.next().expect("bench row").split(',');
        assert_eq!(columns.next(), Some(id));
        let numbers = ["tonnes", "grade", "recovery", "haul minutes"]
            .map(|field| columns.next().expect(field).parse::<u32>().expect(field));
        let [tonnes, grade, recovery, haul_minutes] = numbers;
        assert!(tonnes > 0 && recovery <= 100 && (1..DISPATCH_MINUTES[1]).contains(&haul_minutes));
        assert!(columns.next().is_none(), "extra bench field");
        Bench {
            id,
            tonnes,
            grade,
            recovery,
            haul_minutes,
        }
    });
    assert!(rows.next().is_none(), "extra bench row");
    result
}

struct Conditions {
    rain: u32,
    pumped: u32,
    stored: u32,
    lower_flooded: bool,
    upper_restricted: bool,
}

fn conditions() -> [Conditions; SHIFT_END as usize + 1] {
    let mut stored = 0;
    std::array::from_fn(|minute| {
        let rain = if (11..=30).contains(&minute) {
            30_000
        } else {
            0
        };
        let pumped = 10_000.min(stored + rain);
        stored = stored + rain - pumped;
        Conditions {
            rain,
            pumped,
            stored,
            lower_flooded: stored >= FLOOD_LIMIT_L,
            upper_restricted: minute >= 15,
        }
    })
}

fn replay(bench: Bench) -> String {
    let mut trace = format!("{{\"bench\":\"{}\",\"frames\":[\n", bench.id);
    let mut delivered = 0;
    let mut arrival = None;
    let mut route = "";
    let mut contained = 0;
    let mut recovered_mg = 0;
    let weather = conditions();

    for minute in 0..=SHIFT_END {
        let Conditions {
            rain,
            pumped,
            stored,
            lower_flooded,
            upper_restricted,
        } = weather[minute as usize];
        let access_lost = bench.id == "lower" && lower_flooded && upper_restricted;
        let mut event = "";
        let mut event_route = "";

        if arrival == Some(minute) {
            arrival = None;
            delivered += u64::from(bench.tonnes);
            contained = delivered * u64::from(bench.grade);
            recovered_mg = contained * u64::from(bench.recovery) * 10;
            event = "delivered";
            event_route = route;
        }
        if DISPATCH_MINUTES.contains(&minute) {
            let end = minute + bench.haul_minutes;
            let trip = &weather[minute as usize..end as usize];
            // A trip must finish before its road closes. Try the direct road first.
            let available_route = if bench.id == "west" {
                Some("west")
            } else if !trip.iter().any(|tick| tick.lower_flooded) {
                Some("lower")
            } else if !trip.iter().any(|tick| tick.upper_restricted) {
                Some("upper")
            } else {
                None
            };
            if let Some(next_route) = available_route {
                route = next_route;
                arrival = Some(end);
                event = "dispatched";
                event_route = route;
            } else {
                event = "dispatch_blocked";
            }
        }

        let truck = if let Some(end) = arrival {
            let elapsed = bench.haul_minutes - (end - minute);
            format!(
                "{{\"route\":\"{route}\",\"elapsed\":{elapsed},\"duration\":{}}}",
                bench.haul_minutes
            )
        } else {
            "null".to_owned()
        };
        let comma = if minute == SHIFT_END { "" } else { "," };
        writeln!(trace, "{{\"minute\":{minute},\"rain_l\":{rain},\"pumped_l\":{pumped},\"stored_l\":{stored},\"lower_flooded\":{lower_flooded},\"upper_restricted\":{upper_restricted},\"access_lost\":{access_lost},\"truck\":{truck},\"event\":\"{event}\",\"route\":\"{event_route}\",\"tonnes\":{delivered},\"contained_g\":{contained},\"recovered_mg\":{recovered_mg}}}{comma}").unwrap();
    }
    trace.push_str("]}");
    trace
}

pub fn print() {
    let [lower, west] = benches().map(replay);
    println!("{{\"plans\":[{lower},{west}]}}");
}
