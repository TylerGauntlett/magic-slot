"""T-0349, temporary: what the pinned Klipper does when its board goes away and comes back, seen on its own API socket.
The board is Klipper's Linux-process build; socat is the USB cable (kill it: cable out; start it: cable in)."""
import json, os, signal, socket, subprocess, sys, time
K, PY = sys.argv[1], sys.argv[2]
W = "/tmp/probe"; os.makedirs(W, exist_ok=True)
API, PORT, MCU = W + "/api", W + "/board", W + "/mcu"
CFG = f"""[mcu]
serial: {PORT}
[printer]
kinematics: none
max_velocity: 300
max_accel: 3000
[output_pin led]
pin: gpiochip0/gpio5
"""
CFG = CFG.split("[output_pin")[0]
LINE = os.environ.get("PUMP_LINE", "")
CFG += f"[save_variables]\nfilename: {W}/vars.cfg\n"
if LINE: CFG += f"[output_pin pump]\npin: {os.environ['PUMP_PIN']}\nvalue: 0\nshutdown_value: 0\n"
open(W + "/p.cfg", "w").write(CFG); open(W + "/vars.cfg", "w").close()
def pump():
    return open(LINE).read().strip() if LINE else "not shown"
def gcode(line):
    s = socket.socket(socket.AF_UNIX); s.settimeout(10); s.connect(API)
    s.sendall(json.dumps({"id": 1, "method": "gcode/script", "params": {"script": line}}).encode() + b"\x03"); r = s.recv(65536); s.close()
    print("  ->", line, r[:120], " pump line:", pump(), flush=True)
procs = {}
def start(name, *cmd):
    procs[name] = subprocess.Popen(cmd, stdout=open(f"{W}/{name}.log", "ab"), stderr=subprocess.STDOUT)
def stop(name):
    p = procs.pop(name, None)
    if p: p.kill(); p.wait()
def board_on():
    start("mcu", K + "/out/klipper.elf", "-I", MCU)
    until(lambda: os.path.exists(MCU), 5)
def board_off():
    stop("mcu")
    if os.path.lexists(MCU): os.unlink(MCU)
import threading
plugged = threading.Event()
def supervise():
    """The cable while it is in: joined again when the board resets, as USB does."""
    while True:
        plugged.wait()
        p = subprocess.Popen(["socat", f"PTY,link={PORT},rawer", f"OPEN:{MCU},rawer"], stdout=open(f"{W}/cable.log", "ab"), stderr=subprocess.STDOUT)
        while plugged.is_set() and p.poll() is None: time.sleep(0.05)
        p.kill(); p.wait(); time.sleep(0.2)
threading.Thread(target=supervise, daemon=True).start()
def cable_in():
    plugged.set(); until(lambda: os.path.exists(PORT), 5)
def cable_out():
    plugged.clear(); time.sleep(0.5)
    if os.path.lexists(PORT): os.unlink(PORT)
def until(f, s):
    end = time.time() + s
    while time.time() < end:
        if f(): return True
        time.sleep(0.2)
    return False
def ask(method, timeout=5):
    s = socket.socket(socket.AF_UNIX); s.settimeout(timeout)
    try:
        s.connect(API); s.sendall(json.dumps({"id": 1, "method": method}).encode() + b"\x03")
        buf = b""
        while b"\x03" not in buf:
            got = s.recv(65536)
            if not got: return {"closed": True}
            buf += got
        return json.loads(buf.split(b"\x03")[0])
    except OSError as e:
        return {"none": repr(e)}
    finally: s.close()
def state():
    r = ask("info").get("result")
    return (r["state"], r["state_message"].replace("\n", " / ").replace("Once the underlying issue is corrected, use the / \"FIRMWARE_RESTART\" command to reset the firmware, reload the / config, and restart the host software. /", "[FR text]")) if r else ("no answer", "")
def watch(what, limit=150, floor=3):
    """State against time until it settles in ready/error/shutdown (after `floor` s)."""
    t0, last = time.time(), None
    while time.time() - t0 < limit:
        st = state()
        if st != last:
            print(f"    {time.time()-t0:6.1f} s  {st[0]:9s} {st[1][:260]}", flush=True); last = st
        if st[0] in ("ready", "error", "shutdown") and time.time() - t0 > floor: break
        time.sleep(0.3)
    return st[0]
def do(method):
    print(f"  -> {method}: {json.dumps(ask(method))[:200]}", flush=True)
    return watch(method)
def fresh():
    for n in ("klippy", "mcu"): stop(n)
    cable_out(); board_off(); board_on(); cable_in()
    start("klippy", PY, K + "/klippy/klippy.py", W + "/p.cfg", "-a", API, "-l", W + "/klippy.txt")
    st = watch("start")
    if st != "ready": print("!! not ready at the start of the case")
def unplug():
    cable_out(); print("  cable out", flush=True); watch("unplug", 40, 8)
def case(name): print(f"\n=== {name}", flush=True); fresh()


def recover():
    """What the service is to do (T-0349)."""
    last, tried = None, set()
    for _ in range(6):
        st, msg = state()
        if st == "startup": st = watch("wait"); msg = state()[1]
        if st == "ready" and last in (None, "gcode/firmware_restart"): print("  RECOVERED; pump line", pump()); return
        if st == "ready": send = why = "gcode/firmware_restart"
        elif "config as it is shutdown" in msg: send, why = "gcode/firmware_restart", "board"
        elif st == "shutdown": send, why = "gcode/firmware_restart", "shutdown"
        elif "Unable to connect" in msg and last: print("  NO BOARD"); return
        else: send, why = "gcode/restart", "error"
        if why in tried: print("  GIVEN UP"); return
        tried.add(why); last = send; do(send); print("  pump line", pump(), flush=True)
    print("  GIVEN UP, too many")
for board in ("kept its power", "had shut down", "lost its power too"):
    for back in ("before the person clears", "after a clear that found no board", "while Klipper is looking"):
        case(f"board {board}; cable back {back}")
        if LINE: gcode("SET_PIN PIN=pump VALUE=1")
        if board == "had shut down": ask("emergency_stop"); watch("stop")
        unplug(); print("  pump line", pump())
        if board.startswith("lost"): board_off()
        def again():
            if board.startswith("lost"): board_on()
            cable_in(); print("  cable in", flush=True)
        if back.startswith("after"): recover(); again(); recover()
        elif back.startswith("while"): print("  -> firmware_restart", ask("gcode/firmware_restart")); time.sleep(10); again(); recover()
        else: again(); recover()
case("does restart alone switch the pump off, and does SET_PIN then?")
if LINE: gcode("SET_PIN PIN=pump VALUE=1")
unplug(); do("gcode/firmware_restart"); cable_in(); do("gcode/restart"); print("  pump line", pump())
if LINE: gcode("SET_PIN PIN=pump VALUE=0")
do("gcode/firmware_restart"); print("  pump line", pump())
case("Stop now in the state error, no board: what does the state read?")
unplug(); do("gcode/firmware_restart"); print("  -> emergency_stop", ask("emergency_stop")); watch("stop"); do("gcode/restart")
case("a damaged variables file, then Stop now")
open(W + "/vars.cfg", "w").write("[Variables]\nl0_"); do("gcode/restart"); print("  -> emergency_stop", ask("emergency_stop")); watch("stop"); do("gcode/restart")
for n in list(procs): stop(n)
print("--- resets seen"); subprocess.run(["grep", "-nE", "Attempting MCU|Unable to issue|MCU 'mcu' reset|Reset|Configured MCU|Sending MCU", W + "/klippy.txt"])
