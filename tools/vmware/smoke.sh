#!/bin/sh
set -eu
cd /opt/aios
echo AIOS_LAB_BEGIN
if grep -qw 'aios.study' /proc/cmdline; then
    echo AIOS_SUITE closeout-v1
else
    echo AIOS_SUITE lifecycle-v2
fi
grep '^VERSION_ID=' /etc/os-release
uname -sr
python3 -V
if ! grep -qw 'aios.study' /proc/cmdline; then
    python3 -u -B lifecycle.py
fi
python3 -u -B controls.py
runuser -u nobody -- python3 -B -m unittest discover -s tests -v
runuser -u nobody -- ./rust-tests --test-threads=1
echo AIOS_LAB_PASS
