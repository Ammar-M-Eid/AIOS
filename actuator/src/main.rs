//! Single-target, short lab leases. No shell, dynamic filenames or process moves.
mod endpoint;
mod policy;
mod recovery;
mod trace;
use std::fs::{self, OpenOptions};
use std::io::{self, Read, Write};
use std::os::fd::AsRawFd;
use std::os::unix::{
    fs::{MetadataExt, OpenOptionsExt},
    net::UnixStream,
};
use std::path::{Path, PathBuf};
use std::thread;
use std::time::{Duration, Instant};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
fn check(ok: bool, msg: &'static str) -> Result<()> {
    if !ok {
        return Err(msg.into());
    }
    Ok(())
}

fn monotonic() -> Result<u64> {
    let mut ts = libc::timespec {
        tv_sec: 0,
        tv_nsec: 0,
    };
    // SAFETY: ts is writable and has the platform's timespec layout.
    if unsafe { libc::clock_gettime(libc::CLOCK_MONOTONIC, &mut ts) } != 0 {
        return Err(io::Error::last_os_error().into());
    }
    Ok(ts.tv_sec as u64 * 1_000_000_000 + ts.tv_nsec as u64)
}
fn peer(stream: &UnixStream) -> Result<u32> {
    let mut cred = libc::ucred {
        pid: 0,
        uid: 0,
        gid: 0,
    };
    let mut len = std::mem::size_of_val(&cred) as libc::socklen_t;
    // SAFETY: fd is borrowed for the call and len describes the initialized ucred.
    let rc = unsafe {
        libc::getsockopt(
            stream.as_raw_fd(),
            libc::SOL_SOCKET,
            libc::SO_PEERCRED,
            (&mut cred as *mut libc::ucred).cast(),
            &mut len,
        )
    };
    check(
        rc == 0 && len as usize == std::mem::size_of_val(&cred),
        "peer unavailable",
    )?;
    Ok(cred.uid)
}

