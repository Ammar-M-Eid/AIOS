#!/bin/sh
set -eu
cd /opt/aios
echo AIOS_LAB_BEGIN
echo AIOS_SUITE closeout-v1
grep '^VERSION_ID=' /etc/os-release
uname -sr
python3 -V
python3 -u -B controls.py
runuser -u nobody -- python3 -B -m unittest discover -s tests -v
runuser -u nobody -- ./rust-tests --test-threads=1
echo AIOS_LAB_PASS
