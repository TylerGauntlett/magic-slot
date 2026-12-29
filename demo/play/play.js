// The playground: the walk-through's picture (demo/template.html, above this script on the page), driven live.
//
// Three things meet here and none of them is invented in this file:
//   the machine   demo/play/worker.mjs runs the service (software/service) on the twin (simulation/twin) and sends a frame after
//                 every command the twin takes, in the replay's own shape; this file hands each to the walk-through's code;
//   the app       software/app/web in a frame, the files the Pi serves; its requests go to the service in the worker;
//   you           what a person does at the machine (trays, cards, a lid) goes to the twin, never to the service.
// No size, place or shape of a part is stated here: the picture stays cad's (T-0080). Card piles are drawn at the pockets the
// manifest gives, with `pileMm`'s height (below), which is the one thing drawn untrue, and says so on the page.
"use strict";
(() => {
  const $ = (tag, attrs, ...kids) => {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) { if (v == null || v === false) continue; if (k === "class") el.className = v; else if (k.startsWith("on")) el.addEventListener(k.slice(2), v); else if (k in el) el[k] = v; else el.setAttribute(k, v); }
    for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    return el;
  };
  const Q = new URLSearchParams(location.search);
  const CARDS = window.PLAY_CARDS, NAME = Object.fromEntries(CARDS.cards.map(c => [c.id, c.name]));
  Object.assign(NAMES, NAME);                                    // the walk-through's own table of names, for anything it writes

  // ---- the page: the walk-through's panels are kept, folded away; the playground's take their place -------------------------
  document.body.classList.add("live");
  document.title = "Card Catalog — playground";
  document.querySelector("header h1").textContent = "Card Catalog — playground";
  const left = document.querySelector("aside.left"), right = document.querySelector("aside.right");
  const fold = (aside, title) => { const d = $("details", { class: "fold" }, $("summary", {}, title)); d.append(...aside.childNodes); aside.append(d); return d; };
  fold(left, "The blueprint's panels: parts, categories, replay"); fold(right, "Part clicked, conflicts, legend");
  const narration = document.getElementById("narration");
  const bench = $("div", { id: "bench" }); left.prepend(bench);
  const speedSel = $("select", { id: "liveSpeed", title: "How fast the machine's time passes", onchange: () => worker.postMessage({ type: "speed", value: speedSel.value }) },
    [["1", "1× real time"], ["4", "4×"], ["16", "16×"], ["60", "60×"], ["max", "as fast as it computes"]].map(([v, t]) => $("option", { value: v, selected: v === (Q.get("speed") || "16") }, t)));
  const doing = $("div", { id: "doing" }, $("div", { class: "livebar" }, $("span", { id: "machineClock" }, "machine time 0:00"), speedSel), narration);
  const phoneWrap = $("div", { id: "device", class: "phone" });
  const frame = $("iframe", { id: "phone", title: "The Card Catalog app", src: "app/index.html" });
  const seg = $("div", { class: "seg" },
    $("button", { class: "on", onclick: e => device("phone", e.target) }, "Phone"), $("button", { onclick: e => device("machine", e.target) }, "The machine's own screen"));
  function device(kind, b) { for (const x of seg.children) x.classList.toggle("on", x === b); phoneWrap.className = kind; frame.src = kind === "machine" ? "app/index.html?screen=machine" : "app/index.html"; }
  phoneWrap.append(frame);
  right.prepend($("h2", {}, "The app"), seg, phoneWrap,
    $("p", { class: "note" }, "The files the Pi serves (", $("code", {}, "software/app/web"), "), asking the service what ICD-04 lets an app ask. It sees only what the service tells it."),
);
  const stageEl = document.getElementById("stage");
  const boot = $("div", { id: "boot" }, $("b", {}, "Switching on"), $("span", { id: "bootText" }, "Starting"), $("i"));
  stageEl.append(boot, doing);
  // Which machine is switched on. The one kept in this browser (T-0439, worker.mjs), if there is one: it starts as it was left, as the
  // Pi starts on its folder, and nothing is asked. Else a new one, or one the build filled (`window.PLAY_MACHINES`, from
  // demo/play/filled.py): asked while Python loads. `?start=<key>` answers beforehand and goes before the one kept, which it replaces;
  // it is how a filled machine is linked to and how "Start over" starts over. It leaves the address once the machine is kept, or the
  // next reload would replace that one too.
  const MACHINES = [{ key: "new", title: "A new machine", about: "Empty, as built. The camera has to be calibrated once, with five cards." },
    { key: "starter", title: "A new machine, one column smaller", about: "The starter: two columns, empty. You can add the third yourself.", columns: 2 }, ...(window.PLAY_MACHINES || [])];
  const choice = $("div", { id: "choice" }, $("b", {}, "Which machine?"),
    MACHINES.map(m => $("button", { "data-start": m.key, onclick: () => switchOn(m.key) }, $("b", {}, m.title), $("span", {}, m.about))),
    MACHINES.length > 1 ? $("p", { class: "note" }, "The filled ones were filed by the same software when this page was built, one card at a time.") : null);
  function switchOn(key) {
    choice.remove(); window.PLAY.start = key;
    worker.postMessage(key === "mine" ? { type: "start", mine: true } : { type: "start", ...(m => m.columns || key === "new" ? { file: null, columns: m.columns } : { file: `filled/${key}.zip` })(MACHINES.find(m => m.key === key)) });
  }
  let keeping = null;                                            // null: not known yet; { on, why } from the worker
  const addressOf = key => { const q = new URLSearchParams(location.search); q.delete("start"); if (key) q.set("start", key); return location.pathname + (q.size ? "?" + q : "") + location.hash; };
  function leaveFor(key) {                                       // another machine in this one's place
    if (keeping && keeping.on && !confirm("This machine and every card in it are then gone. Go on?")) return;
    try { for (const k of ["cc.pull", "cc.waits"]) localStorage.removeItem(k); } catch { /* no storage, so nothing is in it */ }      // the app's lists were of this machine's cards
    location.href = addressOf(key);
  }
  const startOver = () => $("button", { class: "startover", onclick: () => leaveFor("new") }, "Start over");
  function onFound(mine) {
    window.PLAY.found = mine;
    if (MACHINES.some(m => m.key === Q.get("start"))) { switchOn(Q.get("start")); return; }
    if (mine && mine.cards.every(id => NAME[id])) { boot.append(startOver()); switchOn("mine"); return; }
    if (mine) choice.prepend($("p", { class: "said" }, "The machine kept in this browser holds cards this page no longer has, so it cannot be switched on. It stays until you choose another."));
    stageEl.append(choice);
  }
  document.getElementById("hud").textContent = "Click a tray in the picture to pull it out or push it in · drag to orbit · scroll to zoom · right-drag to pan";

  // ---- the machine ------------------------------------------------------------------------------------------------------------
  const wq = new URLSearchParams({ speed: speedSel.value });
  if (Q.get("pyodide")) wq.set("pyodide", new URL(Q.get("pyodide"), location.href).href);
  if (Q.get("jspi")) wq.set("jspi", Q.get("jspi"));
  const worker = new Worker("worker.mjs?" + wq, { type: "module" });
  let seq = 0, B = null, status = null, ready = false, dead = null;
  const waiting = new Map();
  const ask = m => new Promise(r => { m.id = ++seq; waiting.set(m.id, r); worker.postMessage(m); });
  worker.onmessage = ev => {
    const m = ev.data;
    if (m.type === "frame") onFrame(m.frame, m.ms);
    else if (m.type === "bench") { B = m.bench; drawBench(); }
    else if (m.type === "reply") { const r = waiting.get(m.id); waiting.delete(m.id); if (r) r(m); }
    else if (m.type === "progress") { document.getElementById("bootText").textContent = m.text; if (/Switching/.test(m.text)) boot.classList.add("moving"); }
    else if (m.type === "found") onFound(m.mine);
    else if (m.type === "keeping") {
      keeping = window.PLAY.keeping = { on: m.on, why: m.why };
      if (m.on) history.replaceState(null, "", addressOf(null));
      drawBench();
    }
    else if (m.type === "ready") {
      ready = true; boot.remove(); window.PLAY.ready = m.info; drawBench();
      if (!m.info.jspi) say("This browser cannot pause Python in mid-move, so the app hears of each card a moment before the picture shows it. Chrome, Edge and Firefox can.");
    }
    else if (m.type === "dead") { dead = m.error; window.PLAY.dead = dead; boot.classList.remove("moving"); stageEl.append(boot); boot.querySelector("b").textContent = "The machine's software stopped"; document.getElementById("bootText").textContent = dead.split("\n").slice(-2).join(" ") + " Reload the page to start again."; if (!boot.querySelector(".startover")) boot.append(startOver()); }
  };
  worker.onerror = e => { dead = String(e.message || e); window.PLAY.dead = dead; document.getElementById("bootText").textContent = "The machine could not be loaded: " + dead; };

  // What the app in the frame calls instead of fetch (software/app/web/app.js): the same request, answered by the service.
  const NO_BODY = new Set([204, 205, 304]), enc = new TextEncoder();
  window.cardCatalogBridge = async (url, init = {}) => {
    const r = await ask({ type: "http", method: init.method || "GET", path: url, body: init.body ? enc.encode(init.body) : null,
                          contentType: init.headers && init.headers["Content-Type"] || "" });
    if (r.error) throw new Error(r.error);
    return new Response(NO_BODY.has(r.status) || !r.body || !r.body.length ? null : r.body, { status: r.status, headers: { "Content-Type": r.contentType || "application/json" } });
  };
  const person = async (act, how) => { const r = await ask({ type: "person", act, how: how || {} }); if (r.refused) say(r.refused); if (r.error) say(r.error); return r; };
  setInterval(async () => {                                      // for the screen on the tower, which shows the app's Home
    if (!ready || dead) return;
    try { const r = await window.cardCatalogBridge("/api/v1/status"); if (r.ok || r.status === 503) { status = r.ok ? await r.json() : null; drawScreens(F[idx]); if (mayTake() !== takeShown) drawBench(); } } catch { /* the next second asks again */ }
  }, 1000);

  // ---- frames: each is the twin's state after one command; the walk-through's `go` moves the picture there ---------------------
  const PERSON = { pull: "you pull the tray out", close: "you push the tray in", load: "you set cards on the tray", take: "you take the cards off the tray",
                   cover_off: "you lift a lid", cover_on: "you put the lid back", jam_cleared: "you free the stuck card", power_cut: "you pull the plug, and put it back" };
  for (const step of GROW) PERSON[step.op] = OPS[step.op];       // a column going on, as the walk-through's first act draws it (T-0440)
  // The same steps backward: a column coming off (ADR-0027 Amendment 3, T-0501), named by the step each undoes. The poses are
  // demo/grow.json's, played from their end; the words are here, after chapters 14 and 15 of the user manual.
  const BACK = {
    cap_on: { title: "End cap off", say: "You let the latch go with a hex key and slide the whole end cap off to the right; the cover loop opens, so nothing can move" },
    covers_on: { title: "Lid and back cover off", say: "The lid lifts straight up and the back cover tips off by its top; only magnets held them" },
    frame_on: { title: "Top rail and frame off", say: "You undo the screws of the last two struts and lift the right-hand strut out, then raise the rail's right end a little and pull the rail out to the right with its post" },
    bins_on: { title: "Two bins out", say: "The next strut waits on the lid beside it, and the prop goes in from behind under the upper bin. The three clips come out at the front, the bins and the prop lift out, and the strut goes back with its two screws" },
    base_on: { title: "Base pulled off", say: "You let the latch go with the hex key and slide the empty base off to the right, its piece of track rail in it" },
    cap_off: { title: "End cap back on", say: "The end cap goes onto the wall's new end, one column further in; the cover loop closes, and the machine homes and counts" },
  };
  const didWhat = fr => fr.back ? `you: ${BACK[fr.op].title.toLowerCase()}` : PERSON[fr.op];
  const STAYS = new Set([...Object.keys(PERSON), "photo", "lights"]);
  // How high a pile is drawn, mm. True above a dozen cards; a small pile gets up to nine cards' thickness more, or one card on a
  // floor could not be seen. (The walk-through draws every card four times as thick, which a hundred cards cannot be.)
  const pileMm = n => CT * (n + 9 * (1 - Math.exp(-n / 3)));
  let lastTarget = Object.assign({}, PARK);
  target = fr => {                                               // as the walk-through's, with `pileMm` and a person's acts
    if (STAYS.has(fr.op) && !fr.station) return lastTarget;
    let t;
    if (fr.station) t = { x: stTop.centre_mm[0], y: stTop.centre_mm[1], z: travelZ(stTop.level) };
    else if (fr.pocket == null) t = { x: PARK.x, y: PARK.y, z: travelZ(fr.pose.level) };
    else { const p = byId[fr.pocket], n = (fr.stacks[fr.pocket] || []).length; t = { x: p.centre_mm[0], y: p.centre_mm[1], z: fr.down ? p.floor_z_mm + pileMm(n + fr.held.length) : travelZ(p.level) }; }
    return lastTarget = t;
  };
  const edge = mat(0x22262c), under = mat(0x1a1d22), tops = {};
  const top = id => tops[id] || (tops[id] = mat(cardColor(id)));
  const drawn = {};                                              // pocket id -> what its pile was drawn from
  const DETAIL = 6;                                              // the top cards of a pile are drawn one by one; what lies under them, as one block
  drawStacks = fr => {
    for (const pid of Object.keys(drawn)) if (!fr.stacks[pid]) { stacksGroup.remove(stackGroups[pid]); delete stackGroups[pid]; delete drawn[pid]; }
    for (const [pid, cards] of Object.entries(fr.stacks)) {
      const key = cards.length + ":" + cards.slice(-DETAIL).join();
      if (drawn[pid] === key) continue;
      drawn[pid] = key;
      if (stackGroups[pid]) stacksGroup.remove(stackGroups[pid]);
      const p = byId[pid], sg = new THREE.Group(), n = cards.length, low = Math.max(0, n - DETAIL), at = k => pileMm(k);
      sg.userData.ex = exFor(pocketAt(p, 1));
      if (low) { const b = box(CW, at(low), CD, edge); b.position.copy(v3(pocketAt(p, at(low) / 2))); sg.add(b); }
      for (let k = low; k < n; k++) { const t = at(k + 1) - at(k), c = box(CW, t, CD, [edge, edge, top(cards[k]), under, edge, edge]); c.position.copy(v3(pocketAt(p, at(k) + t / 2))); sg.add(c); }
      stackGroups[pid] = sg; stacksGroup.add(sg);
    }
    for (const id in trays) trays[id].target = (fr.slide || {})[id] || 0;
    for (const o of jamMeshes.splice(0)) stacksGroup.remove(o);
    for (const pid of Object.keys(fr.lodged || {})) { const c = cardMesh("jam"); c.rotation.z = 0.35; c.position.copy(v3(pocketAt(byId[pid], G.mouth))); stacksGroup.add(c); jamMeshes.push(c); }
    heldGroup.clear();
    fr.held.forEach((id, k) => { const c = cardMesh(id); c.position.y = -CT * VIS * (k + 0.5); heldGroup.add(c); });
  };
  const jamMeshes = [];
  const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  render = i => {
    const fr = F[i];
    drawStacks(fr);
    const whereTo = fr.pocket != null && byId[fr.pocket] ? ` · pocket ${fr.pocket} (${byId[fr.pocket].role})` : "";
    narration.innerHTML = `<div class="op">${didWhat(fr) || OPS[fr.op] || fr.op}${whereTo}</div>` +
      (fr.events ? `<div class="ev">${esc(fr.events).replace(/, /g, "<br>")}</div>` : "") +
      (fr.held.length ? `<div class="note">On the cup: ${fr.held.map(h => esc(NAME[h] || h)).join(", ")}</div>` : "");
    document.getElementById("machineClock").textContent = `machine time ${mmss(fr.clock)}`;
    if (fr.op === "photo") { const f = document.getElementById("flash"); f.style.opacity = 0.35; setTimeout(() => f.style.opacity = 0, 140); }
    camLight.intensity = fr.lit ? 2.5 : 0; if (cone) cone.material.opacity = fr.lit ? 0.18 : 0;
    if (fr.grow != null && coverRun) coversShow(false);
    coversBtn.disabled = !COVERS.length || fr.grow != null;      // it shows the covers of the whole wall
    drawScreens(fr);
  };
  const queue = [];
  let until = 0, timer = 0;
  function onFrame(fr, ms) { queue.push([fr, growStep(fr) ? 1400 + 1000 * growStep(fr).moves.length : PERSON[fr.op] ? 250 : ms]); if (!timer) pump(); }     // a hand's move is given a moment to be seen
  function pump() {
    timer = 0;
    if (!queue.length) return;
    const now = performance.now();
    if (now < until && queue.length < 4) { timer = setTimeout(pump, until - now); return; }
    let [fr, ms] = queue.shift();
    while (queue.length && ms < 30) [fr, ms] = queue.shift();    // too fast to be seen: straight to the newest
    fr.ms = Math.max(1, ms); fr.i = 1;
    const was = F[F.length - 1]; was.i = 0;
    F.length = 0; F.push(was, fr);
    go(1, ms < 30);
    until = performance.now() + (queue.length > 3 ? ms / 2 : ms);
    if (queue.length) timer = setTimeout(pump, Math.max(0, until - performance.now()));
  }

  // What a job is called: the app's own lines (software/app/web/app.js), word for word; `test_play_vm.py` holds the two together (T-0501).
  const KIND = { intake: "Adding cards", retrieve: "Retrieving cards", calibrate: "Calibrating", add_column: "Adding a column",
                 check_columns: "Checking the columns", empty_column: "Emptying a column", reverify: "Checking a pocket", tidy: "Putting waiting cards back" };
  const bin = j => `column ${j.column + 1}, ${j.level ? "top" : "bottom"} level`;
  const jobName = j => j.what === "camera" ? "Calibrating the camera" : j.what === "bin" ? "Calibrating " + bin(j) : j.what === "full" ? "Calibrating the wall"
    : j.kind === "empty_column" && j.column != null ? `Emptying column ${j.column + 1}` : KIND[j.kind] || j.kind;

  // The screen on the tower shows the app's Home, as in the walk-through, from what the service says (`GET /status`).
  screenState = fr => {
    const st = status, j = st && st.job;
    if (!st) return { st: ["Starting", "ok"], job: "Starting up…", prog: null, lines: [], warn: null, now: OPS[fr.op] || fr.op, stored: 0, trays: [] };
    const words = { starting: "Starting", idle: "Idle", running: "Running", waiting_for_person: "Needs you", tray_open: "Tray out", fault: "Stopped" };
    const outTrays = st.trays.filter(t => !t.seated).map(t => ({ feed: "input", retrieved: "output", reject: "reject" })[t.tray]);
    const warn = st.state === "fault" ? ["The machine stopped itself", st.fault_cause || ""] : st.state === "waiting_for_person" ? ["Needs you", "See Needs attention in the app"] : null;
    return { st: [words[st.state] || st.state, warn ? "warn" : "ok"], job: j ? jobName(j) : st.state === "starting" ? "Starting up…" : "Ready",
      prog: j && j.total ? j.done / j.total : null, lines: j ? [["Done", j.total != null ? `${j.done} of ${j.total}` : `${j.done}`]] : [["Camera", st.camera.calibrated ? "calibrated" : "not calibrated"]],
      warn, now: didWhat(fr) || OPS[fr.op] || fr.op, stored: st.counts.stored, trays: outTrays };
  };

  // ---- you, at the machine ------------------------------------------------------------------------------------------------------
  const hand = [];                                               // card ids, bottom first
  let mishap = "missed";
  let moreOpen = false;                                          // "More you can do" as the visitor left it, over a redraw
  let filter = "", note = "", noteTimer = 0;
  function say(text) { note = text; clearTimeout(noteTimer); noteTimer = setTimeout(() => { note = ""; drawBench(); }, 6000); drawBench(); }
  const count = ids => { const m = new Map(); for (const id of ids) m.set(id, (m.get(id) || 0) + 1); return m; };
  const listOf = (ids, max = 6) => { const m = [...count(ids)]; return m.slice(0, max).map(([id, n]) => (n > 1 ? n + " × " : "") + NAME[id]).join(", ") + (m.length > max ? `, and ${m.length - max} more` : ""); };
  const TRAYS = [["feed", "Feed tray", "left"], ["retrieved", "Retrieved tray", "middle"], ["reject", "Reject tray", "right"]];
  const binder = $("div", { id: "binder" });
  const badges = {};
  let binderFor = null;
  // The binder. With nothing typed: one row a name, the printing a decklist uses (else the name's first), and how many printings
  // the name has. With something typed: every printing of every name it matches, or whose "set number" starts with it ("clb 8").
  const REAL = CARDS.source === "scryfall", BINDER_MAX = 300;
  const thumb = c => CARDS.pictures.small.replace("{id}", c.id).replace("{a}", c.id[0]).replace("{b}", c.id[1]);
  const line = c => `${c.set.toUpperCase()} ${c.number}`;
  const printings = new Map();
  for (const c of CARDS.cards) { if (!printings.has(c.name)) printings.set(c.name, []); printings.get(c.name).push(c); }
  const inDecks = new Set(CARDS.decks.flatMap(d => d.cards.map(([, id]) => id)));
  const lead = [...printings.values()].map(all => all.find(c => inDecks.has(c.id)) || all[0]);
  const leadOf = new Map(lead.map(c => [c.name, c.id]));
  function drawBinder() {                                        // the list is rebuilt only for a new search: it keeps its place otherwise
    const f = filter.trim().toLowerCase(), inHand = count(hand);
    if (binderFor !== f) {
      binderFor = f;
      for (const id of Object.keys(badges)) delete badges[id];
      const found = f ? CARDS.cards.filter(c => c.name.toLowerCase().includes(f) || line(c).toLowerCase().startsWith(f)) : lead;
      const more = found.length - BINDER_MAX;
      binder.replaceChildren(...found.slice(0, BINDER_MAX).map(c => { const n = printings.get(c.name).length; return (
        $("button", { class: "cardrow", title: `Add one to your hand: ${c.name}, ${line(c)}`, onclick: () => { hand.push(c.id); drawBench(); } },
          $("img", { loading: "lazy", src: thumb(c), alt: "", width: 22, height: 31 }), $("span", {}, c.name),
          $("i", {}, line(c) + (!f && n > 1 ? ` · 1 of ${n}` : "")), badges[c.id] = $("b", {}))); }),
        more > 0 ? $("p", { class: "note" }, `…and ${more} more printings: type more of the name.`) : null);
    }
    for (const id of Object.keys(badges)) badges[id].textContent = inHand.get(id) ? "× " + inHand.get(id) : "";
  }
  const filterBox = $("input", { type: "search", placeholder: `Find among ${CARDS.cards.length} printings of ${printings.size} cards`, oninput: e => { filter = e.target.value; drawBinder(); } });
  // A pasted decklist (T-0438). The service's own reader reads it, in the worker (`vm.decklist`): a line that names a set and
  // number the binder has picks that printing, any other the one the binder leads with. The lines that gave no card are listed and
  // stay in the box, to be put right and taken again; the cards of the others are in the hand by then.
  const pasted = $("textarea", { id: "deckText", rows: 6, spellcheck: false, placeholder: "1 Sol Ring\n4 Lightning Bolt (STA) 42", "aria-label": "Decklist" });
  const readBack = $("div", { id: "deckRead", role: "status" });
  const takeList = $("button", { id: "deckTake", onclick: async () => {
    if (!pasted.value.trim()) { readBack.replaceChildren($("p", { class: "note" }, "Paste a decklist first.")); return; }
    takeList.disabled = true;
    const r = await ask({ type: "decklist", text: pasted.value });
    takeList.disabled = false;
    const no = r.refused || r.error || (r.cards ? "" : "The machine is still switching on: try again in a moment.");
    if (no) { readBack.replaceChildren($("p", { class: "said" }, no)); return; }
    let n = 0;
    for (const [count, name, id] of r.cards) for (let k = 0; k < count; k++, n++) hand.push(id || leadOf.get(name));
    pasted.value = r.unread.map(u => u.text).join("\n");
    readBack.replaceChildren($("p", { class: "note" }, `${n} ${n === 1 ? "card" : "cards"} from the list ${n === 1 ? "is" : "are"} in your hand.`),
      r.unread.length ? $("div", { class: "unread" }, $("p", {}, `${r.unread.length} ${r.unread.length === 1 ? "line" : "lines"} gave no card. The binder holds ${printings.size} names, those of the decks above.`),
        $("ul", {}, r.unread.map(u => $("li", {}, `Line ${u.line}: `, $("b", {}, u.text), ` — ${u.why}`)))) : "");
    drawBench();
  } }, "Take these cards");
  const pasteBox = $("details", { class: "fold", id: "paste" }, $("summary", {}, "Paste a decklist"), pasted, $("div", { class: "trayacts" }, takeList), readBack,
    $("p", { class: "note" }, "Moxfield's export, or one card a line. A set and number picks that printing if the binder has it. A maybeboard and tokens are left out, as the app does."));
  let setting = false;                                           // cards are on their way down: the tray is not pushed under them
  const fits = name => Math.min(hand.length, B.trays[name].capacity - B.trays[name].cards.length);      // a list may be more than a tray takes
  async function tray(name, act) {
    if (setting) return;
    if (act === "put") {
      if (!hand.length) return;
      const some = hand.slice(0, fits(name) || undefined);       // a full tray: ask all the same, and be told
      setting = true; drawBench();
      const r = await person("put", { tray: name, cards: some });
      setting = false;
      if (!r.refused && !r.error) hand.splice(0, some.length);
    }
    else if (act === "take") { await person("take", { tray: name }); }
    else await person(act, { tray: name });
    drawBench();
  }
  window.PLAY = { start: null, found: undefined, keeping: null, person, ask, hand, tray, get bench() { return B; }, get status() { return status; }, ready: null, dead: null };
  // The app's "Empty a column" has the retriever parked and waits for hands (or something is in its way, which the first step then says).
  const mayTake = () => !!(B && !B.may_grow && status && status.job && status.job.kind === "empty_column" && status.state === "waiting_for_person");
  let benchSig = "", takeShown = false;
  function drawBench() {
    const sig = JSON.stringify([B && [B.trays, B.cover_open, B.table, B.jams, B.loose, B.dead, B.column_step, B.may_grow, B.rates], hand, note, mishap, setting, keeping, mayTake()]);
    takeShown = mayTake();
    if (ready && hand.length) worker.postMessage({ type: "warm", cards: hand });
    if (sig === benchSig) return;                                // nothing a person could see has changed
    benchSig = sig;
    const out = [];
    out.push($("h2", {}, "You, at the machine"));
    if (note) out.push($("p", { class: "said" }, note));
    if (!B) { bench.replaceChildren(...out, $("p", { class: "note" }, "The machine is being loaded: Python, the service and the twin, into this page.")); return; }
    for (const [name, title, side] of TRAYS) {
      const t = B.trays[name], n = t.cards.length;
      out.push($("div", { class: "tray " + (t.out ? "out" : "") },
        $("div", { class: "trayhead" }, $("b", {}, title), $("span", {}, t.out ? `out · ${n ? n + (n === 1 ? " card" : " cards") + " on it" : "empty"}` : `shut (${side})`),
          $("button", { disabled: setting, onclick: () => tray(name, t.out ? "push" : "pull") }, t.out ? "Push in" : "Pull out")),
        t.out && n ? $("p", { class: "note" }, listOf(t.cards.slice().reverse())) : null,
        t.out ? $("div", { class: "trayacts" },
          $("button", { disabled: !hand.length || setting, onclick: () => tray(name, "put") }, setting ? "Setting them down…" : hand.length ? `Set ${fits(name) > 0 && fits(name) < hand.length ? fits(name) + " of " : ""}your ${hand.length} on it` : "Nothing in your hand"),
          $("button", { disabled: !n, onclick: () => tray(name, "take") }, "Take the cards off")) : null));
    }
    out.push($("h2", {}, `In your hand (${hand.length})`));
    out.push(hand.length ? $("p", { class: "note" }, listOf(hand, 10)) : $("p", { class: "note" }, "Pick cards below, or a whole deck. Then pull the feed tray out and set them on it."));
    if (hand.length) out.push($("div", { class: "trayacts" }, $("button", { onclick: () => { hand.length = 0; drawBench(); } }, "Put them back")));
    if (B.table.length) out.push($("h2", {}, `On the table (${B.table.length})`), $("p", { class: "note" }, listOf(B.table.slice().reverse(), 10)),
      $("div", { class: "trayacts" }, $("button", { onclick: async () => { hand.push(...B.table); await person("clear_table"); drawBench(); } }, "Pick them up"),
        $("button", { onclick: async () => { await person("clear_table"); drawBench(); } }, "Put them away")));
    if (B.may_grow || B.column_step || mayTake()) out.push(columnBox());
    bench.replaceChildren(...out, cardsBox, moreBox(), keptBox());
    drawBinder();
  }
  const cardsBox = $("div", {}, $("h2", {}, "Cards to pick from"),
    $("div", { class: "decks" }, CARDS.decks.map(d => $("button", { title: d.about, onclick: () => { for (const [n, id] of d.cards) for (let k = 0; k < n; k++) hand.push(id); drawBench(); } },
      `${d.title} (${d.cards.reduce((n, c) => n + c[0], 0)})`))),
    pasteBox, filterBox, binder,
    REAL ? [
      $("p", { class: "note" }, `Real printings: every printing of the three decklists' ${printings.size} names in Scryfall's card data (${CARDS.bulk_file}), basic lands from the decks' own sets only. `,
        "Type a name to see its other printings. Your browser loads a card's picture from Scryfall when you pick it; none is kept with this page. ",
        "The camera here reads the picture but not the small print of the collector line, so a card whose reprints share its art is filed by name and listed in the app's Review; one with art of its own is read exactly."),
      $("p", { class: "note legal" }, "Card Catalog's playground is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC. ",
        "Card data and pictures: ", $("a", { href: "https://scryfall.com/", target: "_blank", rel: "noopener" }, "Scryfall"), ", which is not affiliated with this page and has not endorsed it.")]
    : $("p", { class: "note" }, "Stand-in cards: the names are the three decklists in ", $("code", {}, "software/planner_sim/decks"), "; the pictures are drawn and the sets “PLAY” and “PLAY2” are not real ones. ",
        "Eight names have a second printing with the same art: the camera cannot tell the two apart, files the card by name and lists it in the app's Review. ",
        CARDS.why ? `Real printings were not built in: ${CARDS.why}.` : ""));
  function keptBox() {
    return $("div", { id: "kept" }, $("p", { class: "note" }, !keeping ? "" : keeping.on
      ? "This machine is kept in this browser: close the page, and it stands here as you left it when you come back. Closed in the middle of a move, it had a power cut: the service looks for the card."
      : `This machine is not kept when you close the page: ${keeping.why}.`), $("div", { class: "trayacts" }, startOver()));
  }
  // A column going on (T-0440): the six steps of demo/grow.json, one press each, in its own words. Coming off (T-0501): the same six backward.
  function columnBox() {
    const n = B.column_step, off = !B.may_grow, at = GROW[off ? GROW.length - 1 - n : n], step = off ? BACK[at.op] : at;
    return $("div", { id: "column" }, $("h2", {}, n ? `${off ? "Taking a column off" : "Adding a column"}: ${n} of ${GROW.length} done` : off ? "Take the column off" : "Add a column"),
      $("p", { class: "note" }, n ? step.say + "." : off ? "The app has emptied column 3 and the retriever waits in the tower. Leave the power on and take the end cap off. “Leave it on” in the app ends it instead."
        : "This is the starter, two columns wide. In the app: More, Columns, Add a column. The retriever drives into the tower and waits; then take the end cap off."),
      n || off ? null : $("p", { class: "note" }, "These two do not come off: columns 1 and 2 are the machine, with the lift tower beside them and the control board in the base. Only a column added to them does."),
      $("div", { class: "trayacts" }, $("button", { id: "columnStep", onclick: () => person(off ? "column_off" : "column", { step: at.op }) }, step.title),
        n === 1 ? $("button", { onclick: () => person("close_cover") }, "Put the end cap back as it was") : null));
  }
  const percent = p => `${+(100 * p).toFixed(3)} %`;
  function ratesBox() {
    const now = window.PLAY_RATES.find(r => r.key === B.rates);
    return $("div", { id: "rates" }, $("p", { class: "note" }, "How often things go wrong by themselves:"),
      $("div", { class: "trayacts" }, $("select", { "aria-label": "How often things go wrong by themselves", onchange: e => person("rates", { key: e.target.value }) },
        window.PLAY_RATES.map(r => $("option", { value: r.key, selected: r === now }, r.title)))),
      $("p", { class: "note" }, now.about),
      now.rates.length ? $("ul", { class: "note" }, now.rates.map(([, p, what, tag]) => $("li", {}, `${percent(p)} ${what} `, $("span", { class: "tag" }, tag)))) : null);
  }
  function moreBox() {
    const jams = Object.keys(B.jams);
    return $("details", { class: "fold", open: !!(moreOpen || B.cover_open && !B.column_step || jams.length || B.loose.length) }, $("summary", { onclick: e => { moreOpen = !e.target.parentElement.open; } }, "More you can do"),
      B.column_step ? null : $("div", { class: "trayacts" }, $("button", { onclick: async () => { await person(B.cover_open ? "close_cover" : "open_cover"); } }, B.cover_open ? "Put the lid back" : "Lift a lid")),
      $("p", { class: "note" }, B.cover_open ? "A cover is off: the machine holds still until every cover is back." : "Any lid or back cover: the machine cannot tell which was lifted."),
      jams.map(pid => $("div", { class: "trayacts" },
        $("button", { onclick: () => person("clear_jam", { pocket: +pid, to: "top" }) }, `Push the stuck card onto pocket ${pid}'s pile`),
        $("button", { onclick: () => person("clear_jam", { pocket: +pid, to: "out" }) }, "Take it out"))),
      B.loose.length ? $("div", { class: "trayacts" }, $("button", { onclick: () => person("take_loose") }, `Take out the card lying loose inside (${listOf(B.loose, 2)})`)) : null,
      $("div", { class: "trayacts" },
        $("select", { onchange: e => { mishap = e.target.value; } }, [["missed", "The next pick comes up empty"], ["double", "The next pick takes two cards"], ["jam", "The next card sticks in a pocket's opening"], ["blocked", "The next card stops on a pocket's edge"], ["unseated", "The next tray pushed in does not latch"]]
          .map(([v, t]) => $("option", { value: v, selected: v === mishap }, t))),
        $("button", { onclick: async () => { const r = await person("next", { fault: mishap }); if (!r.refused) say("Arranged. It happens at the next chance."); } }, "Make it happen")),
      $("p", { class: "note" }, "Not something hands do: it tells the twin what goes wrong next, so you can see what the machine and the app make of it."),
      ratesBox(),
      $("div", { class: "trayacts" }, $("button", { onclick: async () => { const r = await person("power_cut"); if (!r.refused) say("The power was cut and is back. The service starts again: it homes, counts its columns and looks for what was in the air."); } }, "Pull the plug, and put it back")),
      $("p", { class: "note" }, "A card on the cup falls where the head was. What the machine knows is what it had written to its memory card by then."),
      B.may_grow ? null : $("p", { class: "note" }, "This wall is as wide as the picture is drawn, so no column goes on here until one has come off: in the app, More, Columns, Empty a column, and then your hands here. If the app is waiting for a new one, “Do not add a column” there lets the retriever go."),
      $("p", { class: "note" }, "Leave this machine and switch on another: ", MACHINES.map((m, n) => [n ? " · " : "", $("a", { href: addressOf(m.key), onclick: e => { if (e.button || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); leaveFor(m.key); } }, m.title.toLowerCase())]), "."));
  }
  // A click on a tray in the picture pulls it out or pushes it in; any other part shows what it is, as in the walk-through.
  const showPart = show;
  show = obj => {
    const pid = obj && Object.keys(trays).find(id => trays[id].mesh === obj), role = pid && byId[pid].role;
    const name = { input: "feed", output: "retrieved", reject: "reject" }[role];
    if (name && B) tray(name, B.trays[name].out ? "push" : "pull"); else showPart(obj);
  };
  drawBench();
})();
