"""The card data and the guide pages the firmware install puts on the Pi, as the service reads them (ICD-06 section 5,
"What the service must do"; T-0324).

Both live under `~/card-catalog/`: the recognition index in `index/` (`index.npz` and its manifest `index.json`) and the
guide pages in `guide/`. `release/firmware/install.sh` puts them there and replaces each folder whole. Here:

- `settle()`: finish or undo a swap that was cut off, as the install's `finish_swap()` does. The names are the install's,
  so either program can finish what the other left. `test_card_data.py` runs both on the same leftovers.
- `CardData.load()`: settle, check the pair, and return the `recog.Index`, or None. **It never raises**: a Pi without
  card data still starts, brings cards out and says what is missing (`status()`, ICD-04 `CardData`). `Station` takes the
  result; with None the machine refuses every cycle that reads a card (`Stop("no_card_data")`).
- `CardData.tag`: ICD-04 `version.index`, worked out from the manifest at each `load()`, because a re-run of the install
  may have changed the pair.
- `Guide.page()`: the file behind the help link, or a `GuideError` whose code and message the route answers with. The
  route itself comes with the HTTP server, which does not exist yet.

Nothing here reaches the network: fetching is the install's, or "Check for an update" (ICD-06, not built).
"""
from __future__ import annotations

import hashlib
import json
import logging
import mimetypes
import re
import shutil
from pathlib import Path

HOME = Path("~/card-catalog")                    # ICD-06 section 5, "Folders on the Pi"
# (format, hash_version) pairs this software reads: `recog.Index.load`'s one JSON string of records, and `recog.hash_card`
# as it is. A new pair is added with the code that reads it; `test_card_data.py` holds the installed pin to this.
READS = {(1, 1)}
WHY = ("none", "unreadable", "mismatched", "format")     # ICD-04 `CardData.why`; the words of the install's index_about()

log = logging.getLogger(__name__)


def settle(root: Path, name: str) -> str | None:
    """Settle a swap of `root/name` that was cut off; afterwards only `root/name` is left of the four names, or none of
    them. Returns what was done, for the log, or None. The order of the steps is `finish_swap()`'s, so a cut in here
    leaves one of the same states again."""
    current, new, old, ready = (root / n for n in (name, f".{name}.new", f".{name}.old", f".{name}.ready"))
    said = None
    if ready.is_file():                                          # `new` was complete: finish the swap
        if new.is_dir():
            if current.is_dir():
                shutil.rmtree(old, ignore_errors=True)
                current.rename(old)
            new.rename(current)
        said = f"finished the swap into {current} that an earlier run did not complete"
    ready.unlink(missing_ok=True)
    if new.is_dir():                                             # never marked complete: half made
        shutil.rmtree(new)
    else:
        new.unlink(missing_ok=True)
    if old.is_dir():
        if current.is_dir():
            shutil.rmtree(old)
        else:
            old.rename(current)
            said = f"put {current} back from {old}, where an earlier run left it"
    return said


def _settle_and_log(root: Path, name: str) -> None:
    """`settle`, for a start that must not fail: a folder that cannot be renamed is logged, and what is there is read."""
    try:
        said = settle(root, name)
    except OSError as err:
        log.error("%s: a swap that was cut off could not be settled: %s", name, err)
    else:
        if said:
            log.warning("%s: %s", name, said)


def release_tag(bulk_file) -> str:
    """The index release a manifest belongs to, by the publish job's own rule (`vision-index.yml`): the first eight
    digits of the date in `bulk_file`. "" when it holds no such date."""
    m = re.search(r"-(\d{8})\d{6}\.", str(bulk_file or ""))
    return f"index-{m[1]}" if m else ""


class CardData:
    """The index in use. `load()` at service start, and again whenever the pair may have been replaced."""

    def __init__(self, root: Path | str = HOME):
        self.root = Path(root).expanduser()
        self.index, self.why, self.tag, self.printings = None, "none", "", None

    def load(self):
        """The `recog.Index` of the installed pair, or None with `why`: `none` (neither file is there), `unreadable`
        (one is missing or damaged), `mismatched` (the manifest is of another `index.npz`), `format` (a format or hash
        version this software does not read)."""
        self.index, self.why, self.tag, self.printings = None, None, "", None
        _settle_and_log(self.root, "index")
        npz, manifest = self.root / "index" / "index.npz", self.root / "index" / "index.json"
        try:
            if not (npz.is_file() or manifest.is_file()):
                self.why = "none"
            else:
                self._read(npz, manifest)
        except Exception as err:  # noqa: BLE001  whatever is wrong with the files, the service starts (ICD-06 section 5)
            log.error("card data: %s cannot be read: %s: %s", npz.parent, type(err).__name__, err)
            self.why = "unreadable"
        if self.why:
            log.warning("no card data (%s): cards can be brought out, none can be read", self.why)
        return self.index

    def _read(self, npz: Path, manifest: Path) -> None:
        about = json.loads(manifest.read_text(encoding="utf-8"))
        with open(npz, "rb") as f:                               # one open file: what is checked is what is loaded
            if about["sha256"] != hashlib.file_digest(f, "sha256").hexdigest():
                self.why = "mismatched"
                return
            if (about.get("format"), about.get("hash_version")) not in READS:
                self.why = "format"
                return
            f.seek(0)
            from station import _recog  # noqa: PLC0415          numpy and OpenCV, only once there is an index to load
            index = _recog().Index.load(f)
        self.index, self.tag, self.printings = index, release_tag(about.get("bulk_file")), about.get("printings")

    def status(self) -> dict:
        """ICD-04 `CardData`. `version.index` is `tag`."""
        if self.index is None:
            return {"loaded": False, "why": self.why}
        out = {"loaded": True}
        if self.tag:
            d = self.tag.removeprefix("index-")
            out["date"] = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        if isinstance(self.printings, int):
            out["printings"] = self.printings
        return out


class GuideError(LookupError):
    """No page to answer with. `code` is ICD-04's (both are 404), the text is for a person."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class Guide:
    """The guide pages, read from the folder at every request, so an install that replaces them needs no restart."""

    def __init__(self, root: Path | str = HOME):
        self.root = Path(root).expanduser()
        _settle_and_log(self.root, "guide")

    def page(self, path: str = "") -> tuple[Path, str]:
        """The file for `GET /guide/{path}` (`path` already percent-decoded; "" is the first page) and its media type."""
        folder = self.root / "guide"
        if not (folder / "index.html").is_file():
            raise GuideError("guide_not_installed", "The guide pages are not installed on this machine. Run the install "
                                                    "again with the network connected.")
        missing = GuideError("not_found", "There is no such page in the guide.")
        try:
            base = folder.resolve()
            file = (base / (path or "index.html")).resolve()     # follows "..", links and absolute paths, then:
            inside = file.relative_to(base)
            if any(part.startswith(".") for part in inside.parts) or not file.is_file():   # `.release` is the install's
                raise missing
        except (ValueError, OSError):                            # outside the folder, or not a name a file can have
            raise missing from None
        return file, mimetypes.guess_type(file.name)[0] or "application/octet-stream"
