//! Offline lab recovery. There is no recovery opcode on the lease socket.
use super::{check, endpoint, pending_entry, record, Result, Target};
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Seek, SeekFrom, Write};
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::path::{Path, PathBuf};
use std::time::Duration;

pub(super) fn boot_id() -> Result<String> {
    let id = fs::read_to_string("/proc/sys/kernel/random/boot_id")?;
    Ok(id.trim().into())
}

fn evidence(path: &Path, uid: u32) -> Result<String> {
    let mut file = OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(path)?;
    let m = file.metadata()?;
    check(
        m.is_file() && m.uid() == uid && m.nlink() == 1 && m.mode() & 0o022 == 0,
        "unsafe incident file",
    )?;
    let mut text = String::new();
    Read::by_ref(&mut file)
        .take(2049)
        .read_to_string(&mut text)?;
    check(text.len() <= 2048, "oversized incident file")?;
    Ok(text)
}

// The service manager provisions these two files privately via a trusted
// supervisor. The actor cannot select either reviewer or the input location.
fn approvals(uid: u32, policy: u32, request: &str) -> Result<[u32; 2]> {
    let root = Path::new("/run/aios-review");
    let lane = root.join(uid.to_string());
    for path in [root, &lane] {
        let meta = fs::symlink_metadata(path)?;
        check(
            meta.is_dir() && meta.uid() == 0 && meta.mode() & 0o022 == 0,
            "untrusted review directory",
        )?;
    }
    let mut issuers = [0; 2];
    for (index, role) in ["owner", "reviewer"].iter().enumerate() {
        let path = lane.join(role);
        let meta = fs::symlink_metadata(&path)?;
        let by = meta.uid();
        check(
            meta.is_file()
                && meta.mode() & 0o222 == 0
                && by != 0
                && by != uid
                && by != policy
                && meta.modified()?.elapsed()? <= Duration::from_secs(300),
            "invalid or expired review",
        )?;
        check(
            evidence(&path, by)? == request,
            "different decision or evidence",
        )?;
        issuers[index] = by;
    }
    check(issuers[0] != issuers[1], "two different reviewers required")?;
    Ok(issuers)
}

fn field<'a>(row: &'a str, name: &str) -> Result<&'a str> {
    row.split_ascii_whitespace()
        .find_map(|f| f.strip_prefix(name))
        .ok_or_else(|| "missing incident field".into())
}

fn verify_lease(t: &Target, row: &str, boot: &str) -> Result<(String, String)> {
    let run = field(row, "run=")?;
    check(
        run.len() == 32 && run.bytes().all(|c| c.is_ascii_hexdigit()),
        "invalid run",
    )?;
    let stamp = field(row, "window=")?.parse::<u64>()?;
    let prior = field(row, "prior=")?;
    let value = field(row, "lease=")?.parse::<u64>()?;
    check(
        field(row, "boot=")? == boot,
        "boot changed; never replay an old control",
    )?;
    check(
        (t.min..=t.max).contains(&value) && prior != value.to_string(),
        "lease bounds",
    )?;
    let valid_prior = match t.resource.as_str() {
        "memory" => {
            prior == "max"
                || prior
                    .parse::<u64>()
                    .is_ok_and(|n| n >= 4096 && n % 4096 == 0)
        }
        "cpu" | "io" => prior.parse::<u64>().is_ok_and(|n| (1..=10000).contains(&n)),
        _ => false,
    };
    check(valid_prior, "invalid prior")?;
    check(
        row == pending_entry(t, run, stamp, prior, value)?,
        "prior enrollment differs",
    )?;
    Ok((prior.to_owned(), value.to_string()))
}

fn confirmed(dir: &Path, uid: u32, row: &str, action: &str) -> Result<()> {
    let mut f = OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(dir.join("leases.log"))?;
    let meta = f.metadata()?;
    check(
        meta.is_file() && meta.uid() == uid && meta.nlink() == 1 && meta.mode() & 0o022 == 0,
        "unsafe journal",
    )?;
    // Bound the search, and ignore the first possibly truncated line of the tail.
    let pos = meta.len().saturating_sub(65536);
    f.seek(SeekFrom::Start(pos))?;
    let mut tail = String::new();
    f.take(65537).read_to_string(&mut tail)?;
    check(
        tail.len() <= 65536 && tail.ends_with('\n'),
        "partial journal",
    )?;
    let mut began = false;
    let mut seen = false;
    for line in tail.lines().skip(usize::from(pos > 0)) {
        let (_, body) = line.split_once(' ').ok_or("bad journal")?;
        if let Some(lease) = body.strip_prefix("BEGIN ") {
            began = lease == row;
            seen = false;
        } else if let Some(lease) = body.strip_prefix("VERIFIED ") {
            seen = began && lease == row;
        } else if began && body.starts_with("RESTORED ") {
            // A lease value seen after a completed restoration may be a new
            // writer's value. Only non-writing confirmation is permissible.
            check(
                action == "confirm" && body.starts_with(&format!("RESTORED {row} completed=")),
                "restoration already logged",
            )?;
        } else if began && body.starts_with("RECONCILED ") {
            check(
                action == "confirm" && body.ends_with(row),
                "already reconciled; do not replay the lease",
            )?;
        } else if began && body.starts_with("REVIEW_DENIED ") {
            check(
                body.ends_with(&format!(" {row}")),
                "denial unrelated to pending",
            )?;
        } else if began && !body.starts_with("REVIEW ") {
            return Err("ambiguous journal suffix".into());
        }
    }
    check(seen, "missing durable verification for this pending lease")
}

