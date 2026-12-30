use super::*;
use std::os::unix::fs::PermissionsExt;

pub(super) struct Fixture {
    pub(super) dir: PathBuf,
    pub(super) t: Target,
}
pub(super) const RUN: &str = "10101010101010101010101010101010";
impl Fixture {
    pub(super) fn new() -> Self {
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
        fs::write(dir.join("77/status"), "Uid: 2001 2001 2001 2001").unwrap();
        let permit = dir.join("permit");
        fs::write(&permit, format!("{} {}", RUN, monotonic().unwrap())).unwrap();
        let t = Target {
            reviewed: false,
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
    assert!(f
        .t
        .authorize(&msg.replace("77 888", "77 889"), 2001)
        .is_err());
    fs::write(&f.t.permit, format!("{RUN} {}", u64::MAX)).unwrap();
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
    // A zero-block failure may persist the directory entry alone. Its
    // presence still disallows admission, even with no decodable identity.
    let pending = f.dir.join("pending");
    let uid = f.dir.metadata().unwrap().uid();
    fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o700)).unwrap();
    fs::write(&pending, b"").unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    assert_eq!(fs::metadata(&pending).unwrap().len(), 0);
    fs::write(&pending, "prior incident").unwrap();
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

#[test]
fn non_leaf_and_protected_targets_are_rejected() {
    let mut f = Fixture::new();
    fs::write(f.dir.join("77/status"), "Uid: 2001 0 2001 2001").unwrap();
    assert!(f.t.identity().is_err());
    fs::write(f.dir.join("77/status"), "Uid: 2001 2001 2001 2001").unwrap();
    let child = f.t.group.join("other");
    fs::create_dir(&child).unwrap();
    assert!(f.t.write("150").is_err());
    assert_eq!(f.t.value().unwrap(), "100");
    fs::remove_dir(&child).unwrap();
    for pid in [1, std::process::id()] {
        f.t.pid = pid;
        fs::write(f.t.group.join("cgroup.procs"), pid.to_string()).unwrap();
        assert_eq!(f.t.identity().unwrap_err().to_string(), "protected target");
    }
}

#[test]
fn journal_failure_and_revoked_admission_do_not_write() {
    let f = Fixture::new();
    let (mut a, _b) = UnixStream::pair().unwrap();
    fs::create_dir(f.dir.join("leases.log")).unwrap();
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
    assert!(f.dir.join("pending").exists());

    let f = Fixture::new();
    fs::remove_file(&f.t.permit).unwrap();
    f.t.write("150").unwrap();
    assert!(lease(
        false,
        &f.t,
        &f.dir,
        &mut a,
        RUN.into(),
        monotonic().unwrap(),
        120
    )
    .is_err());
    assert_eq!(f.t.value().unwrap(), "150");
    let log = fs::read_to_string(f.dir.join("leases.log")).unwrap();
    assert!(log.contains("ABORTED"));
    assert!(!log.contains("RESTORED"));
    assert!(!f.dir.join("pending").exists());
}

#[test]
fn control_changed_during_lease_preserves_evidence() {
    let f = Fixture::new();
    let (mut a, mut b) = UnixStream::pair().unwrap();
    thread::scope(|s| {
        s.spawn(|| {
            b.set_read_timeout(Some(Duration::from_secs(3))).unwrap();
            let mut reply = [0; 9];
            b.read_exact(&mut reply).unwrap();
            assert_eq!(&reply, b"VERIFIED\n");
            fs::write(f.t.file().unwrap(), "125").unwrap();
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
    assert_eq!(f.t.value().unwrap(), "125");
    assert!(f.dir.join("pending").exists());
    assert!(!fs::read_to_string(f.dir.join("leases.log"))
        .unwrap()
        .contains("RESTORED"));
}

#[test]
fn control_link_cannot_redirect_a_write() {
    let f = Fixture::new();
    let other = f.dir.join("other");
    fs::write(&other, "100").unwrap();
    let control = f.t.file().unwrap();
    fs::remove_file(&control).unwrap();
    std::os::unix::fs::symlink(&other, &control).unwrap();
    assert!(f.t.write("150").is_err());
    assert_eq!(fs::read_to_string(other).unwrap(), "100");
}

#[test]
fn linked_completion_journal_preserves_evidence_after_restore() {
    let f = Fixture::new();
    let (mut service, mut client) = UnixStream::pair().unwrap();
    let log = f.dir.join("leases.log");
    let saved = f.dir.join("verified.log");
    thread::scope(|scope| {
        scope.spawn(|| {
            client
                .set_read_timeout(Some(Duration::from_secs(3)))
                .unwrap();
            let mut reply = [0; 9];
            client.read_exact(&mut reply).unwrap();
            assert_eq!(&reply, b"VERIFIED\n");
            fs::rename(&log, &saved).unwrap();
            std::os::unix::fs::symlink("/dev/full", &log).unwrap();
        });
        let result = lease(
            false,
            &f.t,
            &f.dir,
            &mut service,
            RUN.into(),
            monotonic().unwrap(),
            150,
        );
        let error = result.unwrap_err();
        assert_eq!(
            error.downcast_ref::<io::Error>().unwrap().raw_os_error(),
            Some(libc::ELOOP)
        );
    });
    assert_eq!(f.t.value().unwrap(), "100");
    let evidence = fs::read(f.dir.join("pending")).unwrap();
    assert!(!evidence.is_empty());
    assert!(fs::read_to_string(&saved).unwrap().contains("VERIFIED "));
    fs::remove_file(log).unwrap();
    fs::rename(saved, f.dir.join("leases.log")).unwrap();
    let uid = f.dir.metadata().unwrap().uid();
    fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o700)).unwrap();
    assert!(endpoint::bind(&f.dir, uid).is_err());
    assert_eq!(fs::read(f.dir.join("pending")).unwrap(), evidence);
}

#[test]
fn failed_journal_sync_leaves_control_untouched() {
    let f = Fixture::new();
    std::os::unix::fs::symlink("/dev/full", f.dir.join("leases.log")).unwrap();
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
    assert!(f.dir.join("pending").exists());
}
