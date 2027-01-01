//! Audit-only transport. No control paths or restore instructions in receipts.
use super::{check, peer, Result};
use std::io::{self, Read, Write};
use std::os::fd::FromRawFd;
use std::os::unix::fs::MetadataExt;
use std::os::unix::net::UnixStream;
use std::path::Path;
use std::time::Duration;

const SOCKET: &str = "/run/aios-submit/audit.sock";

fn receipt(data: &str) -> Result<()> {
    match std::env::var_os("AIOS_LAB_AUDIT") {
        None => return Ok(()),
        Some(v) => check(v == "required", "unknown audit profile")?,
    }
    // std does not provide a sequenced-packet constructor. Use its owned
    // stream for one send/receive pair, preserving message boundaries.
    // SAFETY: socket returns a fresh descriptor or -1.
    let fd = unsafe {
        libc::socket(
            libc::AF_UNIX,
            libc::SOCK_SEQPACKET | libc::SOCK_CLOEXEC | libc::SOCK_NONBLOCK,
            0,
        )
    };
    if fd < 0 {
        return Err(io::Error::last_os_error().into());
    }
    // SAFETY: fd is owned by this function and is transferred exactly once.
    let mut socket = unsafe { UnixStream::from_raw_fd(fd) };
    // SAFETY: all bytes are initialized. sun_path is a fixed size C array.
    let mut addr: libc::sockaddr_un = unsafe { std::mem::zeroed() };
    addr.sun_family = libc::AF_UNIX as _;
    check(SOCKET.len() < addr.sun_path.len(), "endpoint length")?;
    for (slot, b) in addr.sun_path.iter_mut().zip(SOCKET.bytes()) {
        *slot = b as _;
    }
    // SAFETY: addr is a live zero-terminated sockaddr_un for the duration of connect.
    if unsafe {
        libc::connect(
            fd,
            (&addr as *const libc::sockaddr_un).cast(),
            std::mem::size_of_val(&addr) as _,
        )
    } != 0
    {
        return Err(io::Error::last_os_error().into());
    }
    let owner = Path::new(SOCKET)
        .parent()
        .ok_or("socket directory")?
        .symlink_metadata()?;
    check(
        owner.is_dir()
            && owner.uid() != 0
            && owner.mode() & 0o022 == 0
            && peer(&socket)? == owner.uid(),
        "untrusted receipt peer",
    )?;
    socket.set_nonblocking(false)?;
    let limit = Some(Duration::from_millis(450));
    socket.set_read_timeout(limit)?;
    socket.set_write_timeout(limit)?;
    check(socket.write(data.as_bytes())? == data.len(), "short report")?;
    let mut buffer = [0; 64];
    let n = socket.read(&mut buffer)?;
    let reply = std::str::from_utf8(&buffer[..n])?;
    let seq = reply
        .strip_prefix("{\"ok\":")
        .and_then(|s| s.strip_suffix('}'))
        .and_then(|s| s.parse::<u64>().ok())
        .ok_or("missing audit receipt")?;
    check(seq > 0, "invalid audit receipt")
}

pub fn denied(stage: &str, caller: u32) -> Result<()> {
    receipt(&format!("action-v2 {stage} {caller} - - - - - -"))
}

pub fn action(row: &str, stage: &str, result: &str) -> Result<()> {
    report(row, stage, result, "-", None)
}

pub fn report(
    row: &str,
    stage: &str,
    result: &str,
    case: &str,
    by: Option<[u32; 2]>,
) -> Result<()> {
    if std::env::var_os("AIOS_LAB_AUDIT").is_none() {
        return Ok(());
    }
    let field = |prefix: &str| {
        row.split_whitespace()
            .find_map(|s| s.strip_prefix(prefix))
            .ok_or("missing context")
    };
    let (a, b) = match by {
        Some([a, b]) => (a.to_string(), b.to_string()),
        None => ("-".into(), "-".into()),
    };
    // Values come from the canonical, actor-owned pending entry. Never
    // publish an unvalidated client packet or accept a user-supplied ID.
    let resource = row.split_whitespace().nth(5).ok_or("missing resource")?;
    receipt(&format!(
        "action-v2 {stage} {} {} {} {result} {case} {a} {b} {} {} {resource} {} {}",
        field("policy=")?,
        field("run=")?,
        field("window=")?,
        field("pid=")?,
        field("ticks=")?,
        field("lease=")?,
        field("prior=")?,
    ))
}