#[derive(Debug)]
struct Target {
    group: PathBuf,
    ino: u64,
    pid: u32,
    ticks: u64,
    resource: String,
    device: String,
    device_ino: Option<u64>,
    min: u64,
    max: u64,
    uid: u32,
    permit: PathBuf,
    reviewed: bool,
    proc: PathBuf,
}
impl Target {
    fn profile(&self) -> Result<()> {
        check(self.min <= self.max && self.min > 0, "invalid bounds")?;
        match self.resource.as_str() {
            "cpu" => check(self.max <= 10000 && self.device == "-", "cpu bounds"),
            "memory" => check(
                self.min >= 4096 && self.max <= 1 << 60 && self.device == "-",
                "memory bounds",
            ),
            "io" => {
                let (a, b) = self.device.split_once(':').ok_or("missing device")?;
                check(
                    self.max <= 10000
                        && format!("{}:{}", a.parse::<u32>()?, b.parse::<u32>()?) == self.device,
                    "io bounds",
                )
            }
            _ => Err("unsupported resource".into()),
        }
    }
    fn file(&self) -> Result<PathBuf> {
        Ok(self.group.join(match self.resource.as_str() {
            "cpu" => "cpu.weight",
            "memory" => "memory.high",
            "io" => "io.weight",
            _ => return Err("resource".into()),
        }))
    }
    fn identity(&self) -> Result<()> {
        check(
            self.pid > 1 && self.pid != std::process::id(),
            "protected target",
        )?;
        let meta = fs::symlink_metadata(&self.group)?;
        check(meta.is_dir() && meta.ino() == self.ino, "group replaced")?;
        // A parent control also affects child groups outside this enrollment.
        for child in fs::read_dir(&self.group)? {
            check(!child?.file_type()?.is_dir(), "non-leaf target")?;
        }
        let processes = fs::read_to_string(self.group.join("cgroup.procs"))?;
        check(
            processes.trim() == self.pid.to_string(),
            "target must be sole member",
        )?;
        let task = self.proc.join(self.pid.to_string());
        let status = fs::read_to_string(task.join("status"))?;
        let mut ids = status
            .lines()
            .find_map(|line| line.strip_prefix("Uid:"))
            .ok_or("missing process UID")?
            .split_whitespace();
        for _ in 0..4 {
            check(
                ids.next().ok_or("missing process UID")?.parse::<u32>()? == self.uid,
                "target credentials changed",
            )?;
        }
        check(ids.next().is_none(), "unexpected process UID fields")?;
        let stat = fs::read(task.join("stat"))?;
        let fields = stat.rsplit(|c| *c == b')').next().ok_or("stat")?;
        let start = std::str::from_utf8(fields)?
            .split_whitespace()
            .nth(19)
            .ok_or("start")?;
        check(start.parse::<u64>()? == self.ticks, "process replaced")?;
        if self.resource == "io" && self.proc == Path::new("/proc") {
            check(
                Some(
                    Path::new("/sys/dev/block")
                        .join(&self.device)
                        .metadata()?
                        .ino(),
                ) == self.device_ino,
                "device unavailable",
            )?;
        }
        Ok(())
    }
    fn value(&self) -> Result<String> {
        let raw = fs::read_to_string(self.file()?)?;
        if self.resource == "io" {
            for line in raw.lines() {
                let mut parts = line.split_whitespace();
                if parts.next() == Some(&self.device) {
                    return Ok(parts.next().ok_or("io weight")?.parse::<u64>()?.to_string());
                }
            }
            return Err("explicit device weight required".into());
        }
        if self.resource == "memory" && raw.trim() == "max" {
            return Ok("max".into());
        }
        Ok(raw.trim().parse::<u64>()?.to_string())
    }
    fn control(&self) -> Result<fs::File> {
        self.identity()?;
        let f = OpenOptions::new()
            .write(true)
            .custom_flags(libc::O_NOFOLLOW)
            .open(self.file()?)?;
        // SAFETY: geteuid takes no arguments.
        check(
            f.metadata()?.uid() == unsafe { libc::geteuid() },
            "delegation lost",
        )?;
        Ok(f)
    }
    fn write_control(&self, mut f: fs::File, v: &str) -> Result<()> {
        let text = if self.resource == "io" {
            format!("{} {}\n", self.device, v)
        } else {
            format!("{}\n", v)
        };
        // The regular-file fixture must discard trailing bytes after a shorter write.
        #[cfg(test)]
        f.set_len(0)?;
        check(
            f.write(text.as_bytes())? == text.len(),
            "short control write",
        )
    }
    #[cfg(test)]
    fn write(&self, v: &str) -> Result<()> {
        self.write_control(self.control()?, v)
    }
    fn restore(&self, before: &str, leased: &str) -> Result<()> {
        self.identity()?;
        let current = self.value()?;
        if current == before {
            return Ok(());
        }
        check(current == leased, "control ownership lost")?;
        let control = self.control()?;
        check(self.value()? == leased, "control changed before restore")?;
        self.write_control(control, before)?;
        check(self.value()? == before, "restore verification failed")
    }
    fn healthy(&self, run: &str) -> Result<()> {
        if self.reviewed {
            policy::approved()?;
        }
        let status = fs::read_to_string(&self.permit)?;
        let mut s = status.split_whitespace();
        check(s.next() == Some(run), "wrong watchdog run")?;
        let stamp = s.next().ok_or("no permit")?.parse::<u64>()?;
        check(s.next().is_none(), "unexpected permit fields")?;
        check(
            monotonic()?
                .checked_sub(stamp)
                .is_some_and(|d| d < 3_000_000_000),
            "stale watchdog",
        )
    }
    fn authorize(&self, msg: &str, caller: u32) -> Result<(String, u64, u64)> {
        self.profile()?;
        check(caller == self.uid, "wrong caller")?;
        let p: Vec<_> = msg.split_whitespace().collect();
        check(
            p.len() == 6 && p[0].len() == 32 && p[0].bytes().all(|v| v.is_ascii_hexdigit()),
            "request",
        )?;
        let stamp = p[1].parse::<u64>()?;
        check(
            monotonic()?
                .checked_sub(stamp)
                .is_some_and(|d| d <= 5_000_000_000),
            "stale input",
        )?;
        check(
            p[2].parse::<u32>()? == self.pid
                && p[3].parse::<u64>()? == self.ticks
                && p[4] == self.resource,
            "scope",
        )?;
        let value = p[5].parse::<u64>()?;
        check(
            (self.min..=self.max).contains(&value),
            "outside configured bounds",
        )?;
        if self.resource == "memory" {
            // SAFETY: sysconf only reads the current page size.
            let page = unsafe { libc::sysconf(libc::_SC_PAGESIZE) };
            check(
                page > 0 && value % page as u64 == 0,
                "unaligned memory limit",
            )?;
        }
        self.healthy(p[0])?;
        self.identity()?;
        Ok((p[0].into(), stamp, value))
    }
}

