use super::*;

struct Fixture {
    dir: PathBuf,
    t: Target,
}
const RUN: &str = "10101010101010101010101010101010";
impl Fixture {
    fn new() -> Self {
        let dir = std::env::temp_dir().join(format!(
            "aios-test-{}-{}",
            std::process::id(),
            monotonic().unwrap()
        ));
        fs::create_dir(&dir).unwrap();
        let group = dir.join("group");
        fs::create_dir(&group).unwrap();
        fs::write(group.join("cpu.weight"), "100").unwrap();
        fs::write(group.join("memory.high"), "max").unwrap();
        fs::write(group.join("io.weight"), "8:1 90").unwrap();
        fs::write(group.join("cgroup.procs"), "77\n").unwrap();
        fs::create_dir(dir.join("77")).unwrap();
        fs::write(
            dir.join("77/stat"),
            format!("77 (task) {}888 0", "0 ".repeat(19)),
        )
        .unwrap();
        let permit = dir.join("permit");
        fs::write(&permit, format!("{} {}", RUN, monotonic().unwrap())).unwrap();
        let t = Target {
            ino: group.metadata().unwrap().ino(),
            group,
            pid: 77,
            ticks: 888,
            resource: "cpu".into(),
            device: "-".into(),
            device_ino: None,
            min: 50,
            max: 200,
            uid: 2001,
            permit,
            proc: dir.clone(),
        };
        Self { dir, t }
    }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.dir);
    }
}

#[test]
fn admission() {
    let f = Fixture::new();
    let msg = format!("{} {} 77 888 cpu 150", RUN, monotonic().unwrap());
    assert!(f.t.authorize(&msg, 2001).is_ok());
    assert!(f.t.authorize(&msg, 42).is_err());
    for bad in ["cpu 201", "io 150", "memory.max 100", "cpu 99 extra"] {
        assert!(f.t.authorize(&msg.replace("cpu 150", bad), 2001).is_err());
    }
    assert!(f.t.authorize(&msg.replace("888", "889"), 2001).is_err());
    fs::write(&f.t.permit, format!("{RUN} 0")).unwrap();
    assert!(f.t.authorize(&msg, 2001).is_err());
}
#[test]
fn ownership_and_recovery() {
    let f = Fixture::new();
    f.t.write("150").unwrap();
    assert_eq!(f.t.value().unwrap(), "150");
    assert!(f.t.restore("100", "145").is_err());
    f.t.restore("100", "150").unwrap();
    assert_eq!(f.t.value().unwrap(), "100");
    fs::write(f.t.group.join("cgroup.procs"), "77\n78").unwrap();
    assert!(f.t.write("110").is_err());
}
#[test]
fn device_and_memory() {
    let mut f = Fixture::new();
    f.t.resource = "io".into();
    f.t.device = "8:1".into();
    f.t.write("100").unwrap();
    f.t.restore("90", "100").unwrap();
    f.t.device = "8:2".into();
    assert!(f.t.value().is_err());
    f.t.resource = "memory".into();
    f.t.device = "-".into();
    f.t.write("4096").unwrap();
    f.t.restore("max", "4096").unwrap();
    assert_eq!(f.t.value().unwrap(), "max");
}
#[test]
fn watchdog_loss_restores() {
    let f = Fixture::new();
    let (mut a, mut b) = UnixStream::pair().unwrap();
    assert_eq!(peer(&a).unwrap(), peer(&b).unwrap());
    thread::scope(|s| {
        s.spawn(|| {
            let mut reply = [0; 9];
            b.set_read_timeout(Some(Duration::from_secs(3))).unwrap();
            b.read_exact(&mut reply).unwrap();
            assert_eq!(&reply, b"VERIFIED\n");
            fs::remove_file(&f.t.permit).unwrap();
        });
        assert!(lease(
            false,
            &f.t,
            &f.dir,
            &mut a,
            RUN.into(),
            monotonic().unwrap(),
            150
        )
        .is_err());
    });
    assert_eq!(f.t.value().unwrap(), "100");
    assert!(!f.dir.join("pending").exists());
}

#[test]
fn unresolved_lease_blocks_overwrite() {
    let f = Fixture::new();
    fs::write(f.dir.join("pending"), "prior incident").unwrap();
    let (mut a, _b) = UnixStream::pair().unwrap();
    assert!(lease(
        false,
        &f.t,
        &f.dir,
        &mut a,
        RUN.into(),
        monotonic().unwrap(),
        150
    )
    .is_err());
    assert_eq!(f.t.value().unwrap(), "100");
    assert_eq!(
        fs::read_to_string(f.dir.join("pending")).unwrap(),
        "prior incident"
    );
}
#[test]
fn changed_identity_blocks_restore() {
    let mut f = Fixture::new();
    f.t.write("150").unwrap();
    f.t.ticks += 1;
    assert!(f.t.restore("100", "150").is_err());
    assert_eq!(f.t.value().unwrap(), "150");
}

#[test]
fn malformed_watchdog_permit_denies_admission() {
    let fixture = Fixture::new();
    let now = monotonic().unwrap();
    let request = format!("{RUN} {now} 77 888 cpu 150");
    fs::write(&fixture.t.permit, format!("{RUN} {now} revoked\n")).unwrap();
    assert!(fixture.t.authorize(&request, 2001).is_err());
}

#[test]
fn window_requires_exact_memory_profile() {
    let mut f = Fixture::new();
    let before = "67108864";
    assert_eq!(
        lease_duration(false, &f.t, before, 150).unwrap().as_secs(),
        2
    );
    assert!(lease_duration(true, &f.t, before, 150).is_err());
    f.t.resource = "memory".into();
    f.t.min = 64 << 20;
    f.t.max = 160 << 20;
    assert!(lease_duration(true, &f.t, "max", f.t.max).is_err());
    assert!(lease_duration(true, &f.t, before, 128 << 20).is_err());
    assert_eq!(
        lease_duration(true, &f.t, before, f.t.max)
            .unwrap()
            .as_secs(),
        6
    );
}

#[test]
fn refuse_live_or_ambiguous_socket_and_allow_clean_restart() {
    use std::os::unix::fs::symlink;

    let f = Fixture::new();
    let uid = f.dir.metadata().unwrap().uid();
    let socket = f.dir.join("actuator.sock");
    fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o700)).unwrap();
    let (lock, listener) = endpoint::bind(&f.dir, uid).unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    drop(lock);
    // Emulate a previous version with a live socket and no lock.
    assert!(endpoint::bind(&f.dir, uid).is_err());
    drop(listener);
    fs::write(f.dir.join("pending"), "prior evidence").unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    assert!(socket.exists());
    fs::remove_file(f.dir.join("pending")).unwrap();
    drop(endpoint::bind(&f.dir, uid).unwrap());
    fs::remove_file(&socket).unwrap();
    symlink(f.dir.join("watchdog"), &socket).unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    assert!(socket.is_symlink());
    fs::remove_file(&socket).unwrap();
    fs::write(&socket, "other").unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    assert_eq!(fs::read_to_string(&socket).unwrap(), "other");
}
