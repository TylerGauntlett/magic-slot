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
open(W + "/p.cfg", "w").write(CFG)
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
def cable_in():
    start("cable", "socat", f"PTY,link={PORT},rawer", f"OPEN:{MCU},rawer")
    until(lambda: os.path.exists(PORT), 5)
def cable_out():
    stop("cable")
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
    return (r["state"], r["state_message"].replace("\n", " / ")) if r else ("no answer", "")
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
    for n in ("klippy", "cable", "mcu"): stop(n)
    cable_out(); board_off(); board_on(); cable_in()
    start("klippy", PY, K + "/klippy/klippy.py", W + "/p.cfg", "-a", API, "-l", W + "/klippy.txt")
    st = watch("start")
    if st != "ready": print("!! not ready at the start of the case")
def unplug():
    cable_out(); print("  cable out", flush=True); watch("unplug", 40, 8)
def case(name): print(f"\n=== {name}", flush=True); fresh()

case("A shut down, cable in: restart, then firmware_restart"); print("  -> stop", ask("emergency_stop")); watch("stop")
do("gcode/restart"); do("gcode/firmware_restart")
case("B cable out from ready; firmware_restart with it still out; back in, board kept power: restart")
unplug(); do("gcode/firmware_restart"); cable_in(); print("  cable in"); watch("in"); 
if do("gcode/restart") != "ready": do("gcode/firmware_restart")
case("C as B, but the board had shut down (stop) before the cable came out: restart, then firmware_restart")
ask("emergency_stop"); watch("stop"); unplug(); do("gcode/firmware_restart"); cable_in(); print("  cable in")
if do("gcode/restart") != "ready": do("gcode/firmware_restart")
case("D as B, but the board lost power too: restart")
unplug(); board_off(); do("gcode/firmware_restart"); board_on(); cable_in(); print("  board and cable back")
if do("gcode/restart") != "ready": do("gcode/firmware_restart")
case("E cable out, firmware_restart, cable back in 10 s later while in startup: nothing more sent")
unplug(); print("  -> firmware_restart", ask("gcode/firmware_restart")); time.sleep(10); cable_in(); print("  cable in"); watch("wait")
case("F cable out, back in, state shutdown: firmware_restart at once (the common case)")
unplug(); cable_in(); do("gcode/firmware_restart")
case("G error, no port: firmware_restart again")
unplug(); do("gcode/firmware_restart"); do("gcode/firmware_restart")
case("H error, no port: restart twice")
unplug(); do("gcode/firmware_restart"); do("gcode/restart")
case("I error, port back, board shut down: firmware_restart first (without restart)")
ask("emergency_stop"); watch("stop"); unplug(); do("gcode/firmware_restart"); cable_in(); print("  cable in"); do("gcode/firmware_restart"); do("gcode/restart"); do("gcode/firmware_restart")
for n in list(procs): stop(n)