fn record(dir: &Path, text: &str) -> Result<()> {
    let mut f = OpenOptions::new()
        .create(true)
        .append(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(dir.join("leases.log"))?;
    let meta = f.metadata()?;
    // SAFETY: geteuid has no arguments.
    check(
        meta.is_file() && meta.nlink() == 1 && meta.uid() == unsafe { libc::geteuid() },
        "expected a private regular journal",
    )?;
    writeln!(f, "{} {}", monotonic()?, text)?;
    f.sync_all()?;
    Ok(())
}

// The server is single threaded. Defer normal service termination until restoration.
// Uncatchable exits still leave the durable pending record for manual recovery.
struct LeaseMask(libc::sigset_t);
impl LeaseMask {
    fn enter() -> Result<Self> {
        // SAFETY: sigemptyset initializes the mask and pthread_sigmask fills old on success.
        unsafe {
            let mut mask = std::mem::zeroed();
            let mut old = std::mem::zeroed();
            libc::sigemptyset(&mut mask);
            for signal in [libc::SIGTERM, libc::SIGINT, libc::SIGHUP] {
                libc::sigaddset(&mut mask, signal);
            }
            check(
                libc::pthread_sigmask(libc::SIG_BLOCK, &mask, &mut old) == 0,
                "signal mask",
            )?;
            Ok(Self(old))
        }
    }
}
impl Drop for LeaseMask {
    fn drop(&mut self) {
        // SAFETY: the previous mask belongs to this thread and lives through the call.
        unsafe {
            libc::pthread_sigmask(libc::SIG_SETMASK, &self.0, std::ptr::null_mut());
        }
    }
}

// Only the explicitly enrolled, fixed-size RAM fixture spans the 4.5 s burst.
fn lease_duration(window: bool, target: &Target, prior: &str, value: u64) -> Result<Duration> {
    if !window {
        return Ok(Duration::from_secs(2));
    }
    check(
        target.resource == "memory"
            && target.min == 64 << 20
            && target.max == 160 << 20
            && value == target.max
            && prior == (64_u64 << 20).to_string(),
        "invalid RAM window profile",
    )?;
    Ok(Duration::from_secs(6))
}

fn pending_entry(t: &Target, run: &str, stamp: u64, prior: &str, value: u64) -> Result<String> {
    let entry = format!(
        "run={run} window={stamp} pid={} ticks={} ino={} {} device={} prior={} lease={}",
        t.pid, t.ticks, t.ino, t.resource, t.device, prior, value
    );
    // Recovery must never infer a prior enrollment from a reused PID or inode.
    let entry = format!(
        "{entry} boot={} policy={} devino={} min={} max={} healthdir={}",
        recovery::boot_id()?,
        t.uid,
        t.device_ino.unwrap_or(0),
        t.min,
        t.max,
        t.permit
            .parent()
            .ok_or("permit directory")?
            .metadata()?
            .ino()
    );
    Ok(entry)
}

fn lease(
    window: bool,
    t: &Target,
    dir: &Path,
    stream: &mut UnixStream,
    run: String,
    stamp: u64,
    value: u64,
) -> Result<()> {
    let _mask = LeaseMask::enter()?;
    let prior = t.value()?;
    let duration = lease_duration(window, t, &prior, value)?;
    let leased = value.to_string();
    check(prior != leased, "no change")?;
    let pending = dir.join("pending");
    let entry = pending_entry(t, &run, stamp, &prior, value)?;
    let mut journal = OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&pending)?;
    writeln!(journal, "{entry}")?;
    journal.sync_all()?;
    fs::File::open(dir)?.sync_all()?;
    record(dir, &format!("BEGIN {entry}"))?;
    // This gate precedes every lab write. The local proof survives a missing receipt.
    trace::action(&entry, "attempt", "begin")?;
    // A competing writer may independently select the requested value before
    // application. A failed preflight conveys no authority to restore it.
    let mut applied_control = false;
    let mut uncertain = false;
    let applied = (|| -> Result<()> {
        let file = t.control()?;
        check(t.value()? == prior, "concurrent change")?;
        t.healthy(&run)?;
        check(
            monotonic()?
                .checked_sub(stamp)
                .is_some_and(|d| d <= 5_000_000_000),
            "expired",
        )?;
        t.identity()?;
        check(t.value()? == prior, "control changed before write")?;
        if let Err(error) = t.write_control(file, &leased) {
            uncertain = true;
            return Err(error);
        }
        applied_control = true;
        t.identity()?;
        check(t.value()? == leased, "readback mismatch")?;
        record(dir, &format!("VERIFIED {entry}"))?;
        trace::action(&entry, "verified", "readback")?;
        stream.write_all(b"VERIFIED\n")?;
        let start = Instant::now();
        while start.elapsed() < duration {
            thread::sleep(Duration::from_millis(100));
            t.healthy(&run)?;
            t.identity()?;
            check(t.value()? == leased, "ownership changed")?;
        }
        Ok(())
    })();
    if uncertain {
        record(dir, &format!("UNCONFIRMED {entry}"))?;
        trace::action(&entry, "unconfirmed", "unknown")?;
        return applied;
    }
    if applied_control {
        // Repair the owned control first even if remote verification failed.
        if let Err(error) = t.restore(&prior, &leased) {
            record(dir, &format!("RESTORE_FAILED {entry}"))?;
            trace::action(&entry, "restore_failed", "pending")?;
            return Err(error);
        }
        record(
            dir,
            &format!("RESTORED {entry} completed={}", applied.is_ok()),
        )?;
        trace::action(
            &entry,
            "restored",
            if applied.is_ok() {
                "expired"
            } else {
                "fallback"
            },
        )?;
    } else {
        trace::action(&entry, "aborted", "no_write")?;
        record(dir, &format!("ABORTED {entry}"))?;
    }
    fs::remove_file(&pending)?;
    fs::File::open(dir)?.sync_all()?;
    applied
}

