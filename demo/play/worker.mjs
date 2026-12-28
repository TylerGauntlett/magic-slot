// The playground's machine, in a worker: Pyodide runs demo/play/vm.py, which runs the service on the twin (see that file).
// This file only carries messages and lets time pass. Nothing about the machine is decided here.
//
// The page sends:   { type: "http", id, method, path, body, contentType }   a request of the app's, answered by the service
//                   { type: "person", id, act, how }                         something a person does at the machine (vm.person)
//                   { type: "decklist", id, text }                          a pasted list, read by the service's reader (vm.decklist)
//                   { type: "speed", value }                                 machine seconds per real second; "max": do not wait
//                   { type: "warm", cards }                                  fetch these cards' pictures now (they are in a hand)
//                   { type: "start", file, columns }                         which machine to switch on: null, a new one, so many
//                                                                            columns wide (none said: as ICD-01 draws it); else the
//                                                                            address of one the build filled (filled.py). Once, first
//                   { type: "start", mine: true }                            the one kept in this browser (below), as it was left
// The worker sends: { type: "progress", text }, { type: "ready", info }, { type: "frame", frame, ms }, { type: "bench", bench },
//                   { type: "reply", id, … }, { type: "dead", error },
//                   { type: "found", mine }                                  what this browser has kept: null, or { cards, count }; first
//                   { type: "keeping", on, why }                             whether this machine is being kept
//
// Time: the twin charges each command its seconds and returns at once; vm.py then calls `pace(seconds)`. Where the browser can
// suspend Python in mid-call (JSPI; `can_run_sync`), `pace` waits here for seconds / speed, and requests are answered meanwhile,
// in the middle of a move, as the Pi's second thread does. Where it cannot, the seconds are owed and waited for after the turn:
// the picture then runs up to one card behind what the app is told.
const Q = new URL(self.location.href).searchParams;
const PYODIDE = Q.get("pyodide") || "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const HERE = new URL(".", self.location.href).href;
const post = m => self.postMessage(m);
const progress = text => post({ type: "progress", text });
const delay = ms => new Promise(r => setTimeout(r, ms));

const asSpeed = v => v === "max" ? Infinity : Number(v) > 0 ? Number(v) : 16;
let speed = asSpeed(Q.get("speed")), owed = 0, wake = null, vm = null, py = null;
const have = new Set();                                         // card pictures already in Python's files

async function pace(seconds) {                                  // machine seconds, at whatever the speed is while they pass
  keep();
  let left = seconds;
  while (left > 1e-6 && Number.isFinite(speed)) {
    const part = Math.min(left, speed * 0.05);
    await delay(1000 * part / speed);
    left -= part;
  }
  if (!Number.isFinite(speed)) await delay(0);                  // still let a request in
}

