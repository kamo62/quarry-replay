mod shift;

const CUT_VOLUME: u32 = 4;
const INITIAL_TERRAIN: [u32; 4] = [6, 6, 2, 6];
const TOTAL_VOLUME: u32 = 20;

#[derive(Clone, Copy)]
#[repr(usize)]
enum Cell {
    Crest,
    Support,
    Road,
    Remote,
}

#[derive(Clone, Copy)]
enum Route {
    Direct,
    Detour,
}

impl Route {
    fn minutes(self) -> u32 {
        match self {
            Self::Direct => 4,
            Self::Detour => 11,
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct Site {
    terrain: [u32; 4],
    truck: u32,
    stockpile: u32,
    minute: u32,
}

impl Site {
    fn new() -> Self {
        Self {
            terrain: INITIAL_TERRAIN,
            truck: 0,
            stockpile: 0,
            minute: 0,
        }
    }

    fn cut(&mut self, cell: Cell) {
        assert_eq!(self.truck, 0, "truck must be empty before loading");
        self.terrain[cell as usize] -= CUT_VOLUME;
        self.truck += CUT_VOLUME;
        self.minute += 1;

        let slope_limit = if self.terrain[Cell::Support as usize] >= 4 {
            4
        } else {
            1
        };
        while self.terrain[Cell::Crest as usize] > self.terrain[Cell::Road as usize] + slope_limit {
            self.terrain[Cell::Crest as usize] -= 1;
            self.terrain[Cell::Road as usize] += 1;
        }
    }

    fn road_blocked(&self) -> bool {
        self.terrain[Cell::Road as usize] > INITIAL_TERRAIN[Cell::Road as usize]
    }

    fn haul(&mut self) -> Route {
        let route = if self.road_blocked() {
            Route::Detour
        } else {
            Route::Direct
        };
        self.minute += route.minutes();
        self.stockpile += self.truck;
        self.truck = 0;
        route
    }

    fn total(&self) -> u32 {
        self.terrain.iter().sum::<u32>() + self.truck + self.stockpile
    }
}

struct Event {
    action: &'static str,
    site: Site,
}

fn scenario(first: Cell, second: Cell) -> Vec<Event> {
    let mut site = Site::new();
    let mut events = vec![Event {
        action: "start",
        site: site.clone(),
    }];
    for cell in [first, second] {
        site.cut(cell);
        let action = match cell {
            Cell::Support => "cut support",
            Cell::Remote => "cut remote",
            _ => unreachable!("fixture only excavates support and remote benches"),
        };
        events.push(Event {
            action,
            site: site.clone(),
        });
        let action = match site.haul() {
            Route::Direct => "haul direct",
            Route::Detour => "haul detour",
        };
        events.push(Event {
            action,
            site: site.clone(),
        });
    }
    events
}

fn print_scenario(name: &str, events: &[Event]) {
    println!("    {{\"name\": \"{name}\", \"events\": [");
    for (index, event) in events.iter().enumerate() {
        let site = &event.site;
        assert_eq!(site.total(), TOTAL_VOLUME);
        let comma = if index + 1 < events.len() { "," } else { "" };
        println!(
            "      {{\"action\": \"{}\", \"terrain\": {:?}, \"truck\": {}, \"stockpile\": {}, \"minute\": {}, \"road_blocked\": {}}}{comma}",
            event.action,
            site.terrain,
            site.truck,
            site.stockpile,
            site.minute,
            site.road_blocked()
        );
    }
    print!("    ]}}");
}

fn main() {
    match std::env::args().skip(1).collect::<Vec<_>>().as_slice() {
        [] => {}
        [command] if command == "shift" => return shift::print(),
        _ => {
            eprintln!("Usage: quarry-replay [shift]");
            std::process::exit(2);
        }
    }
    println!("{{\"scenarios\": [");
    print_scenario("Support first", &scenario(Cell::Support, Cell::Remote));
    println!(",");
    print_scenario("Remote first", &scenario(Cell::Remote, Cell::Support));
    println!("\n]}}");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn same_volume_different_first_dispatch() {
        let support = scenario(Cell::Support, Cell::Remote);
        let remote = scenario(Cell::Remote, Cell::Support);
        assert_eq!(support[1].site.terrain, [4, 2, 4, 6]);
        assert_eq!(remote[1].site.terrain, [6, 6, 2, 2]);
        assert_eq!(support[2].action, "haul detour");
        assert_eq!(remote[2].action, "haul direct");
        assert_eq!(support[2].site.minute, 12);
        assert_eq!(remote[2].site.minute, 5);
        assert_eq!(support[4].site.terrain, remote[4].site.terrain);
        assert_eq!(support[4].site.stockpile, 8);
        assert_eq!(remote[4].site.stockpile, 8);
        assert!(support
            .iter()
            .chain(&remote)
            .all(|event| event.site.total() == 20));
    }
}
