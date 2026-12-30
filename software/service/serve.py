"""The service's program (T-0341). One command:

    python3 software/service/serve.py --hardware twin --stand-in-cards      # the simulated machine, in a new temporary folder
    curl http://127.0.0.1:8080/api/v1/status

It starts, in this order: the catalog database, the card data (`card_data.CardData`), the camera's station
(`station.Station`), the machine (`pickplace.Machine`) and the guide pages (`card_data.Guide`); then it listens. The
machine's start-up moves (it homes and counts the wall: up to 80 s of counting alone, STATE_MACHINE.md section 4), so the
server listens as soon as the machine exists and answers `starting` until it is done. When the Pi is switched on Moonraker starts
at the same time, so before the first move the machine waits, still `starting`, until Moonraker answers, at most FIRMWARE_WAIT_S
(T-0354). `release/software/install.sh` puts this program on a Pi, with its systemd unit.

`--hardware pi` starts without a camera, a sensor or Moonraker, and says what does not answer. Nothing is downloaded, at start
or later. Everything the service keeps is in one folder (`--folder`, on a Pi `~/card-catalog`).

Exit status: 0 stopped as asked, 1 the start failed or the machine's thread died, 2 it cannot run here as asked.
"""
from __future__ import annotations

import argparse
import fcntl
import logging
import os
import queue
import signal
import socket
import sys
import tempfile
import threading
import time
from concurrent.futures import Future
from pathlib import Path

import uvicorn

import api
import attention
import card_data
import catalog_file
import hardware
import jobs
import motion
import station
from pickplace import Machine

HOST, PORT = "0.0.0.0", 8080                     # [assumed] every address of the Pi on the home network (ICD-04: no accounts, never outside it)
WATCH_S = 0.5                                    # [assumed] how often the switches are read while nothing runs
FIRMWARE_WAIT_S = 120.0                          # [assumed] how long start-up waits for Moonraker's first answer; then it is `link_lost`
FIRMWARE_POLL_S = 1.0                            # [assumed] between two tries
STOP_S = 10.0                                    # [assumed] what a stop gives the cycle in flight to end; the journal has it if not
STOP_POLL_S = 0.1                                # how often a start that waits for the machine's thread looks whether it was asked to stop
STREAMS_S = 5                                    # [assumed] what a stop gives open answers to end, before STOP_S; systemd waits 30 s for both

log = logging.getLogger("card-catalog")


class _Closed(Exception):
    """The service was asked to stop before the machine's first move."""


class Stopped(Exception):
    """The service was asked to stop before it was whole."""