fn start() -> Result<()> {
    let a: Vec<_> = std::env::args().collect();
    if matches!(
        a.get(1).map(String::as_str),
        Some("--review" | "--reconcile")
    ) {
        return recovery::command(&a);
    }
    if a.get(1).is_some_and(|s| s == "--reviewed-lab") {
        let args = policy::arguments(&a)?;
        let (dir, t, uid) = enrollment(&args)?;
        return serve(&args, dir, t, uid);
    }
    check(
        a.len() == 12 && matches!(a[1].as_str(), "--lab" | "--lab-ram-window"),
        "usage: --lab PRIVATE_DIR PERMIT POLICY_UID GROUP PID START_TICKS RESOURCE MIN MAX DEVICE",
    )?;
    let (dir, t, uid) = enrollment(&a)?;
    serve(&a, dir, t, uid)
}

fn enrollment(a: &[String]) -> Result<(PathBuf, Target, u32)> {
    let dir = PathBuf::from(&a[2]);
    let group = PathBuf::from(&a[5]);
    check(
        group.starts_with("/sys/fs/cgroup")
            && group != Path::new("/sys/fs/cgroup")
            && group.canonicalize()? == group
            && group
                .file_name()
                .is_some_and(|x| x.to_string_lossy().starts_with("aios-lab-")),
        "only delegated aios-lab-* groups",
    )?;
    // SAFETY: these calls have no arguments or borrowed memory.
    let uid = unsafe { libc::geteuid() };
    let meta = fs::symlink_metadata(&dir)?;
    check(
        uid != 0 && meta.is_dir() && meta.uid() == uid && meta.mode() & 0o027 == 0,
        "require dedicated unprivileged owner and private state dir",
    )?;
    let mut t = Target {
        ino: group.metadata()?.ino(),
        group,
        pid: a[6].parse()?,
        ticks: a[7].parse()?,
        resource: a[8].clone(),
        min: a[9].parse()?,
        max: a[10].parse()?,
        device: a[11].clone(),
        device_ino: None,
        uid: a[4].parse()?,
        permit: a[3].clone().into(),
        reviewed: a[1] == "--reviewed-lab",
        proc: "/proc".into(),
    };
    t.profile()?;
    if t.resource == "io" {
        t.device_ino = Some(
            Path::new("/sys/dev/block")
                .join(&t.device)
                .metadata()?
                .ino(),
        );
    }
    t.identity()?;
    check(
        t.file()?.metadata()?.uid() == uid && t.uid != 0 && t.uid != uid,
        "require delegated file and distinct non-root policy UID",
    )?;
    Ok((dir, t, uid))
}