// The machine kept in this browser (T-0439): what a power cut would leave of it (`vm.VM.kept`), written as it goes, because a page
// that is closed is not asked first. Two values in one IndexedDB store: "standing", where everything is, and "folder", the catalog and
// the camera's calibration, written only when something was committed. They belong together, so they are always written in one
// transaction, and only one page at a time writes: the one that holds the lock. Each write that fails ends the keeping, and the
// page goes on without it.
const KEEP_MS = 250;                                            // not oftener than this while a job runs; at rest every change is written
let store = null, mayWrite = null, keeping = false, writing = false, keptAt = 0, first = true;
const heldElsewhere = "it is open in another tab, which is the one that is kept";
const opened = new Promise((done, no) => {
  if (!self.indexedDB) { no(new Error("this browser gives the page no storage")); return; }
  const r = indexedDB.open("card-catalog-playground", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("machine");
  r.onsuccess = () => done(store = r.result);
  r.onerror = () => no(r.error);
});
opened.catch(() => {});
const locked = new Promise(done => {                            // held until this worker ends; a page being reloaded lets go in a moment
  if (!navigator.locks) { done(false); return; }
  navigator.locks.request("card-catalog-playground", { signal: AbortSignal.timeout(3000) }, () => { done(true); return new Promise(() => {}); }).catch(() => done(false));
});
async function keptHere() {                                     // [standing, folder], or null
  await opened;
  return new Promise((done, no) => {
    const tx = store.transaction("machine"), s = tx.objectStore("machine"), a = s.get("standing"), b = s.get("folder");
    tx.oncomplete = () => done(a.result && b.result ? [a.result, b.result] : null);
    tx.onabort = () => no(tx.error);
  });
}
function stopKeeping(err) {
  keeping = false;
  if (first && store) try { store.transaction("machine", "readwrite").objectStore("machine").clear(); } catch { /* it is refused altogether */ }      // the one kept before is not this one
  post({ type: "keeping", on: false, why: String(err && err.message || err) });
}
function keep() {
  if (!keeping || writing || performance.now() - keptAt < KEEP_MS) return;
  try {
    const now = vm.kept();
    if (!now) return;
    const [standing, folder] = now.toJs(); now.destroy();
    const tx = store.transaction("machine", "readwrite"), s = tx.objectStore("machine");
    writing = true; keptAt = performance.now();
    s.put(standing, "standing");
    if (folder) s.put(folder, "folder");
    tx.oncomplete = () => { writing = false; if (first) { first = false; post({ type: "keeping", on: true }); } };
    tx.onabort = () => { writing = false; stopKeeping(`the browser refused the space (${tx.error ? tx.error.name : "no reason given"})`); };
  } catch (err) { stopKeeping(err); }
}
async function startKeeping() {
  try {
    await opened;
    if (!await locked) throw new Error(navigator.locks ? heldElsewhere : "this browser cannot say which tab keeps it");
    keeping = true;
    keep();
  } catch (err) { first = false; stopKeeping(err); }            // nothing here is ours to clear
}
Promise.race([keptHere().catch(() => null), delay(3000)]).then(k => {        // storage that never answers is no storage
  let mine = null;
  if (k) try {
    const s = JSON.parse(k[0]), all = [...Object.values(s.piles).flat(), ...Object.values(s.lodged).flat(), ...s.held, ...s.lost, ...s.table];
    mine = { cards: [...new Set(all)], count: all.length };
  } catch { /* not a machine: as if there were none */ }
  post({ type: "found", mine });
});

// Where a card's picture comes from: `cards.json`'s `pictures.normal`, a pattern. For real printings it is Scryfall's file host
// (demo/play/cards.py PICTURES): the visitor's browser fetches the picture there, cross-origin, and Python reads its pixels; no
// picture of a real card is beside this page. For stand-ins it is a file beside the page. If the file host does not have a
// printing under the pattern, Scryfall's card API is asked for the same picture (it redirects to the file), at most ten times a
// second, as its documentation asks of anyone calling the API.
let cardsDoc = null, apiAt = 0;
const address = (pattern, id) => new URL(pattern.replace("{id}", id).replace("{a}", id[0]).replace("{b}", id[1]), HERE).href;
async function picture(id) {
  const first = await fetch(address(cardsDoc.pictures.normal, id)).catch(() => null);
  if (first && first.ok) return first;
  if (cardsDoc.source !== "scryfall") throw new Error(`no picture of card ${id}`);
  const wait = Math.max(0, apiAt - Date.now());
  apiAt = Date.now() + wait + 100;
  await delay(wait);
  const second = await fetch(`https://api.scryfall.com/cards/${id}?format=image&version=normal`).catch(() => null);
  if (second && second.ok) return second;
  throw new Error(`Scryfall's picture of this card could not be loaded (${second ? second.status : first ? first.status : "no answer"}): the camera has nothing to photograph. Is this browser online?`);
}
const fetching = new Map();
function pictures(cards) {                                      // each card's picture into Python's files, once
  return Promise.all([...new Set(cards)].filter(c => !have.has(c)).map(c => {
    if (!fetching.has(c)) fetching.set(c, (async () => {
      const r = await picture(c);
      py.FS.writeFile(`/play/cards/${c}.jpg`, new Uint8Array(await r.arrayBuffer()));
      have.add(c);
    })().finally(() => fetching.delete(c)));
    return fetching.get(c);
  }));
}

// A filled machine's cards were never in this visitor's hand, so their pictures are not here; nearly none is ever photographed (a
// retrieval reads no card). One that is (a double, a doubtful pile) is fetched in the middle of the camera's call, and Python waits:
// a request that blocks, which a worker may make, so it works where Python cannot be paused too. Any failure is the camera's.
function pictureNow(card) {
  const r = new XMLHttpRequest();
  r.open("GET", address(cardsDoc.pictures.normal, card), false);
  r.responseType = "arraybuffer";
  r.send();
  if (r.status !== 200) throw new Error(`no picture of card ${card} (${r.status})`);
  py.FS.writeFile(`/play/cards/${card}.jpg`, new Uint8Array(r.response));
  have.add(card);
}

let choose = null;
const chosen = new Promise(r => choose = r);

async function start() {
  progress("Loading Python (Pyodide)");
  const { loadPyodide } = await import(PYODIDE + "pyodide.mjs");
  py = await loadPyodide({ indexURL: PYODIDE });
  progress("Loading numpy and OpenCV: the camera's pictures are read from pixels");
  await py.loadPackage(["numpy", "opencv-python"], { messageCallback: () => {} });
  progress("Unpacking the service and the machine twin");
  const get = async name => { const r = await fetch(HERE + name); if (!r.ok) throw new Error(`${name}: ${r.status}`); return new Uint8Array(await r.arrayBuffer()); };
  py.unpackArchive(await get("machine.zip"), "zip", { extractDir: "/repo" });
  for (const d of ["/play/cards", "/play/index", "/data"]) py.FS.mkdirTree(d);
  for (const f of ["cards.json", "index/index.npz", "index/index.json"]) {
    const data = await get(f);
    if (f === "cards.json") cardsDoc = JSON.parse(new TextDecoder().decode(data));
    py.FS.writeFile("/play/" + f, data);
  }
  self.play_emit = text => { const frame = JSON.parse(text); post({ type: "frame", frame, ms: Number.isFinite(speed) ? 1000 * frame.seconds / speed : 0 }); };
  self.play_pace = pace;
  self.play_picture = pictureNow;
  self.play_no_jspi = Q.get("jspi") === "0";                    // for a test: wait after the turn, as a browser without JSPI must
  py.runPython(`
import sys, json, logging, os
sys.path[:0] = ["/repo/site", "/repo/demo/play"]
logging.basicConfig(level=logging.WARNING)
import js, vm
from pyodide.ffi import can_run_sync, run_sync

OWED, JSPI = [0.0], [False]
def _pace(seconds):
    JSPI[0] = can_run_sync() and not js.play_no_jspi
    if JSPI[0]:
        run_sync(js.play_pace(seconds))
    else:
        OWED[0] += seconds

def _picture(card):
    path = f"/play/cards/{card}.jpg"
    if not os.path.exists(path):
        try:
            js.play_picture(card)
        except Exception as err:
            raise OSError(str(err)) from err
    with open(path, "rb") as f:
        return f.read()

machine = vm.VM("/data", "/play", emit=lambda f: js.play_emit(json.dumps(f)), pace=_pace, picture=_picture)

def boot(standing, columns):
    machine.columns = columns or None
    if os.path.exists("/play/filled.zip"):
        with open("/play/filled.zip", "rb") as f:
            machine.restore(f.read(), standing or None)
        os.remove("/play/filled.zip")
    machine.boot()
    return json.dumps(machine.bench())

def turn():
    more = machine.turn()
    owed, OWED[0] = OWED[0], 0.0
    return [more, owed]

async def http(method, path, body, content_type):
    status, headers, answer = await machine.http(method, path, bytes(body), content_type or None)
    return [status, headers.get("content-type", ""), answer]

def person(act, how):
    try:
        return json.dumps({"bench": machine.person(act, **json.loads(how))})
    except vm.Refused as no:
        return json.dumps({"refused": str(no), "bench": machine.bench()})

def kept():
    return machine.kept()

def decklist(text):
    try:
        return json.dumps(machine.decklist(text))
    except vm.Refused as no:
        return json.dumps({"refused": str(no)})

def bench():
    return json.dumps(machine.bench())
`);
  vm = { boot: py.globals.get("boot"), turn: py.globals.get("turn"), http: py.globals.get("http"), person: py.globals.get("person"),
         bench: py.globals.get("bench"), kept: py.globals.get("kept"),
         decklist: py.globals.get("decklist") };
  progress("Ready to switch on: choose a machine");
  const { file, mine, columns } = await chosen;
  let standing = "";
  if (mine) {
    progress("Fetching your machine, as you left it");
    const k = await keptHere();
    if (!k) throw new Error("The machine kept in this browser is gone.");
    standing = k[0];
    py.FS.writeFile("/play/filled.zip", k[1]);
  } else if (file) {
    progress("Fetching the filled machine: its catalog and where its cards lie");
    py.FS.writeFile("/play/filled.zip", await get(file));
  }
  progress(mine ? "Switching your machine on: it homes, counts its columns and looks for what was in the air"
    : "Switching the machine on: it homes and counts its columns");
  post({ type: "bench", bench: JSON.parse(await vm.boot.callPromising(standing, columns || 0)) });
  await settle();
  post({ type: "ready", info: { jspi: py.runPython("JSPI[0]"), pyodide: py.version, python: py.runPython("sys.version.split()[0]") } });
  startKeeping();
  run();
}

async function settle() {                                       // what a turn could not wait for itself
  const o = owed; owed = 0;
  if (o) await pace(o);
}

async function run() {
  for (;;) {
    let more = false;
    try {
      const r = await vm.turn.callPromising();
      const [m, o] = r.toJs(); r.destroy();
      more = m; owed += o;
    } catch (err) {
      post({ type: "dead", error: String(err && err.message || err) });
      return;
    }
    await settle();
    post({ type: "bench", bench: JSON.parse(vm.bench()) });
    keep();
    if (!more) await Promise.race([delay(200), new Promise(r => wake = r)]);
    wake = null;
  }
}

self.onmessage = async ev => {
  const m = ev.data;
  try {
    if (m.type === "speed") { speed = asSpeed(m.value); return; }
    if (m.type === "start") { choose(m); return; }
    if (m.type === "warm") { if (py) pictures(m.cards).catch(() => {}); return; }      // cards in a hand: their pictures, before they are set down
    if (!vm) { post({ type: "reply", id: m.id, status: 503, contentType: "application/json", body: new TextEncoder().encode('{"error":"busy","message":"The machine is switching on."}') }); return; }
    if (m.type === "http") {
      const r = await vm.http(m.method, m.path, m.body || new Uint8Array(0), m.contentType || "");
      const [status, contentType, body] = r.toJs(); r.destroy();
      post({ type: "reply", id: m.id, status, contentType, body });
    } else if (m.type === "decklist") {
      post({ type: "reply", id: m.id, ...JSON.parse(vm.decklist(m.text)) });
    } else if (m.type === "person") {
      if (m.act === "put") {
        try { await pictures(m.how.cards || []); }
        catch (err) { const out = { refused: String(err && err.message || err), bench: JSON.parse(vm.bench()) }; post({ type: "reply", id: m.id, ...out }); return; }
      }
      const out = JSON.parse(vm.person(m.act, JSON.stringify(m.how || {})));
      post({ type: "reply", id: m.id, ...out });
      post({ type: "bench", bench: out.bench });
    }
    if (wake) wake();
  } catch (err) {
    post({ type: "reply", id: m.id, status: 500, error: String(err && err.message || err) });
  }
};

start().catch(err => post({ type: "dead", error: String(err && err.message || err) }));
