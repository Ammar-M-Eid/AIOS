use std::collections::{BTreeMap, BTreeSet};
use std::io::{self, Read};

// One exclusive, non-recursive blocking mutex per waiting thread.
fn detect(input: &str) -> Result<Vec<Vec<&str>>, ()> {
    let mut edges = BTreeMap::new();
    let mut owners = BTreeMap::new();
    for line in input.lines() {
        let fields: Vec<_> = line.split(' ').collect();
        let &[waiter, lock, owner] = fields.as_slice() else {
            return Err(());
        };
        if fields.iter().any(|s| {
            s.is_empty()
                || s.len() > 48
                || !s
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
        }) || edges.insert(waiter, owner).is_some()
            || owners.insert(lock, owner).is_some_and(|old| old != owner)
        {
            return Err(());
        }
    }
    let mut done = BTreeSet::new();
    let mut cycles = Vec::new();
    for &start in edges.keys() {
        let mut node = start;
        let mut path = Vec::new();
        let mut positions = BTreeMap::new();
        while let Some(&next) = edges.get(node) {
            if done.contains(node) {
                break;
            }
            if let Some(i) = positions.insert(node, path.len()) {
                cycles.push(path[i..].to_vec());
                break;
            }
            path.push(node);
            node = next;
        }
        done.extend(path);
    }
    Ok(cycles)
}

fn main() -> Result<(), &'static str> {
    let mut data = String::new();
    io::stdin()
        .take(262145)
        .read_to_string(&mut data)
        .map_err(|_| "input error")?;
    if data.len() > 262144 {
        return Err("oversized graph");
    }
    let cycles = detect(&data).map_err(|_| "invalid graph")?;
    println!("{}", cycles.len());
    for cycle in cycles {
        println!("{}", cycle.join(" "));
    }
    Ok(())
}

#[test]
fn separate_cycles_and_tail() {
    assert_eq!(
        detect("A x B\nB y C\nC z B\nD q D").unwrap(),
        vec![vec!["B", "C"], vec!["D"]]
    );
}
#[test]
fn ordinary_contention() {
    assert!(detect("A x B\nC x B").unwrap().is_empty());
    assert!(detect("").unwrap().is_empty());
}
#[test]
fn conflicts() {
    for bad in ["A x B\nA y C", "A x B\nC x D", "A B", "A  B"] {
        assert!(detect(bad).is_err());
    }
}

#[test]
fn long_finite_chain_and_two_thread_cycle() {
    let mut graph = String::new();
    for i in 0..8000 {
        graph.push_str(&format!("T{} m{} T{}\n", i, i, i + 1));
    }
    assert!(detect(&graph).unwrap().is_empty());
    graph.push_str("T8000 m8000 T7999");
    assert_eq!(detect(&graph).unwrap(), vec![vec!["T7999", "T8000"]]);
}
