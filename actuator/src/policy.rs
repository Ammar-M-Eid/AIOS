//! One reviewed offline CPU fixture. Only the process identity is boot-local.
use super::{check, Result};
use std::fs::{self, OpenOptions};
use std::io::Read;
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::path::Path;

const ROOT: &str = "/run/aios-persistent";
const PROFILE: &[u8] = b"gp1-v1 aios-lab-policy uid=61001 cpu 90 160\n";

fn validate(root: &Path) -> Result<()> {
    let dir = fs::symlink_metadata(root)?;
    check(
        dir.is_dir() && dir.uid() == 0 && dir.mode() & 0o022 == 0,
        "unsafe policy directory",
    )?;
    let file = OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(root.join("policy"))?;
    let m = file.metadata()?;
    check(
        m.is_file()
            && m.uid() == 0
            && m.mode() & 0o7777 == 0o644
            && m.nlink() == 1
            && m.len() == PROFILE.len() as u64,
        "unsafe policy file",
    )?;
    let mut data = Vec::new();
    file.take(PROFILE.len() as u64 + 1).read_to_end(&mut data)?;
    check(data == PROFILE, "unreviewed profile")
}

pub fn approved() -> Result<()> {
    validate(Path::new(ROOT))
}

pub fn arguments(args: &[String]) -> Result<Vec<String>> {
    check(args.len() == 4, "usage: --reviewed-lab PID START_TICKS")?;
    approved()?;
    // SAFETY: these calls take no arguments.
    check(
        unsafe { (libc::geteuid(), libc::getegid()) } == (61002, 61003),
        "wrong actor role",
    )?;
    Ok(vec![
        args[0].clone(),
        "--reviewed-lab".into(),
        format!("{ROOT}/actor"),
        "/run/aios-validation/policy-health/permit".into(),
        "61001".into(),
        "/sys/fs/cgroup/system.slice/aios-smoke.service/aios-lab-policy".into(),
        args[2].clone(),
        args[3].clone(),
        "cpu".into(),
        "90".into(),
        "160".into(),
        "-".into(),
    ])
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn exact_profile_only() {
        let dir = std::env::temp_dir().join(format!("gp1-profile-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let path = dir.join("policy");
        fs::write(&path, PROFILE).unwrap();
        if fs::metadata(&dir).unwrap().uid() == 0 {
            use std::os::unix::fs::PermissionsExt;
            fs::set_permissions(&path, fs::Permissions::from_mode(0o644)).unwrap();
            validate(&dir).unwrap();
            fs::write(&path, b"gp1-v1 aios-lab-policy uid=61002 cpu 90 160\n").unwrap();
            assert!(validate(&dir).is_err());
        } else {
            assert!(validate(&dir).is_err());
        }
        fs::remove_file(path).unwrap();
        fs::remove_dir(dir).unwrap();
    }
}
