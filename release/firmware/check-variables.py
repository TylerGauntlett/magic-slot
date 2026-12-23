#!/usr/bin/env python3
"""Move a damaged Klipper variables file aside before Klipper starts (T-0348; ICD-03 section 3 c).

    check-variables.py FILE

Klipper writes the saved calibration in place, so power lost during a calibration can leave the file cut short, and
Klipper then refuses to start for as long as the file is there. install.sh puts this script on the Pi, and klipper.service
runs it before every new Klipper process (ExecStartPre). A file Klipper would refuse is renamed to FILE.damaged, or to
FILE.damaged-2, -3 and so on when that name is taken: nothing is ever overwritten or deleted. Klipper then makes an empty
file, and the service sends its own record of the calibration again before the machine moves over a pocket.

A file Klipper would accept is only read. A missing one is left missing. What is printed goes to klipper.service's
journal. The exit status is 0, or 1 when a damaged file could not be moved; the unit ignores it, so this script can never
keep Klipper from starting.
"""
import ast
import configparser
import os
import sys


def refusal(path):
    """Why Klipper would refuse the file, or None if it would start on it.

    The two steps of loadVariables in klippy/extras/save_variables.py, with its calls, its order and its catch-all: the
    file as an ini file, then every value as a Python literal. Like Klipper's, `read` passes over a file that is missing
    or cannot be opened. test-check-variables.py holds this to the installed Klipper.
    """
    varfile = configparser.ConfigParser()
    try:
        varfile.read(path)
        if varfile.has_section("Variables"):
            for _name, val in varfile.items("Variables"):
                ast.literal_eval(val)
    except Exception as e:
        return " ".join(f"{type(e).__name__}: {e}".split())[:200]
    return None


def free_name(path):
    """FILE.damaged, or the first FILE.damaged-<n> that does not exist."""
    name, n = f"{path}.damaged", 1
    while os.path.lexists(name):
        n += 1
        name = f"{path}.damaged-{n}"
    return name


def main(path):
    why = refusal(path)
    if why is None:
        return 0
    aside = free_name(path)
    try:
        os.rename(path, aside)
    except OSError as e:
        print(f"check-variables: {path} is damaged ({why}) and could not be moved aside: {e}. Klipper will not start on it.")
        return 1
    print(f"check-variables: {path} was damaged ({why}). Moved to {aside}. Klipper starts with no calibration stored, "
          "and the service sends its record again.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: check-variables.py FILE")
    sys.exit(main(sys.argv[1]))
