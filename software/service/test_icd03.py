"""The state-machine model against ICD-03 (motion commands and errors), read from the ICD's own text (T-0092).

Before this file nothing in the service read ICD-03, so a command renamed there would not turn `service` red
(finding T-0096). The model talks to the firmware through the twin, whose methods are ICD-03's commands in lower
case (`simulation/twin/test_icd.py` holds the twin to the same document). Here: every twin method the model calls
is either an ICD-03 command or one of the few signals that do not come through the firmware, each with its source
named; and every error name the model or its tests mention is one ICD-03 section 3 lists.
"""
import re
from pathlib import Path

import pickplace

ROOT = Path(__file__).resolve().parents[2]
ICD03 = (ROOT / "docs" / "interfaces" / "ICD-03-motion.md").read_text()
MODEL = Path(pickplace.__file__).read_text()
TESTS = (Path(__file__).parent / "test_pickplace.py").read_text()

# What the model reads that is not a firmware command, and where the real service gets it.
SIGNALS = {
    "vacuum_ok": "ICD-02 section 3: the vacuum sensor on the Pi's I2C bus, not through the firmware (ICD-03 section 2)",
    "tray_seated": "ICD-02: a seated switch per front tray, read by the Pi (ADR-0015 addendum 2)",
    "visible_printing": "ICD-06: the camera's identification of the card over the station",
    "homed": "ICD-03 section 2: `toolhead.homed_axes`",
    "pockets": "ICD-01 section 3: which pocket is which (the model reads roles only)",
}


def section(heading: str) -> str:
    match = re.search(rf"^### {re.escape(heading)}.*?\n(.*?)(?=^### |^## |\Z)", ICD03, re.S | re.M)
    assert match, f"ICD-03 has no section {heading!r}"
    return match.group(1)


def names(text: str) -> set[str]:
    return set(re.findall(r"^\| `([A-Z_0-9]+)` \|", text, re.M))


def calls(source: str) -> set[str]:
    """Twin attributes the model uses: `self.twin.x`, `t.x` (t is always the twin in pickplace.py)."""
    return set(re.findall(r"\b(?:self\.twin|t)\.([a-z_]+)", source))


def test_every_firmware_command_the_model_sends_is_in_icd03_section_1():
    commands = names(section("1. Commands"))
    assert {"GOTO_POCKET", "GOTO_STATION", "TOUCH", "GRIP", "RELEASE", "LIFT", "LIGHTS", "HOME"} <= commands
    used = calls(MODEL)
    sent = used - set(SIGNALS)
    assert sent, "found no commands: the pattern no longer matches pickplace.py"
    assert {c.upper() for c in sent} <= commands, f"not ICD-03 commands: {sorted(c for c in sent if c.upper() not in commands)}"
    assert {"goto_station", "lights"} <= sent                     # the enclosed machine's two (T-0092)


def test_every_signal_the_model_reads_has_a_named_source():
    assert calls(MODEL) - {c.lower() for c in names(section("1. Commands"))} <= set(SIGNALS)


def test_every_error_name_the_model_or_its_tests_use_is_in_icd03_section_3():
    listed = names(section("3. Errors"))
    assert {"E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET"} <= listed
    used = set(re.findall(r"\bE_[A-Z_]+\b", MODEL + TESTS))
    assert used <= listed, f"not in ICD-03 section 3: {sorted(used - listed)}"
    # The model itself matches no error text: it tells a refusal from a shutdown by `homed` and the vacuum,
    # as ICD-03 section 3 says ("by the firmware state, not by text"). If that changes, the names above still hold it.
    assert not re.findall(r"\bE_[A-Z_]+\b", MODEL)
