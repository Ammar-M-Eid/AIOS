//! Restart only a stopped fixture whose private directory is exclusively owned.
use super::{check, Result};
use std::fs::{self, File, Permissions};
use std::io::ErrorKind;
use std::os::fd::AsRawFd;
use std::os::unix::fs::{FileTypeExt, MetadataExt, PermissionsExt};
use std::os::unix::net::{UnixListener, UnixStream};
use std::path::Path;

/// Hold the directory lock for the lifetime of the enrollment. An existing
/// socket may belong to a previous binary that predates the directory lock.
pub fn lock(dir: &Path, uid: u32) -> Result<File> {
    let state = File::open(dir)?;
    let owner = state.metadata()?;
    check(
        owner.is_dir() && owner.uid() == uid && owner.mode() & 0o027 == 0,
        "state directory ownership changed",
    )?;
    // SAFETY: state owns this file descriptor until the returned guard drops.
    if unsafe { libc::flock(state.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } != 0 {
        return Err(std::io::Error::last_os_error().into());
    }
    Ok(state)
}

pub fn bind(dir: &Path, uid: u32) -> Result<(File, UnixListener)> {
    let state = lock(dir, uid)?;
    match fs::symlink_metadata(dir.join("retired")) {
        Ok(_) => return Err("retired enrollment requires a new private directory".into()),
        Err(e) if e.kind() == ErrorKind::NotFound => {}
        Err(e) => return Err(e.into()),
    }
    match fs::symlink_metadata(dir.join("pending")) {
        Ok(_) => return Err("unresolved lease requires operator review".into()),
        Err(e) if e.kind() == ErrorKind::NotFound => {}
        Err(e) => return Err(e.into()),
    }
    let path = dir.join("actuator.sock");
    match fs::symlink_metadata(&path) {
        Ok(meta) => {
            check(
                meta.file_type().is_socket() && meta.uid() == uid && meta.nlink() == 1,
                "unexpected socket owner, object or link count",
            )?;
            match UnixStream::connect(&path) {
                Ok(_) => return Err("live actor still listening".into()),
                Err(e) if e.kind() == ErrorKind::ConnectionRefused => {}
                Err(e) => return Err(e.into()),
            }
            let current = fs::symlink_metadata(&path)?;
            check(
                current.dev() == meta.dev() && current.ino() == meta.ino() && current.uid() == uid,
                "socket changed during inspection",
            )?;
            fs::remove_file(&path)?;
        }
        Err(e) if e.kind() == ErrorKind::NotFound => {}
        Err(e) => return Err(e.into()),
    }
    let listener = UnixListener::bind(&path)?;
    fs::set_permissions(path, Permissions::from_mode(0o660))?;
    Ok((state, listener))
}