fn serve(a: &[String], dir: PathBuf, t: Target, uid: u32) -> Result<()> {
    let (_owner_lock, listener) = endpoint::bind(&dir, uid)?;
    let mut last = None;
    for socket in listener.incoming() {
        let mut stream = socket?;
        stream.set_read_timeout(Some(Duration::from_millis(300)))?;
        stream.set_write_timeout(Some(Duration::from_millis(300)))?;
        let credential = peer(&stream);
        let source = credential.as_ref().ok().copied();
        let authenticated = source == Some(t.uid);
        let mut authorized = false;
        let result = (|| -> Result<()> {
            let uid = credential?;
            check(uid == t.uid, "unauthorized peer")?;
            if let Some(prev) = last {
                check(
                    Instant::now().duration_since(prev) >= Duration::from_secs(10),
                    "cooldown",
                )?
            }
            let mut text = String::new();
            Read::by_ref(&mut stream)
                .take(257)
                .read_to_string(&mut text)?;
            check(text.len() <= 256, "request too long")?;
            let (run, stamp, value) = t.authorize(&text, uid)?;
            authorized = true;
            last = Some(Instant::now());
            lease(
                a[1] == "--lab-ram-window",
                &t,
                &dir,
                &mut stream,
                run,
                stamp,
                value,
            )
        })();
        if let Err(err) = result {
            record(
                &dir,
                &format!("DENIED peer={:?} reason={err}", peer(&stream)),
            )?;
            if !authorized {
                let reason = if authenticated {
                    "invalid_request"
                } else {
                    "peer_denied"
                };
                trace::denied(reason, source.unwrap_or(u32::MAX))?;
            }
            let _ = stream.write_all(b"DENIED\n");
            check(
                !dir.join("pending").try_exists()?,
                "unresolved lease; stopping",
            )?;
        }
    }
    Ok(())
}

fn main() -> Result<()> {
    start()
}

#[cfg(test)]
mod tests;