class MachineThread(threading.Thread):
    """The one thread that drives the machine and owns its catalog connection. `make(announce)` builds the `Machine` on
    this thread; `machine` is set by `announce`, before start-up moves. After that the thread runs what `call` gives it, one
    at a time, and when nothing waits reads the switches (`_watch`) and takes the running job one step on (`jobs.Jobs`)."""

    def __init__(self, make, on_death=lambda: None, stopping=lambda: False):
        super().__init__(name="machine", daemon=True)            # daemon: a move that outlasts STOP_S does not hold the exit
        self.make, self.on_death, self.stopping = make, on_death, stopping
        self.machine: Machine | None = None
        self.error: BaseException | None = None                  # what ended the thread, if it was not `close`
        self.announced, self.started_up = threading.Event(), threading.Event()
        self._calls: queue.Queue = queue.Queue()
        self._cover_open = False                                 # as last seen by `_watch`
        self._closing = threading.Event()
        self.jobs = jobs.Jobs()

    def _announce(self, machine: Machine) -> None:
        self.jobs.attach(machine)                                # the last run's open job is closed before recovery begins
        self.machine = machine
        self.announced.set()
        self._wait_for_firmware(machine)
        if self.stopping() or self._closing.is_set():            # a stop that came while the catalog and the index were read: nothing moves
            raise _Closed

    def _wait_for_firmware(self, machine: Machine) -> None:
        """Until the firmware's state can be read, whatever it is: a Klipper that is still starting is `Machine._restart`'s to
        wait for. If that takes longer than FIRMWARE_WAIT_S, or Stop now is pressed, start-up goes on and says what it meets."""
        until, said = time.monotonic() + FIRMWARE_WAIT_S, False
        while not machine.stopping:
            try:
                machine.twin.state
                return
            except motion.LinkError as err:
                if time.monotonic() >= until:
                    log.warning("Moonraker has not answered for %.0f s", FIRMWARE_WAIT_S)
                    return
                if not said:
                    log.info("waiting for Moonraker: %s", err)
                    said = True
            if self._closing.wait(FIRMWARE_POLL_S):
                raise _Closed

    def run(self) -> None:
        try:
            self.make(self._announce)
            self.started_up.set()
            while True:
                self.jobs.start_own()                            # before any call: nobody's job gets in between
                try:
                    item = self._calls.get_nowait() if self.jobs.ready() else self._calls.get(timeout=WATCH_S)
                except queue.Empty:
                    if not self.machine.stopping:                # Stop now was pressed: nothing here may move on its own
                        self._watch()
                    self.jobs.step()
                    continue
                if item is None:
                    break
                fn, future = item
                if future.set_running_or_notify_cancel():
                    try:
                        future.set_result(fn(self.machine))
                    except BaseException as err:  # noqa: BLE001  the caller's; the machine is in a state it can go on from
                        future.set_exception(err)
                        if isinstance(err, attention.Broken):    # an answer cut in mid-move: only a restart is safe
                            raise
        except _Closed:
            pass
        except BaseException as err:  # noqa: BLE001  said here and by the exit status: without this thread there is no machine
            self.error = err
            log.critical("the machine's thread ended", exc_info=err)
        finally:
            if self.machine is not None:
                self.jobs.leave()
                self.machine.db.close()
            self.announced.set()
            self.started_up.set()
            if self.error is not None:
                self.on_death()

    def call(self, fn) -> Future:
        """Run `fn(machine)` on the machine's thread, after what is already waiting. Never waits itself."""
        future: Future = Future()
        self._calls.put((fn, future))
        return future

    def stop_now(self) -> None:
        """ICD-04 `POST /stop`, from the request's thread: the firmware is stopped at once, whatever the machine's thread is
        in; what follows from it (the state, the job's end) is done there as soon as its command has been refused."""
        err = self.machine.stop_now()
        self.call(lambda m: m.settle_stop(err))

    def cancel(self, job_id: str) -> bool:
        """ICD-04 `POST /jobs/{job_id}/cancel`: False if that job is not running. Waits for nothing."""
        found = self.jobs.cancel(job_id)
        if found:
            self.call(lambda m: None)                            # wakes the thread if the job waits for a person
        return found

    def close(self, timeout: float = STOP_S) -> bool:
        """Let what runs end, then the thread. False if it did not in time: the next start finishes the cycle from the
        journal (STATE_MACHINE.md section 7), as after a power cut."""
        self._closing.set()
        self._calls.put(None)
        if self.is_alive():
            self.join(timeout)
        return not self.is_alive()

    def _watch(self) -> None:
        """Between two calls: the trays' and the covers' edges, which the state machine is told of (`tray_opened`,
        `cover_opened`, …; STATE_MACHINE.md sections 4 and 12). In a cycle the machine reads the levels itself."""
        m = self.machine
        try:
            if m.state in ("IDLE", "TRAY_OPEN"):
                m._read_tray_switches()
                m.look_at_tray()                                 # owed since a start, or put off by a cover or a fault (T-0342)
            elif m.state == "TRAY_HELD":
                m.watch_held_tray()                              # the tray is in: the held card is set down on it (T-0377)
            closed = m.covers()["closed"]                        # None: the firmware cannot be read, which is no edge
            if closed is not None and closed == self._cover_open:
                self._cover_open = not closed
                if closed:
                    m.cover_closed()                             # homes and counts, or carries start-up on
                else:
                    m.cover_opened()
        except motion.LinkError as err:                          # the next cycle meets it and says so (`FAULT`)
            log.warning("a switch could not be read: %s", err)
        except Exception:  # noqa: BLE001  a jam or a refusal found on the way is in the machine's state; the watch goes on
            log.exception("after a switch changed")


class Service:
    """Everything that runs, started in order. `close()` ends it. `stopping()` says whether a stop was asked for: then the start is
    given up with `Stopped`."""

    def __init__(self, hw: hardware.Hardware, folder: Path, on_death=lambda: None, names=(), stopping=lambda: False):
        self.folder, self.hw = Path(folder), hw
        self.folder.mkdir(parents=True, exist_ok=True)
        self.catalog_path = self.folder / catalog_file.NAME
        self.data = card_data.CardData(self.folder)
        self._lock = open(self.folder / "service.lock", "w")
        try:
            fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._lock.close()
            raise hardware.NotBuilt(f"Another service is already running on {self.folder}.") from None

        def make(announce) -> Machine:                           # on the machine's thread: the connection is its own
            db = catalog_file.open_catalog(self.catalog_path, hw.motion.pockets.values())
            index = self.data.load()
            camera = station.Station(hw.camera, index, hw.camera_settings, self.folder, use_ocr=hw.use_ocr)
            return Machine(hw.motion, db, station=camera, announce=announce, pause=hw.pause)

        self.machine_thread = MachineThread(make, on_death, stopping)
        self.machine_thread.start()
        try:
            while not self.machine_thread.announced.wait(STOP_POLL_S) and not stopping():
                pass
            if stopping():
                raise Stopped
            if self.machine_thread.machine is None:
                raise RuntimeError("the service could not start") from self.machine_thread.error
            self.guide = card_data.Guide(self.folder)
            self.app = api.build(self.machine_thread, self.data, self.guide, self.catalog_path, names)
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        if not self.machine_thread.close():
            log.warning("stopped with a card cycle in flight: the next start finishes it from the journal")
        else:                                                    # a cycle that still runs keeps its hardware: the process's end frees it
            self.hw.close()
        self._lock.close()


