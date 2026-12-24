#!/usr/bin/env python3
"""Hold check-variables.py to the installed Klipper's own reading of the variables file (T-0348).

    ~/klippy-env/bin/python test-check-variables.py KLIPPER_DIR

Run by test-install.sh (section 4b, workflow fw-pi-install) with the Python that runs Klipper. Two checks:
  1. Klipper's loadVariables is the text this was written against (LOAD_SHA256). An upgrade that changes a letter of it
     fails here: read the new one, bring `refusal` in check-variables.py into line, then put the new hash in.
  2. Klipper's own loadVariables, called from the installed file, and `refusal` agree on every file below: a saved
     calibration cut at every byte, the same with the rest zero bytes, and files damaged in other ways.
"""
import hashlib
import importlib.util
import inspect
import logging
import os
import sys
import tempfile

LOAD_SHA256 = "921225fd672e7df6d79e1a4f50ee0b0cff9267baac3d4c80847b471a6337f044"
GOOD = b"[Variables]\nl0_dz = -1.25\nl1_dz = 0.3\np14_dx = 0.35\np14_dy = -0.25\n\n"
OTHERS = {  # name: (bytes, Klipper refuses it)
    "a value that is a call": (b"[Variables]\na = open('x')\n", True),
    "a value that is a name": (b"[Variables]\na = nan\n", True),
    "a percent sign": (b"[Variables]\na = '50%'\n", True),
    "a name with no value": (b"[Variables]\na\n", True),
    "the same name twice": (b"[Variables]\na = 1\na = 2\n", True),
    "the section twice": (b"[Variables]\na = 1\n[Variables]\nb = 2\n", True),
    "bytes that are not UTF-8": (b"[Variables]\na = 1\n\xff\xfe\x80\n", True),
    "zero bytes after a whole file": (GOOD + bytes(64), True),
    "text, a list and None": (b"[Variables]\na = 'x'\nb = [1, 2]\nc = None\n", False),
    "a colon for the equals sign": (b"[Variables]\na: 1\n", False),
    "another section only": (b"[Other]\na = (\n", False),
    "a comment only": (b"# nothing\n", False),
}


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Refused(Exception):
    pass


class Printer:
    command_error = Refused


class Executor:
    @staticmethod
    def submit(fn, *args):
        return fn(*args)


def main(klipper):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(klipper, "klippy", "extras", "save_variables.py")
    sys.dont_write_bytecode = True  # nothing is added to the installed tree
    logging.disable(logging.CRITICAL)  # Klipper logs a traceback for each refusal
    theirs = module("save_variables", source)
    ours = module("check_variables", os.path.join(here, "check-variables.py"))
    bad = 0

    text = inspect.getsource(theirs.SaveVariables.loadVariables)
    got = hashlib.sha256(text.encode()).hexdigest()
    if got == LOAD_SHA256:
        print("ok: Klipper's loadVariables is the text check-variables.py was written against")
    else:
        bad += 1
        print(f"FAIL: Klipper's loadVariables has changed (sha256 {got}); hold check-variables.py against it:\n{text}")

    def klipper_refuses(path):
        k = object.__new__(theirs.SaveVariables)
        k.printer, k.executor, k.filename, k.allVariables = Printer(), Executor(), path, {}
        try:
            k.loadVariables()
        except Refused:
            return True
        return False

    cases = [(f"cut after {n} bytes", GOOD[:n], None) for n in range(len(GOOD) + 1)]
    cases += [(f"zero bytes from byte {n}", GOOD[:n] + bytes(len(GOOD) - n), None) for n in range(len(GOOD))]
    cases += [(name, data, want) for name, (data, want) in OTHERS.items()]
    refused = 0
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "variables.cfg")
        for name, data, want in [("no file", None, False)] + cases:
            if data is not None:
                with open(path, "wb") as f:
                    f.write(data)
            k, o = klipper_refuses(path), ours.refusal(path) is not None
            refused += k
            if k != o or (want is not None and k != want):
                bad += 1
                print(f"FAIL: {name}: Klipper refuses {k}, check-variables.py {o}" + ("" if want is None else f", expected {want}"))
    n = len(cases) + 1
    # Both answers must occur often, or an executor that swallowed everything would pass for agreement.
    if 20 < refused < n - 20:
        if not bad:
            print(f"ok: {n} files, Klipper refuses {refused} of them and check-variables.py the same ones")
    else:
        bad += 1
        print(f"FAIL: Klipper refuses {refused} of {n} files: this test no longer asks Klipper what it means to")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
