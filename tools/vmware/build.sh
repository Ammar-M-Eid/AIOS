#!/bin/sh
# Run on Linux or Ubuntu WSL from the project root with the verified Ubuntu desktop ISO.
set -eu
[ "$#" -le 14 ] || exit 2
case "${3:-}" in
    --study|--operators|--persistence|"") ;;
    *) echo "optional third argument must be --study, --operators or --persistence" >&2; exit 2 ;;
esac
if [ "${4:-}" ] && { [ "$3" != "--study" ] || [ "$4" != "--reclaim" ]; }; then
    exit 2
fi
if [ "${5:-}" ] && { [ "${4:-}" != "--reclaim" ] || [ "$5" != "--ram-window" ]; }; then
    exit 2
fi
if [ "${6:-}" ] && { [ "${5:-}" != "--ram-window" ] || [ "$6" != "--peer-lane" ]; }; then
    exit 2
fi
if [ "${7:-}" ] && { [ "${6:-}" != "--peer-lane" ] || [ "$7" != "--reserve-peer" ]; }; then
    exit 2
fi
if [ "${8:-}" ] && { [ "${7:-}" != "--reserve-peer" ] || [ "$8" != "--deadlines" ]; }; then
    exit 2
fi
if [ "${9:-}" ] && { [ "${8:-}" != "--deadlines" ] || [ "$9" != "--tail" ]; }; then
    exit 2
fi
if [ "${10:-}" ] && { [ "${9:-}" != "--tail" ] || [ "${10}" != "--direct-peer" ]; }; then
    exit 2
fi
if [ "${11:-}" ] && { [ "${10:-}" != "--direct-peer" ] || [ "${11}" != "--split-checks" ]; }; then
    exit 2
fi
if [ "${12:-}" ] && { [ "${11:-}" != "--split-checks" ] || [ "${12}" != "--startup" ]; }; then
    exit 2
fi
if [ "${13:-}" ] && { [ "${12:-}" != "--startup" ] || [ "${13}" != "--tiled" ]; }; then
    exit 2
fi
if [ "${14:-}" ]; then
    [ "${13:-}" = "--tiled" ] || exit 2
    case "${14}" in --paced=B|--paced=R|--paced=T) ;; *) exit 2 ;; esac
fi
iso="${1:?give the path to ubuntu-26.10-desktop-amd64.iso}"
dest="${2:?give a new launcher.iso output path}"
test ! -e "$dest"
digest=19efc38dde60055b192526bfbba075ac1da23992f1b006ddd41cbd30db0d9b0c
printf '%s  %s\n' "$digest" "$iso" | sha256sum -c -
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
xorriso -osirrox on -indev "$iso" -extract /boot/grub "$stage/grub" -extract /casper/initrd "$stage/initrd" -extract /casper/vmlinuz "$stage/vmlinuz"
cargo build --release --locked
install -m 755 target/release/deadlock gp1_demo/deadlock
cargo test --locked --manifest-path actuator/Cargo.toml --message-format=json > "$stage/tests"
cargo build --release --locked --manifest-path actuator/Cargo.toml --message-format=json > "$stage/build"
binary(){
    python3 -c 'import json,sys
items=[json.loads(line) for line in sys.stdin if line.startswith("{")]
print(next(i["executable"] for i in items if i.get("executable") and i.get("target",{}).get("name")=="aios-actuator"))' < "$1"
}
python3 -B tools/vmware/build_helper.py "$stage" "$dest" "$(binary "$stage/tests")" "$(binary "$stage/build")" ${3:+"$3"} ${4:+"$4"} ${5:+"$5"} ${6:+"$6"} ${7:+"$7"} ${8:+"$8"} ${9:+"$9"} ${10:+"${10}"} ${11:+"${11}"} ${12:+"${12}"} ${13:+"${13}"} ${14:+"${14}"}
