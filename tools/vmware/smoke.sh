#!/bin/sh
set -eu
cd /opt/aios
if grep -qw 'aios.operators' /proc/cmdline; then
    exec python3 -u -B operators.py
fi
if grep -qw 'aios.policy' /proc/cmdline; then
    exec python3 -u -B policy.py
fi
if grep -qw 'aios.persistence' /proc/cmdline; then
    exec python3 -u -B persistence.py
fi
echo AIOS_LAB_BEGIN
if grep -qw 'aios.study' /proc/cmdline; then
    echo AIOS_SUITE closeout-v3
else
    echo AIOS_SUITE lifecycle-v5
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
