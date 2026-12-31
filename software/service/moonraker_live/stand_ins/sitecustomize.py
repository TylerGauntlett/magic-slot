"""Loaded by Python before a bench script (T-0546, `pick_rig.py`): `/dev/i2c-1` answers as the vacuum sensor at address 0x18 would. BENCH_WORLD
names a file with the line's pressure (`kpa`) and the pins that are pulled low (`low`)."""
import fcntl
import json
import os

_open, _read, _write, _ioctl = os.open, os.read, os.write, fcntl.ioctl
BUS = 1_000_000                     # a file number nobody has
_told = {"address": None, "asked": False}


def world() -> dict:
    with open(os.environ["BENCH_WORLD"]) as f:
        return json.load(f)


def _at_sensor(fd) -> bool:
    if fd != BUS:
        return False
    if _told["address"] != 0x18:
        raise OSError(121, "Remote I/O error")
    return True


def open_(path, *a, **k):
    return BUS if path == "/dev/i2c-1" else _open(path, *a, **k)


def ioctl(fd, request, arg=0, *a):
    if fd != BUS:
        return _ioctl(fd, request, arg, *a)
    assert request == 0x0703, hex(request)
    _told["address"] = arg
    return 0


def write(fd, data):
    if not _at_sensor(fd):
        return _write(fd, data)
    _told["asked"] = bytes(data) == b"\xaa\x00\x00"
    return len(data)


def read(fd, n):
    if not _at_sensor(fd):
        return _read(fd, n)
    # 10 % to 90 % of 2^24 for 0 to 25 psi. Never asked for a measurement: powered, and nothing measured.
    counts = round(1677722 + world()["kpa"] / (25 * 6.894757) * (15099494 - 1677722)) if _told["asked"] else 0
    return (bytes([0x40]) + counts.to_bytes(3, "big"))[:n]


os.open, os.read, os.write, fcntl.ioctl = open_, read, write, ioctl