fn absent(path: &Path) -> Result<()> {
    match fs::symlink_metadata(path) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(()),
        _ => Err("watchdog permit or incident marker still present".into()),
    }
}

fn plan(t: &Target, row: &str, action: &str, boot: &str) -> Result<(String, String)> {
    let (prior, leased) = verify_lease(t, row, boot)?;
    check(
        t.permit.file_name() == Some(std::ffi::OsStr::new("permit")),
        "need original watchdog permit",
    )?;
    absent(&t.permit)?;
    t.identity()?;
    let observed = t.value()?;
    check(
        match action {
            "restore" => observed == leased,
            "confirm" => observed == prior,
            _ => false,
        },
        "no authority for current control value",
    )?;
    Ok((prior, leased))
}

fn persist(path: &Path, body: &str) -> Result<()> {
    let mut f = OpenOptions::new()
        .write(true)
        .create_new(true)
        .mode(0o600)
        .open(path)?;
    f.write_all(body.as_bytes())?;
    f.sync_all()?;
    File::open(path.parent().ok_or("receipt path")?)?.sync_all()?;
    Ok(())
}

pub(super) fn command(args: &[String]) -> Result<()> {
    let live = args.len() == 14;
    check(
        live || args.len() == 5,
        "provide enrollment followed by restore/confirm and ticket, or DIR retire TICKET",
    )?;
    let dir = PathBuf::from(&args[2]);
    let action = &args[args.len() - 2];
    let case = &args[args.len() - 1];
    check(
        (4..=48).contains(&case.len())
            && case.bytes().all(|v| v.is_ascii_alphanumeric() || v == b'-'),
        "invalid case ID",
    )?;
    // SAFETY: geteuid has no arguments.
    let uid = unsafe { libc::geteuid() };
    check(
        uid != 0 && dir.is_absolute() && dir.canonicalize()? == dir,
        "unprivileged private state only",
    )?;
    let lock = endpoint::lock(&dir, uid)?;
    absent(&dir.join("retired"))?;
    let pending = dir.join("pending");
    let bytes = evidence(&pending, uid)?;
    let meta = fs::symlink_metadata(&pending)?;
    let boot = boot_id()?;
    let mut request = format!("GP1 case={case} action={action} actor={uid} boot={boot} state={} marker={} changed={}.{}\n",
        lock.metadata()?.ino(),meta.ino(),meta.ctime(),meta.ctime_nsec());
    let enrolled = if live {
        let (_, t, _) = super::enrollment(args)?;
        let row = bytes.strip_suffix('\n').ok_or("incomplete pending")?;
        confirmed(&dir, uid, row, action)?;
        let (prior, leased) = plan(&t, row, action, &boot)?;
        let group = t.group.to_str().ok_or("invalid path")?;
        check(group.bytes().all(|b| b.is_ascii_graphic()), "unsafe path")?;
        request.push_str(&format!(
            "exclusive=yes group={group} min={} max={} current={}\n{bytes}",
            t.min,
            t.max,
            t.value()?
        ));
        Some((t, prior, leased))
    } else {
        check(action == "retire", "only retirement can omit a live target")?;
        // Quarantine never discards evidence, restores a value or unlocks this directory.
        request.push_str("quarantine=yes no_control_write=yes pending_hex=");
        for b in bytes.as_bytes() {
            use std::fmt::Write;
            write!(request, "{b:02x}")?;
        }
        request.push('\n');
        None
    };
    if args[1] == "--review" {
        print!("{request}");
        return Ok(());
    }
    let policy = enrolled.as_ref().map(|(t, _, _)| t.uid).unwrap_or(0);
    let [first, second] = match approvals(uid, policy, &request) {
        Ok(pair) => pair,
        Err(error) => {
            if live {
                let row = bytes.trim_end();
                record(
                    &dir,
                    &format!("REVIEW_DENIED case={case} action={action} {row}"),
                )?;
                super::trace::report(row, "review_denied", action, case, None)?;
            }
            return Err(error);
        }
    };
    let receipt = dir.join(format!("review-{case}"));
    persist(
        &receipt,
        &format!("owner={first} reviewer={second}\n{request}"),
    )?;
    let audit = format!("case={case} action={action} actor={uid} owner={first} reviewer={second}");
    if live {
        super::trace::report(
            bytes.trim_end(),
            "review",
            action,
            case,
            Some([first, second]),
        )?;
    }
    record(&dir, &format!("REVIEW {audit}"))?;
    check(
        approvals(uid, policy, &request)? == [first, second],
        "approvals changed",
    )?;
    check(evidence(&pending, uid)? == bytes, "evidence changed")?;
    if let Some((t, prior, leased)) = enrolled {
        let row = bytes.trim_end();
        confirmed(&dir, uid, row, action)?;
        plan(&t, row, action, &boot)?;
        if action == "restore" {
            if let Err(error) = t.restore(&prior, &leased) {
                record(&dir, &format!("REVIEW_FAILED {audit} {row}"))?;
                super::trace::report(row, "review_failed", action, case, Some([first, second]))?;
                return Err(error);
            }
        }
        t.identity()?;
        check(t.value()? == prior, "final readback conflict")?;
        record(&dir, &format!("RECONCILED {audit} readback={prior} {row}"))?;
        super::trace::report(row, "reconciled", action, case, Some([first, second]))?;
        check(evidence(&pending, uid)? == bytes, "pending replaced")?;
        fs::remove_file(&pending)?;
    } else {
        persist(&dir.join("retired"), &format!("{audit}\n"))?;
        record(&dir, &format!("QUARANTINED {audit} unresolved=true"))?;
    }
    lock.sync_all()?;
    println!("REVIEWED {action} case={case}");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tests::{Fixture, RUN};

    #[test]
    fn recovery_rejects_old_boot_conflicts_and_live_permits() {
        let f = Fixture::new();
        let boot = boot_id().unwrap();
        let row = pending_entry(&f.t, RUN, 123, "100", 150).unwrap();
        assert!(verify_lease(&f.t, &row, "other-boot").is_err());
        for bad in ["", "truncated", &format!("{row} boot=fake")] {
            assert!(verify_lease(&f.t, bad, &boot).is_err());
        }
        assert!(plan(&f.t, &row, "confirm", &boot).is_err());
        fs::remove_file(&f.t.permit).unwrap();
        assert!(plan(&f.t, &row, "confirm", &boot).is_ok());
        assert!(plan(&f.t, &row, "restore", &boot).is_err());
        f.t.write("125").unwrap();
        assert!(plan(&f.t, &row, "restore", &boot).is_err());
        f.t.write("150").unwrap();
        assert!(plan(&f.t, &row, "restore", &boot).is_ok());
        assert!(plan(&f.t, &row, "confirm", &boot).is_err());
        fs::write(f.t.group.join("cgroup.procs"), "77 78").unwrap();
        assert!(plan(&f.t, &row, "restore", &boot).is_err());
        assert_eq!(f.t.value().unwrap(), "150");
    }

    #[test]
    fn review_needs_a_matching_durable_readback_and_no_ticket_overwrite() {
        let f = Fixture::new();
        let uid = f.dir.metadata().unwrap().uid();
        let row = pending_entry(&f.t, RUN, 123, "100", 150).unwrap();
        record(&f.dir, &format!("BEGIN {row}")).unwrap();
        assert!(confirmed(&f.dir, uid, &row, "restore").is_err());
        record(&f.dir, &format!("VERIFIED {row}")).unwrap();
        confirmed(&f.dir, uid, &row, "restore").unwrap();
        assert!(confirmed(
            &f.dir,
            uid,
            &row.replace("prior=100", "prior=105"),
            "restore"
        )
        .is_err());
        record(&f.dir, &format!("RESTORED {row} completed=true")).unwrap();
        assert!(confirmed(&f.dir, uid, &row, "restore").is_err());
        confirmed(&f.dir, uid, &row, "confirm").unwrap();
        let receipt = f.dir.join("review-case");
        persist(&receipt, "first").unwrap();
        assert!(persist(&receipt, "again").is_err());
        assert_eq!(fs::read_to_string(receipt).unwrap(), "first");
        record(&f.dir, "BEGIN different").unwrap();
        assert!(confirmed(&f.dir, uid, &row, "restore").is_err());
    }
}