class Server(uvicorn.Server):
    """uvicorn, which waits at a stop until every connection has ended: the event streams, which never end by themselves, are ended
    first (T-0376). A page that has stopped reading cannot take that end; it is cut off after STREAMS_S."""

    def __init__(self, app, **config):
        super().__init__(uvicorn.Config(app, log_config=None, lifespan="off", timeout_graceful_shutdown=STREAMS_S, **config))
        self._events = app.state.events

    async def shutdown(self, sockets=None) -> None:
        self._events.end()
        await super().shutdown(sockets)


def listen(host: str, port: int) -> socket.socket:
    """The address, taken before anything moves, so a port in use stops the start and not a machine that has homed."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind((host, port))
    except OSError:
        s.close()
        raise
    return s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="The Card Catalog service: the machine, its catalog and the HTTP API (ICD-04).")
    ap.add_argument("--hardware", choices=hardware.KINDS, default=os.environ.get("MAGIC_SLOT_HARDWARE"),
                    help="twin: the simulated machine; pi: the real one (or MAGIC_SLOT_HARDWARE). There is no default")
    ap.add_argument("--folder", type=Path, help="where the catalog, index and guide are (pi: ~/card-catalog; twin: a new temporary folder)")
    ap.add_argument("--stand-in-cards", action="store_true", help="twin only: drawn cards on the feed tray, and the index that reads them")
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--port", type=int, default=PORT, help="0: any free one, printed")
    ap.add_argument("--name", action="append", default=[], metavar="NAME",
                    help="another name people type for this machine (a router's own, say); may be given again. "
                         "Its host name and its numbers are always known")
    args = ap.parse_args(argv)
    if args.hardware not in hardware.KINDS:                      # also a wrong word in the environment
        ap.error("say what to run: --hardware twin (simulated) or --hardware pi")
    if args.stand_in_cards and args.hardware != "twin":
        ap.error("--stand-in-cards is for --hardware twin")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    service = sock = server = None
    stopping = False

    def stop(signum, frame) -> None:
        """Only notes the stop; `main` looks at each step. It must not raise: the exception would come out of whatever line runs, and a
        library's bare `except:` or asyncio swallows it there, and the stop with it (T-0545). It takes no lock either (an `Event`
        has one): the line it interrupts may hold it. uvicorn takes the signal over while it serves, then raises it again here."""
        nonlocal stopping
        stopping = True
        if server is not None:
            server.should_exit = True                            # uvicorn reads it as soon as it has started
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    died = threading.Event()

    def on_death() -> None:
        died.set()
        if server is not None:
            server.should_exit = True

    try:
        folder = args.folder or (card_data.HOME if args.hardware == "pi" else Path(tempfile.mkdtemp(prefix="card-catalog-")))
        folder = folder.expanduser()
        hw = hardware.build(args.hardware, folder, args.stand_in_cards)
        if stopping:
            hw.close()
            raise Stopped
        sock = listen(args.host, args.port)
        service = Service(hw, folder, on_death, args.name, lambda: stopping)
        server = Server(service.app, access_log=False)           # from here `stop` reaches the server; before it, the next line does
        if stopping:
            raise Stopped
        if died.is_set():
            return 1
        sock.listen(128)                                         # from here a connection waits instead of being refused
        log.info("%s machine, folder %s: listening on http://%s:%d%s/status", args.hardware, folder, *sock.getsockname(), api.BASE)
        server.run(sockets=[sock])
        return 1 if died.is_set() else 0
    except Stopped:
        log.info("stopped while it was starting")
        return 0
    except hardware.NotBuilt as err:
        print(err, file=sys.stderr)
        return 2
    except OSError as err:
        print(f"The service could not start: {err}", file=sys.stderr)
        return 1
    except RuntimeError as err:
        print(f"{err}: {err.__cause__}", file=sys.stderr)
        return 1
    finally:
        if service is not None:
            service.close()
        if sock is not None:
            sock.close()


if __name__ == "__main__":
    sys.exit(main())
