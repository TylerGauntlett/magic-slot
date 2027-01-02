// Card Catalog's app (ICD-04). One file, no build step, nothing fetched from outside the machine: the Pi serves these three files
// and answers under /api/v1. The screens are the wireframes' (wireframes.html, T-0076); the words on them are the service's where it
// sends words (`message`, `reason`), and this file's where ICD-04 sends a code.
"use strict";
(() => {
  const BASE = "/api/v1";
  // The playground (demo/play) runs the service inside the page and hands in its own way to reach it; everywhere else, HTTP.
  const bridge = (() => { try { return window.parent !== window && window.parent.cardCatalogBridge; } catch { return null; } })();
  const http = bridge || window.fetch.bind(window);
  const MACHINE = new URLSearchParams(location.search).get("screen") === "machine";      // the 5-inch screen on the tower (ADR-0025)
  if (MACHINE) document.documentElement.classList.add("machine");

  const S = { status: null, attention: [], reach: null, pull: load("pull", []), deckName: "", estimate: null, estimateErr: null,
              mode: "list", decklist: "", q: "", rows: null, sub: null, lastIntake: null, busy: false,
              ticks: {}, fixQ: "", fixRows: null, fixCount: 0, fixPick: null,
              ask: null, refused: null, lastWall: null, lastCal: null, sure: null, waits: load("waits", []) };
  const known = new Map();                        // scryfall_id -> {name, set, collector_number}, from every answer that had them
  const know = list => { for (const p of list || []) known.set(p.scryfall_id, p); };
  function load(k, d) { try { return JSON.parse(localStorage.getItem("cc." + k)) ?? d; } catch { return d; } }
  function save(k, v) { try { localStorage.setItem("cc." + k, JSON.stringify(v)); } catch { /* a private window: the list lives as long as the page */ } }

  async function api(method, path, body) {
    let r;
    try {
      r = await http(BASE + path, body === undefined ? { method } : { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    } catch (err) { return { ok: false, status: 0, data: { error: "unreachable", message: "Can't reach the machine's software." } }; }
    let data = null;
    try { data = await r.json(); } catch { /* 202 with no body */ }
    return { ok: r.ok, status: r.status, data };
  }

  // ---- words ---------------------------------------------------------------------------------------------------------------
  const num = n => Number(n).toLocaleString("en-US");
  const plural = (n, one, many) => `${num(n)} ${n === 1 ? one : many || one + "s"}`;
  const clock = iso => { const d = new Date(iso); return isNaN(d) ? "" : d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }); };
  function about(seconds) {
    if (seconds == null) return "";
    if (seconds < 90) return `about ${Math.max(5, Math.round(seconds / 5) * 5)} s`;
    if (seconds < 5400) return `about ${Math.round(seconds / 60)} min`;
    const h = seconds / 3600;
    return `about ${h < 10 ? h.toFixed(1).replace(".0", "") : Math.round(h)} h` + (h >= 6 ? ": overnight" : "");
  }
  const STATE = { starting: ["Starting", "quiet"], idle: ["Idle", ""], running: ["Running", ""], waiting_for_person: ["Needs you", "warn"],
                  tray_open: ["Tray out", "warn"], fault: ["Stopped", "bad"] };
  const KIND = { intake: "Adding cards", retrieve: "Retrieving cards", calibrate: "Calibrating", add_column: "Adding a column",
                 check_columns: "Checking the columns", empty_column: "Emptying a column", reverify: "Checking a pocket", tidy: "Putting waiting cards back" };
  const ENDED = { finished: "finished", cancelled: "stopped", failed: "did not finish" };
  const TRAY = { feed: "Feed", retrieved: "Retrieved", reject: "Reject" };
  const WHICH = { feed: "left", retrieved: "middle", reject: "right" };
  const FAULT = { stopped: "Stop now was pressed. Everything is off, the suction pump too.", home_failed: "Finding home failed.", switch_failed: "A switch did not answer as expected.",
                  recovery_failed: "It could not pick up where it left off.", link_lost: "The motion controller did not answer.",
                  sensor_failed: "A sensor could not be read.", cancelled: "A command was cut off.", shutdown: "The motion controller shut itself down.",
                  wall_count: "The columns could not be counted." };
  const LOOK = {                                  // what to look at (ICD-04 2c): one for each cause, in the wireframes' words
    home_failed: "Lift the lift tower's lid and take out anything in the way. Only if the retriever stands half out of the tower with its arm about 10 cm below the rim, slide it in by hand: turn the threaded rod beside its post until the arm stops against the bin above, turn it back a quarter turn, and slide the post gently into the tower until it stops. Never slide it before that: the cup may be down in a pocket. If it does not move, leave it: the user manual, chapter 8, says what to do when the retriever stands half out of the lift tower. Anywhere else, or with the arm at the very top, do not slide it. Put the lid back.",
    recovery_failed: "Lift the tower's lid, look for a card or a cable in the way, and put the lid back. If this comes back, press and hold Stop now (under More), then try again from there: that restarts the controller. A card on the cup drops, and the machine looks for it. If it still comes back, turn the machine off and on.",
    link_lost: "Check that the 24 V plug is in, at the left end of the lift tower, and press the button. If this comes back, pull that plug, wait ten seconds, put it back and press the button again. A card on the cup drops when you pull it. If it still comes back, the USB cable between the Pi and the controller board may be loose. Its end at the board is under column 2, which has to be opened with a hex key: the user manual, chapters 19 to 21, says how.",
    shutdown: "Check that the 24 V plug is in, at the left end of the lift tower, and press the button. That restarts the controller, which can take a minute and a half. If this comes back, pull that plug, wait ten seconds, put it back and press the button again. A card that was being carried drops, and the machine looks for it. If it still comes back, the USB cable between the Pi and the controller board may be loose. Its end at the board is under column 2, which has to be opened with a hex key: the user manual, chapters 19 to 21, says how. Only if the words above name a variable file, no plug or cable helps: that file has to be moved on the Pi first.",
    switch_failed: "Lift the lift tower's lid. Check that the cup moves up and down freely on its spring and that its wire is plugged in. Put the lid back.",
    sensor_failed: "Press the button: the machine tries again. If this comes back, a cable may be loose: the user manual, chapter 8, says which plugs at the Pi can be reached. Pull both plugs of the machine before you reach in.",
    stopped: "Make sure that nobody's hands are in the machine and every cover is on, then press the button: the machine finds home. If a card was being carried it has dropped, and the machine asks you to look for it after that. The stopped job does not start again by itself.",
    wall_count: "Check that the end cap is on and every column is pushed up against the one before. If you took a column off while the power was off, put it back.",
    cancelled: "Nothing is wrong with the machine: press the button and it goes on." };
  const SENSOR = { vacuum: "the vacuum sensor", camera: "the camera", tray_switch: "a tray switch" };         // `detail.sensor`
  const PICTURE_SIZE = "Its cable is fine: its pictures have changed size. Press the button: a card on the cup goes to the reject tray unread. Then calibrate the camera again.";
  const CAMERA = {                                // why the camera is not calibrated (`camera.why`, ICD-04 2.1)
    not_taken: "The camera has not been calibrated yet.", unreadable: "The camera's calibration file is missing or damaged.",
    picture_size: "The camera's pictures have changed size since it was calibrated.", settings: "The camera's settings have changed since it was calibrated" };
  const PLACE = "The place of the photo station was measured again since the camera was calibrated.";
  const CHANGED = {                               // `camera.changed`: a setting by its name, the station by its sentence
    px_per_mm: "picture scale", exposure_us: "exposure", gain: "brightness", lens_position: "focus",
    level_offset_mm: "The height of the photo station was measured again since the camera was calibrated.", station_dx_mm: PLACE, station_dy_mm: PLACE };
  const CAUSE = { height_mismatch: "Two touches of its pile disagreed.", jam: "A card was stuck in its opening.", obstructed: "Something is in its opening.",
                  pick_failed: "A pick there failed three times.", spread: "Its pile reads uneven.", fault: "The machine stopped while working in it.",
                  user: "You said it was disturbed.", wall_changed: "The wall was changed around it.", reverify_stopped: "A check of it was stopped." };
  const CHOICE = { pushed_in: "Pushed it onto the pile", taken_out: "Took it out", looked: "I've looked", pocket_is_right: "The pocket is right",
                   reverify: "Check it", took_all: "I took them all", put_back: "I put them back", nothing_moved: "Nothing was moved",
                   cards_touched: "Cards were touched", fault_cleared: "I've looked: try again" };
  function cameraWhy(c) {
    if (c.why !== "settings") return CAMERA[c.why] || "";
    const all = c.changed || [], station = k => /^(level|station)_/.test(k), set = all.filter(k => !station(k)).map(k => CHANGED[k] || k);
    const moved = all.filter(station).sort().pop();                   // "station_…" after "level_…": the place says it for both
    return [set.length ? `${CAMERA.settings}: ${set.join(", ")}.` : moved ? "" : CAMERA.settings + ".", moved && CHANGED[moved]].filter(Boolean).join(" ");
  }
  function faultWords(d) {                        // what happened, what the machine itself said, what to look at: a paragraph each
    const said = (d.message || "").split("\n").map(l => l.trim()).find(Boolean), sensor = d.cause === "sensor_failed" && SENSOR[d.sensor];
    const size = d.sensor === "camera" && S.status && S.status.camera.why === "picture_size";
    return [sensor ? `A sensor could not be read: ${sensor}.` : FAULT[d.cause], said, size ? PICTURE_SIZE : LOOK[d.cause],
      d.card_held && "A card is still held on the cup: leave it there.", "Nothing moves until you press the button."].filter(Boolean);
  }
  function where(w) {
    if (!w) return "";
    const parts = [];
    if (w.level != null) parts.push(w.level ? "Top level" : "Bottom level");
    parts.push(`column ${w.column + 1}`);
    if (w.k != null) parts.push(["left-hand", "middle", "right-hand"][w.k] + " pocket");
    if (w.row != null) parts.push(w.row ? "front row" : "back row");
    return parts.join(" · ");
  }
  function untilChecked(n) { return n === 1 ? "until the pocket that is not trusted is checked" : `until the ${n} pockets that are not trusted are checked`; }
  function doubted(d) {                           // ICD-04 2b, "When a card may be fed in again"
    const twice = "Fed in before that, one could be counted twice.";
    if (!d.tray) return ["Pocket not trusted", [`${d.cards != null ? plural(d.cards, "card") + ". " : ""}${CAUSE[d.cause] || ""} Its cards are not retrievable until it is checked.`,
      d.cards && `If you hold cards that came out of the machine, keep them until this pocket is checked. ${twice}`].filter(Boolean), "warn"];
    return [`Check the ${TRAY[d.tray].toLowerCase()} tray`, [`${CAUSE[d.cause] || ""} The machine lists ${plural(d.cards, "card")} on this tray. If that is not what lies there, take every card off and push the tray in. Then say it is right.`,
      d.check_first && `Keep the cards you take off ${untilChecked(d.check_first)}. ${twice}`].filter(Boolean), "warn"];
  }
  function coverStep(cover) {                     // the service says which cover (ICD-04 2b, "Where to look"); never worked out here
    return cover.kind === "lid" ? `Lift off the lid over column ${cover.column + 1}, counted from the lift tower (magnets hold it)`
      : `Turn the machine so that you can reach behind it, and lift off the back cover behind column ${cover.column + 1}, counted from the lift tower (magnets hold it)`;
  }
  function attn(item) {                           // [title, what to do, tone]
    const d = item.detail || {}, tray = d.tray && TRAY[d.tray].toLowerCase(), cover = item.cover;
    switch (item.kind) {
      case "jam": return ["A card is stuck", cover ? `${coverStep(cover)}. Push the card flat onto the pile or take it out, and put that cover back. Then say which.`
        : "Push the card flat onto the pile or take it out. Put back every cover you took off and push every tray in. Then say which.", "warn"];
      case "loose_card": return ["A card was dropped", [`The vacuum was lost while a card was being carried${tray ? ` to the ${tray} tray. It is most likely lying on top of the cards there. If not, pull that tray out and look in its bay, under and behind where the tray sits.` : "."}`,
        `${tray ? "Not there either? " : ""}${cover ? coverStep(cover) + "." : "Look inside for it."} Look on top of the pocket walls, in the trough along the bottom and at the foot of the lift tower. The retriever slides aside by hand. Put back every cover you took off.`,
        `${d.check_first ? `Another card may lie with it. Keep what you find ${untilChecked(d.check_first)}, then put it on the feed tray.` : "If you find it, put it on the feed tray with your next stack."}`], "warn"];
      case "suspect_pocket": return doubted(d);
      case "tray_open": return [`Push the ${tray} tray in`, "The machine is holding a card over it and sets it down once the tray is shut.", "warn"];
      case "retrieved_tray_not_empty": return ["Cards are still on the retrieved tray", `${d.cards_estimate != null ? "About " + plural(d.cards_estimate, "card") + ". " : ""}Take every card and push the tray in, or say you put them back.`, "warn"];
      case "reject_tray_not_empty": return ["Cards are still on the reject tray", "Take every card and push the tray in, or say you put them back.", "warn"];
      case "cover_open": return ["A cover was lifted", "The job is paused. Put every cover back, then say whether any cards were touched.", "warn"];
      case "add_column": return ["Add the column now", "The retriever is parked out of the way. Leave the power on. The machine starts to move by itself once the end cap is back on.", "warn"];
      case "take_column_off": return [`Column ${d.column + 1} can come off`, `Column ${d.column + 1} is empty, and the retriever is parked out of the way. Leave the power on. Take off the end cap, then column ${d.column + 1}, and push the end cap back on. The machine starts to move by itself once the end cap is on.`, "warn"];
      case "column_missing": {                    // ICD-04 2b, "The words of the two items"
        if (d.ask_which.length) return ["Which column did you take off?", "The machine counts one column fewer but cannot tell which one went. Columns count from the lift tower.", "warn"];
        const n = d.absent.length, one = n === 1, fewer = `The wall has ${one ? "one column" : ["", "", "two", "three"][n] + " columns"} fewer`;
        return [one ? "A column is off" : "Columns are off", d.cards ? `${fewer}, and ${plural(d.cards, "card")} ${d.cards === 1 ? "is" : "are"} in the ${one ? "column that is" : "columns that are"} off. Put ${one ? "it" : "them"} back at the right-hand end to use ${d.cards === 1 ? "it" : "them"}.`
          : `${fewer}. No cards were in ${one ? "it. Is it" : "them. Are they"} coming back?`, "warn"];
      }
      case "fault": return [d.cause === "stopped" ? "The machine is stopped" : "The machine stopped itself", faultWords(d), "bad"];
      default: return [item.kind, "", "warn"];
    }
  }

  const STEP = { base: "Push the new base onto the pins of the last one", bins: "Set its two bins on it, one above the other", frame: "Press its rail and post on, and screw its strut down",
                 lid: "Put its lid and its back cover on" };           // `add_column`'s steps (ICD-04 2b); the cap comes first and last
  const LOOP = "Check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before. If all are, a wire or a contact may be broken: the user manual, chapter 8, says how to find it.";
  const LOST = { track_stalled: "The cart got stuck on its way, so the machine no longer knows exactly where its pockets are.",
                 track_not_found: "The cart could not find its home switch, so the machine no longer knows exactly where its pockets are." };
  const LOST_WAITS = "Look along the track for what stopped it: a card, a cable, a loose part. Then press Calibrate the wall.";
  const LOST_RUNS = "It is measuring them again. This takes up to 30 minutes, and your cards stay where they are.";
  const COLUMN = { ready: "ready", uncalibrated: "not checked yet", absent: "off the wall" };
  const WALL_JOBS = ["add_column", "empty_column", "check_columns"];
  const WAITED_FOR = ["jam", "loose_card", "cover_open", "tray_open", "fault"];       // the prompts that refuse a job (ICD-04 section 1)
  const WALL_ASKS = ["add_column", "take_column_off", "column_missing"];             // what the Columns screen itself asks
  const MOST = 4;                                 // columns a wall can have (ADR-0027 section 4)

  // ---- tiny DOM ------------------------------------------------------------------------------------------------------------
  function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") el.className = v; else if (k.startsWith("on")) el.addEventListener(k.slice(2), v); else if (k in el && k !== "list") el[k] = v; else el.setAttribute(k, v);
    }
    for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    return el;
  }
  const kv = (k, v, href) => h(href ? "a" : "div", { class: "kv", href }, h("span", {}, k), h("span", {}, v));
  const card = (cls, title, ...kids) => h("section", { class: "card " + (cls || "") }, title && h("h2", {}, title), kids);
  const bar = f => h("div", { class: "bar" }, h("i", { style: `width:${Math.round(100 * Math.max(0, Math.min(1, f)))}%` }));
  let toastTimer = 0;
  function toast(text) { const t = document.getElementById("toast"); t.textContent = text; t.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => t.hidden = true, 4500); }
  async function act(button, method, path, body, then) {                 // a button that asks the machine for something
    if (button) button.disabled = true;
    const r = await api(method, path, body);
    if (button) button.disabled = false;
    if (!r.ok) toast(r.data && r.data.message || "The machine did not take that.");
    await refresh();
    if (r.ok && then) then(r.data);
    return r;
  }
  // The machine's own picture of a card, at the address the service gave (ICD-04 2f). A tap shows it large: the line at the card's bottom
  // left is small. In the playground no server is behind an address, so the picture is asked for and kept as long as the page.
  const pictures = new Map();
  function photo(url, of, cls = "", none = null) {
    if (!url) return none;
    const img = h("img", { alt: `The machine's picture of ${of}` }), b = h("button", { class: "photo " + cls, title: "Show it large", onclick: () => large(img) }, img);
    img.addEventListener("error", () => none ? b.replaceWith(none) : b.remove());
    if (!bridge) img.src = url;
    else {
      if (!pictures.has(url)) pictures.set(url, http(url, { method: "GET" }).then(r => r.ok ? r.blob() : null).then(x => x && URL.createObjectURL(x)).catch(() => null));
      pictures.get(url).then(at => { if (at) img.src = at; else { pictures.delete(url); img.dispatchEvent(new Event("error")); } });
    }
    return b;
  }
  const small = () => { const l = document.getElementById("large"); if (l) l.remove(); };
  function large(img) { small(); document.body.append(h("button", { id: "large", onclick: small }, h("img", { src: img.src, alt: img.alt }), h("span", {}, "Tap to close"))); }
  let holding = false;
  function holdButton(label, cls, fire) {                               // Stop now: a press held for a second (wireframes, "Two ways to stop")
    let t = 0;
    const b = h("button", { class: "hold " + cls }, h("i"), label, h("small", {}, "hold 1 s"));
    const up = () => { clearTimeout(t); b.classList.remove("down"); if (holding) { holding = false; paint(); } };
    b.addEventListener("pointerdown", () => { holding = true; b.classList.add("down"); t = setTimeout(() => { up(); fire(b); }, 1000); });
    for (const e of ["pointerup", "pointerleave", "pointercancel"]) b.addEventListener(e, up);
    return b;
  }

  // ---- what the machine says: /events where it is served, else asked for every second ------------------------------------------
  async function refresh() {
    const r = await api("GET", "/status");
    S.reach = r.ok;
    if (r.ok) {
      S.status = r.data;
      const need = r.data.counts.attention > 0 || ["waiting_for_person", "fault"].includes(r.data.state);
      if (need || S.attention.length) { const a = await api("GET", "/attention"); if (a.ok) S.attention = a.data.items; }
    }
    paint();
  }
  function live() {
    let timer = setInterval(refresh, 1000);
    if (bridge || !window.EventSource) return;
    const es = new EventSource(BASE + "/events");
    es.addEventListener("status", e => { clearInterval(timer); timer = 0; S.reach = true; S.status = JSON.parse(e.data); api("GET", "/attention").then(a => { if (a.ok) S.attention = a.data.items; paint(); }); paint(); });
    es.addEventListener("job_progress", e => { const j = JSON.parse(e.data); if (S.status && S.status.job && S.status.job.job_id === j.job_id) { S.status.job = j; paint(); } });
    es.onerror = () => { if (!timer) timer = setInterval(refresh, 1000); };
  }

  // ---- screens -------------------------------------------------------------------------------------------------------------
  const tab = () => (location.hash.slice(1).split("/")[0] || "home");
  const arg = () => location.hash.slice(1).split("/").slice(1).join("/");
  const go = to => { location.hash = to; };
  const traysShut = st => st.trays.every(t => t.seated);
  function trayWords(t) {
    if (t.state === "open") return "out";
    if (t.state === "ready_to_empty") return `ready to empty: ${t.cards_estimate != null ? plural(t.cards_estimate, "card") : "cards"}`;
    if (t.state === "holding") return t.cards_estimate ? `shut · about ${plural(t.cards_estimate, "card")}` : t.tray === "feed" ? "shut" : "shut · holding cards";
    return "shut · empty";
  }
  const parked = j => S.attention.find(i => ["add_column", "take_column_off"].includes(i.kind) && i.job_id === j.job_id);
  const leaveWords = j => { const i = parked(j); return i && (i.kind === "add_column" ? "Do not add a column" : "Leave it on"); };
  const bin = j => `column ${j.column + 1}, ${j.level ? "top" : "bottom"} level`;
  const doing = j => j.what === "camera" ? "Calibrating the camera" : j.what === "bin" ? "Calibrating " + bin(j) : j.what === "full" ? "Calibrating the wall"
    : j.kind === "empty_column" && j.column != null ? `Emptying column ${j.column + 1}` : KIND[j.kind] || j.kind;       // a whole `Job`; `last_job` has only its kind
  const jobWords = j => `One job at a time: ${doing(j).toLowerCase()}`;
  function lostCard(st) {                         // every pocket's calibration counts as lost (ICD-04 2a, `calibration_lost`)
    const l = st.wall.calibration_lost;
    if (!l) return null;
    const why = notNow(st);
    return card("warn", "The machine lost its place", h("p", {}, LOST[l.cause]), h("p", {}, l.waits_for_person ? LOST_WAITS : LOST_RUNS),
      l.waits_for_person && [h("p", { class: "note" }, "Before you press it: every cover on, the three trays empty and pushed in."), calibrateWall(why)]);
  }
  const calibrateWall = why => h("button", { disabled: !!why, onclick: e => act(e.target, "POST", "/jobs", { kind: "calibrate", what: "full" }, () => go("home")) }, why || "Calibrate the wall");
  // Why a job that changes or measures the wall cannot start now, as far as /status tells (ICD-04 section 1, in its order).
  function notNow(st) {
    const tray = st.trays.find(t => !t.seated);
    return st.job ? jobWords(st.job) : st.state === "fault" ? "The machine has stopped: see Needs attention" : st.state === "starting" ? "Starting up"
      : S.attention.some(i => WAITED_FOR.includes(i.kind)) ? "Answer what needs attention first" : S.attention.some(i => ["add_column", "take_column_off"].includes(i.kind)) ? "Finish changing the wall first"
      : st.covers.closed === false ? "Put every cover and the end cap on first" : tray ? `Shut the ${tray.tray} tray` : null;
  }
  const stopNow = () => holdButton("Stop now", "bad", b => act(b, "POST", "/stop"));
  function jobCard(st, stop = MACHINE) {
    const j = st.job;
    const title = j.kind === "retrieve" && j.total ? `Retrieving ${plural(j.total, "card")}` : doing(j);
    const paused = j.state === "waiting_for_person";
    const rows = [];
    if (j.kind === "intake") {
      rows.push(kv("Filed", num(j.results.filter(r => r.placed === "pocket").length)));
      if (j.feed_estimate != null) rows.push(kv("Left on the feed tray", `about ${num(j.feed_estimate)}`));
      const unsure = j.results.filter(r => r.outcome === "name_only").length, rej = j.results.filter(r => r.placed === "reject_tray").length;
      if (unsure) rows.push(kv("To review (printing not certain)", num(unsure)));
      if (rej) rows.push(kv("In the reject tray", num(rej)));
    } else if (j.total != null) {
      rows.push(kv(j.kind === "retrieve" ? "In the retrieved tray" : "Done", `${num(j.done)} of ${num(j.total)}`), bar(j.total ? j.done / j.total : 0));
    }
    if (j.seconds_left != null) rows.push(kv("Time left", about(j.seconds_left)));
    return card("", [title, " ", h("small", {}, `· ${paused ? "paused" : "started " + clock(j.started_at)}`)], rows,
      h("div", { class: "two" },
        h("button", { class: "ghost", onclick: e => act(e.target, "POST", `/jobs/${j.job_id}/cancel`) }, leaveWords(j) || "Stop after this card"),
        stop && stopNow()));
  }
  function lastJobLine(st) {
    const j = st.last_job;
    return j ? h("p", { class: "note" }, `Last: ${(KIND[j.kind] || j.kind).toLowerCase()} · ${ENDED[j.state] || j.state} ${clock(j.ended_at)}`) : null;
  }
  function home(st) {
    const out = [];
    if (st.state === "starting") out.push(card("", "Starting up…", h("p", {}, "Finding home and counting the columns."), h("p", { class: "note" }, "Keep the covers on while the machine starts.")));
    out.push(lostCard(st));
    if (st.job) out.push(jobCard(st, false));
    const ended = calibrated(st);
    out.push(ended);
    const ready = st.trays.find(t => t.tray === "retrieved" && t.state === "ready_to_empty");
    if (ready && !st.job && !ended) out.push(card("ok", `Ready: ${ready.cards_estimate != null ? plural(ready.cards_estimate, "card") : "cards"} in the retrieved tray`,
      h("p", {}, "Pull the middle tray out, take every card, push it back in.")));
    if (!st.camera.calibrated && !st.job && st.state !== "starting") out.push(card("warn", cameraTitle(st), h("p", {}, cameraWhy(st.camera)),
      h("p", {}, "It has to see five cards before the machine can read any. They come back on the retrieved tray. Bringing cards out still works."),
      h("a", { class: "btn", href: "#add" }, "Set it up")));
    const cap = st.wall.capacity;
    out.push(card("", "In the machine",
      kv("Cards stored", `${num(st.counts.stored)} of ${num(cap.cards)}`),
      kv("Out in decks", num(st.counts.checked_out), "#decks"),
      st.counts.missing ? kv("Missing", num(st.counts.missing), "#decks") : null,
      kv("Waiting for review", num(st.counts.review), "#review"),
      kv("Pockets not trusted", st.pockets.suspect ? num(st.pockets.suspect) : "no pocket in doubt", "#wall")));
    out.push(card("", "Trays", st.trays.map(t => kv(`${TRAY[t.tray]} (${WHICH[t.tray]})`, trayWords(t))),
      st.covers.closed === false ? kv("Covers", "one is off") : null));
    if (!st.job) out.push(lastJobLine(st));
    if (MACHINE) out.push(h("div", { class: "foot" }, stopNow()));      // at all times (ADR-0025 decision 4), and always in sight
    return out;
  }

  // ---- calibrating (wireframes, "Calibrate the camera"; ICD-04 2.1 and 2d) -----------------------------------------------------------
  const cameraTitle = st => st.camera.why === "not_taken" ? "First: calibrate the camera" : "Calibrate the camera again";
  function calibrateCamera(st, then) {
    const why = notNow(st) || (st.trays.some(t => t.tray === "retrieved" && t.state === "ready_to_empty") ? "Empty the retrieved tray first" : null);
    return h("button", { disabled: !!why, onclick: e => act(e.target, "POST", "/jobs", { kind: "calibrate", what: "camera" },
      () => { if (then) then(); }) }, why || "Calibrate the camera");
  }
  function calibrated(st) {                       // how the last job ended, if it was a calibration: until another job starts
    const j = S.lastCal, last = st.last_job;
    if (!j || !last || st.job || j.job_id !== last.job_id) return null;
    const camera = j.what === "camera";
    if (j.state === "finished") return camera ? card("ok", "The camera is calibrated", h("p", {}, (st.trays.some(t => t.tray === "retrieved" && t.state === "ready_to_empty") ? "Take the five cards off the retrieved tray. " : "") + "To file those cards, put them on the feed tray and add them.")) : null;
    return card("warn", camera ? "The camera was not calibrated" : `The calibration of ${j.what === "bin" ? bin(j) : "the wall"} did not finish`,
      h("p", {}, j.message || (j.state === "cancelled" ? "It was stopped." : j.stopped_because === "retrieved_tray_full" ? "Cards lie on the retrieved tray." : FAULT[j.fault_cause || j.stopped_because] || "It ended early.")),
      camera && h("p", { class: "note" }, "Take any cards off the retrieved tray before you start again. An earlier calibration that still worked is kept."),
      tab() === "home" && h("a", { class: "btn ghost", href: camera && !st.camera.calibrated ? "#add" : "#setup" }, "Try again"));
  }

  function add(st) {
    const j = st.job, out = [];
    if (j && (j.kind === "intake" || j.kind === "calibrate")) return [jobCard(st), j.kind === "intake" ? h("p", { class: "note" }, "You can leave: the machine stops by itself when the feed tray is empty.")
      : j.what === "camera" && h("p", { class: "note" }, "The machine holds each card over the camera, then sets it down on the retrieved tray. These cards are not filed.")];
    out.push(calibrated(st));
    const shut = traysShut(st), busy = !!j || st.state === "starting";
    const why = busy ? (j ? jobWords(j) : "The machine is starting") : !shut ? `Shut the ${st.trays.find(t => !t.seated).tray} tray` : null;
    const steps = h("ol", { class: "steps" },
      h("li", {}, "Pull the feed tray out (the left of the three trays)."),
      h("li", {}, st.camera.calibrated ? "Put up to 100 cards on it." : "Put at least five cards on it."),
      h("li", {}, "Push the tray in until it clicks."));
    const trays = h("p", { class: "note" }, st.trays.map(t => `${TRAY[t.tray]}: ${t.seated ? "shut ✓" : "out"}`).join(" · "));
    if (!st.camera.calibrated) {
      out.push(card("warn", cameraTitle(st), h("p", {}, cameraWhy(st.camera)),
        h("p", {}, "The machine holds five different cards over the camera to learn where a card sits in the picture. It files none of them: they come back on the retrieved tray."),
        steps, trays, calibrateCamera(st)));
      return out;
    }
    out.push(card("", "Add cards", steps, trays,
      h("button", { disabled: !!why, onclick: e => act(e.target, "POST", "/jobs", { kind: "intake" }) }, why || "Start adding"),
      h("p", { class: "note" }, "Cards it cannot read go to the reject tray. Cards it can read but whose exact printing is unsure are filed and listed under Review.")));
    const last = S.lastIntake;
    if (last) {
      const filed = last.results.filter(r => r.placed === "pocket").length, rej = last.results.filter(r => r.placed === "reject_tray").length;
      out.push(card("", ["Last time ", h("small", {}, `· ${ENDED[last.state] || last.state} ${clock(last.ended_at)}`)],
        kv("Cards filed", num(filed)), kv("Identified exactly", num(last.results.filter(r => r.outcome === "exact" && r.placed === "pocket").length)),
        kv("Filed, printing to pick (Review)", num(last.results.filter(r => r.outcome === "name_only").length)), kv("In the reject tray", num(rej)),
        last.message && h("p", { class: "note" }, last.message)));
    }
    return out;
  }

  let searchTimer = 0;
  async function doSearch() {
    const q = S.q.trim();
    if (!q) { S.rows = null; paint(); return; }
    const r = await api("GET", "/cards?q=" + encodeURIComponent(q));
    if (q !== S.q.trim()) return;
    if (r.ok) know(r.data.rows);
    S.rows = r.ok ? r.data.rows : []; S.rowsAll = r.ok ? r.data.count : 0; S.rowsNext = r.ok && r.data.next; S.searchErr = r.ok ? null : r.data && r.data.message;
    paint();
  }
  async function moreRows(button) {               // the next page (ICD-04 2.1, "Pages")
    button.disabled = true;
    const q = S.q.trim(), next = S.rowsNext, r = await api("GET", `/cards?q=${encodeURIComponent(q)}&after=${encodeURIComponent(next)}`);
    if (q !== S.q.trim() || next !== S.rowsNext) return;
    if (!r.ok) { button.disabled = false; toast(r.data && r.data.message || "Can't reach the machine's software."); return; }
    know(r.data.rows);
    S.rows = [...S.rows, ...r.data.rows]; S.rowsAll = r.data.count; S.rowsNext = r.data.next; paint();
  }
  function pullAdd(row) {
    const at = S.pull.find(p => p.scryfall_id === row.scryfall_id);
    if (at) at.count++; else S.pull.push({ scryfall_id: row.scryfall_id, name: row.name, set: row.set, collector_number: row.collector_number, count: 1 });
    save("pull", S.pull); S.estimate = null; toast(`${row.name} is on the pull list (${S.pull.reduce((n, p) => n + p.count, 0)})`); paint();
  }
  function printing(row) { return `${String(row.set).toUpperCase()} · ${row.collector_number}`; }
  function search() {
    const box = h("input", { type: "search", placeholder: "A card's name", value: S.q, id: "q", autocomplete: "off",
      oninput: e => { S.q = e.target.value; clearTimeout(searchTimer); searchTimer = setTimeout(doSearch, 250); } });
    const out = [box];
    if (S.rows == null) out.push(h("p", { class: "note", style: "margin-top:10px" }, "Type a part of a name. Searching moves nothing."));
    else if (!S.rows.length) out.push(h("p", { class: "note", style: "margin-top:10px" }, S.searchErr || "No card of that name is in the catalog."));
    else {
      const by = new Map();
      for (const r of S.rows) (by.get(r.name) || by.set(r.name, []).get(r.name)).push(r);
      for (const [name, rows] of by) out.push(card("", name, rows.map(r => {
        const counts = [`${r.in_machine} in`, r.checked_out && `${r.checked_out} out`, r.missing && `${r.missing} missing`, r.not_retrievable && `${r.not_retrievable} not retrievable until checked`].filter(Boolean).join(" · ");
        return h("div", { class: "row" },
          h("a", { href: `#copies/${r.scryfall_id}`, style: "flex:1;color:inherit;text-decoration:none" }, r.printing_sure ? printing(r) : `one of ${r.printings_possible} printings (not reviewed)`, h("span", { class: "sub" }, counts)),
          h("button", { class: "small ghost", disabled: !(r.in_machine - r.not_retrievable > 0), onclick: () => pullAdd(r) }, "Add to pull list"));
      })));
      if (S.rowsNext) out.push(h("p", { class: "note" }, `${num(S.rows.length)} of ${num(S.rowsAll)} printings are shown. More letters make the list shorter.`),
        h("button", { class: "ghost", onclick: e => moreRows(e.target) }, "Show more"));
    }
    return out;
  }
  function copies() {
    const d = S.sub, to = h("button", { class: "back", onclick: () => go("search") }, "‹ Search");
    if (!d) return [to, h("p", { class: "note" }, d === false ? "No copy of this printing is in the catalog any more." : "…")];
    const name = (known.get(arg()) || {}).name || "this card", gone = c => c.place === "missing" || c.place === "checked_out";
    const place = c => c.place === "pocket" ? `in the machine · pocket ${c.pocket_id}` : c.place === "checked_out" ? "out in a deck" : c.place === "missing" ? "missing" : c.place === "retrieved_tray" ? "on the retrieved tray" : "on the reject tray";
    const how = { exact: "identified exactly", name_only: "name certain, printing not", user: "corrected by you", none: "not read" };
    return [to,
      card("", `${plural(d.copies.length, "copy", "copies")} of this printing`, d.copies.map((c, i) => [h("div", { class: "row" }, photo(c.photo_url, `copy ${i + 1}`, "thumb"), h("span", { style: "flex:1" }, `Copy ${i + 1} · ${place(c)}`, h("span", { class: "sub" }, how[c.outcome] || c.outcome)),
        gone(c) && offButton(c.card_id), h("button", { class: "small ghost", onclick: () => go("correct/" + c.card_id) }, "Correct it")), gone(c) && offAsk(c.card_id, `copy ${i + 1} of ${name}`)]),
        h("p", { class: "note" }, "Correct it: when the card is another printing, or another card, than the catalog says. Nothing moves."))];
  }

  // ---- a card that is gone for good: only one that is out or missing, asked once (ICD-04 `write_off`) ---------------------------------
  const offButton = id => S.sure !== "off-" + id && h("button", { class: "small ghost", onclick: () => { S.sure = "off-" + id; paint(); } }, "Write off");
  function offAsk(id, name) {
    if (S.sure !== "off-" + id) return null;
    const yes = async e => {
      const r = await act(e.target, "POST", `/cards/${id}/write_off`);
      S.sure = null;
      if (r.ok) toast(`Written off: ${name}.`);
      if (S.q.trim()) doSearch();
      openQuiet(tab());                                             // also after a refusal: the card is somewhere else than this list says
    };
    return h("div", { class: "asks" }, h("b", {}, `Write off ${name}?`), h("p", {}, "Do this when you will not get the card back. It leaves the catalog for good, and nothing moves. If it is ever fed in again, it is added as a new card."),
      h("div", { class: "two" }, h("button", { class: "ghost", onclick: () => { S.sure = null; paint(); } }, "Keep it"), h("button", { class: "bad", onclick: yes }, "Yes, write it off")));
  }

  // ---- which card is it really? #correct/<card_id>, from a copy or from Review -------------------------------------------------
  let fixTimer = 0, fixFrom = "";
  async function fixSearch() {
    const q = S.fixQ.trim(), at = location.hash;
    const r = q ? await api("GET", "/printings?q=" + encodeURIComponent(q)) : null;
    if (q !== S.fixQ.trim() || at !== location.hash) return;
    if (r && r.ok) know(r.data.rows);
    S.fixRows = r && r.ok ? r.data.rows : null; S.fixCount = r && r.ok ? r.data.count : 0; S.fixErr = r && !r.ok ? r.data && r.data.message || "That could not be looked up." : null;
    paint();
  }
  function fixStart(from) {                       // the hash the person came from: a copy's printing, or Review's guess, names the card
    const [t, id] = from.split("/"), item = t === "review" && S.sub && S.sub.items && S.sub.items.find(i => String(i.card_id) === arg());
    const now = known.get(t === "copies" ? id : item && item.guess);
    const copy = t === "copies" && S.sub && S.sub.copies && S.sub.copies.find(c => String(c.card_id) === arg());
    S.fixPhoto = (item || copy || {}).photo_url || null;
    fixFrom = t === "copies" || t === "review" ? t : "search";
    S.fixSays = now || null; S.fixQ = now ? now.name : ""; S.fixRows = S.fixPick = S.fixErr = null;
  }
  function correct() {
    const p = S.fixPick && known.get(S.fixPick), says = S.fixSays;
    const done = d => { toast(`${d.name} it is. The catalog has your answer.`); go(fixFrom === "copies" ? "copies/" + d.scryfall_id : fixFrom); if (fixFrom === "search") doSearch(); };
    return [h("button", { class: "back", onclick: () => history.back() }, "‹ Back"),
      h("p", {}, says ? ["The catalog says ", h("b", {}, `${says.name} · ${printing(says)}`), ". Which is it really?"] : "Which card is it really?"),
      photo(S.fixPhoto, "this card", "wide"),
      h("input", { type: "search", id: "fixq", placeholder: "A card's name, then its set or number", value: S.fixQ, autocomplete: "off",
        oninput: e => { S.fixQ = e.target.value; S.fixPick = null; clearTimeout(fixTimer); fixTimer = setTimeout(fixSearch, 250); } }),
      S.fixErr && h("p", { class: "note" }, S.fixErr),
      p && card("ok", `${p.name} · ${printing(p)}`, h("button", { onclick: e => act(e.target, "POST", `/cards/${arg()}/identity`, { scryfall_id: p.scryfall_id }, done) }, "Yes, it is this printing")),
      S.fixRows && (S.fixRows.length ? card("", null, S.fixRows.map(r => h("div", { class: "row go", onclick: () => { S.fixPick = r.scryfall_id; paint(); document.getElementById("main").scrollTop = 0; } }, h("span", {}, r.name, h("span", { class: "sub" }, printing(r)))))) : h("p", { class: "note" }, "No printing has this name, set and number.")),
      S.fixRows && S.fixCount > S.fixRows.length && h("p", { class: "note" }, `The first ${S.fixRows.length} of ${num(S.fixCount)}. Add the set's code or the collector number, as printed at the card's bottom left.`),
      h("p", { class: "note" }, "Nothing moves. What the machine first thought is kept in the history.")];
  }

  let estTimer = 0;
  function wantedBody() {
    return S.mode === "paste" ? { kind: "retrieve", decklist: S.decklist } : { kind: "retrieve", wanted: S.pull.map(p => ({ scryfall_id: p.scryfall_id, count: p.count })) };
  }
  async function estimate() {
    const body = wantedBody();
    if (S.mode === "paste" ? !S.decklist.trim() : !S.pull.length) { S.estimate = S.estimateErr = null; paint(); return; }
    const r = await api("POST", "/jobs/estimate", body);
    S.estimate = r.ok ? r.data : null; S.estimateErr = r.ok ? null : r.data;
    paint();
  }
  const later = () => { clearTimeout(estTimer); estTimer = setTimeout(estimate, 500); };
  function retrieve(st) {
    const j = st.job, out = [];
    if (j && j.kind === "retrieve") return [jobCard(st), h("p", { class: "note" }, "The retrieved tray holds the cards; the machine tells you when it is ready to pull.")];
    const ready = st.trays.find(t => t.tray === "retrieved" && t.state === "ready_to_empty");
    if (ready) out.push(card("ok", `Ready: ${ready.cards_estimate != null ? plural(ready.cards_estimate, "card") : "cards"} in the retrieved tray`,
      h("p", {}, "Pull the middle tray out, take every card, push it back in. When it closes empty, the cards are marked as out.")));
    const n = S.pull.reduce((k, p) => k + p.count, 0);
    out.push(h("div", { class: "seg" },
      h("button", { class: S.mode === "list" ? "on" : "", onclick: () => { S.mode = "list"; S.estimate = S.estimateErr = null; paint(); estimate(); } }, `Pull list (${n})`),
      !MACHINE && h("button", { class: S.mode === "paste" ? "on" : "", onclick: () => { S.mode = "paste"; S.estimate = S.estimateErr = null; paint(); estimate(); } }, "Paste a decklist")));
    if (S.mode === "paste") out.push(h("textarea", { id: "decklist", placeholder: "1 Sol Ring\n1 Arcane Signet\n…", value: S.decklist, oninput: e => { S.decklist = e.target.value; later(); } }));
    else if (!S.pull.length) out.push(h("p", { class: "note" }, "Nothing on the pull list. Find cards under Search and add them", MACHINE ? "; to paste a decklist, use your phone." : ", or paste a decklist."));
    else out.push(card("", null, S.pull.map((p, i) => h("div", { class: "row" },
      h("span", {}, p.name, h("span", { class: "sub" }, `${printing(p)}${p.count > 1 ? " · × " + p.count : ""}`)),
      h("button", { class: "x", "aria-label": "Take off the list", onclick: () => { S.pull.splice(i, 1); save("pull", S.pull); paint(); estimate(); } }, "✕")))));
    out.push(h("input", { type: "text", id: "deck", placeholder: "Deck name (optional)", value: S.deckName, oninput: e => { S.deckName = e.target.value; }, style: "margin:2px 0 10px" }));
    const e = S.estimate;
    if (S.estimateErr) {
      const lines = S.estimateErr.detail && S.estimateErr.detail.lines;
      out.push(card("bad", S.estimateErr.message || "That list cannot be read.", lines && lines.slice(0, 8).map(l => h("p", { class: "note" }, `Line ${l.line}: ${l.text} — ${l.why}`))));
    }
    if (e) {
      const why = { checked_out: "out in a deck", missing: "missing", not_retrievable: "in a pocket not trusted", not_connected: "in a column that is off" };
      out.push(card("", "Estimate", kv("Cards to bring out", num(e.cards)), kv("Card moves (digging included)", num(e.moves)), kv("Time", about(e.seconds)),
        e.already_on_tray.length ? kv("Already on the retrieved tray", num(e.already_on_tray.length)) : null,
        e.unavailable.map(u => kv(`${u.name}${u.count > 1 ? " × " + u.count : ""}`, why[u.reason] || u.reason)),
        e.not_owned.length ? h("p", { class: "note" }, `Not owned: ${e.not_owned.map(o => (o.count > 1 ? o.count + " " : "") + o.name).join(", ")}`) : null));
      const shut = traysShut(st), why2 = j ? jobWords(j) : !shut ? `Shut the ${st.trays.find(t => !t.seated).tray} tray` : !e.cards ? "None of these can be brought out" : null;
      out.push(h("button", { disabled: !!why2, onclick: ev => act(ev.target, "POST", "/jobs", { ...wantedBody(), ...(S.deckName.trim() ? { deck_name: S.deckName.trim() } : {}) },
        () => { if (S.mode === "list") { S.pull = []; save("pull", S.pull); } else S.decklist = ""; S.estimate = null; }) }, why2 || `Start: bring out ${plural(e.cards, "card")}`));
    }
    return out;
  }

  const answer = (item, body, then) => e => act(e.target, "POST", `/attention/${encodeURIComponent(item.id)}`, body, then);
  const waitsFor = item => S.waits.includes(item.id);                 // a person said the column comes back: nothing to do until then
  function columnButtons(item) {                  // `column_missing` (ICD-04 2b): which one first, then whether it is gone
    const d = item.detail, one = d.absent.length === 1, them = one ? "it" : "them";
    const back = h("button", { class: d.cards && !d.ask_which.length ? "" : "ghost", onclick: answer(item, { choice: "put_back" }, () => { S.waits = [item.id]; save("waits", S.waits); S.sure = null; paint(); }) }, `I will put ${them} back`);
    if (d.ask_which.length) return [d.ask_which.map(c => h("button", { onclick: answer(item, { choice: "taken", column: c }) }, `Column ${c + 1}`)), back];
    const gone = { choice: "gone" }, done = () => { S.sure = null; };
    if (S.sure === item.id && d.cards) return [h("p", {}, h("b", {}, `${plural(d.cards, "card")} will be listed as missing.`)),
      h("button", { class: "bad", onclick: answer(item, gone, done) }, `Yes, list ${d.cards === 1 ? "it" : "them"} as missing`), h("button", { class: "ghost", onclick: () => { S.sure = null; paint(); } }, "Go back")];
    const off = h("button", { class: d.cards ? "ghost" : "", onclick: d.cards ? () => { S.sure = item.id; paint(); } : answer(item, gone, done) }, `${one ? "It is" : "They are"} not coming back`);
    return waitsFor(item) ? [h("p", { class: "note" }, `You said you will put ${them} back. This closes when the machine counts ${them} again.`), off] : d.cards ? [back, off] : [off, back];
  }
  function wallSteps(st, item) {                  // the retriever is parked: what to do, whether the wall is open, and the way out
    const last = item.detail.steps.length - 1;
    return [item.kind === "add_column" && h("ol", { class: "steps" }, item.detail.steps.map((s, i) => h("li", {}, s !== "cap" ? STEP[s] || s : i === last ? "Push the end cap back on" : "Take off the end cap"))),
      st.covers.closed === false ? [h("p", {}, h("b", {}, "The wall is open.")), h("p", { class: "note" }, "If this stays when you are done: still open. " + LOOP)] : h("p", {}, h("b", {}, "The wall is closed.")),
      item.job_id && h("button", { class: "ghost", onclick: e => act(e.target, "POST", `/jobs/${item.job_id}/cancel`) }, item.kind === "add_column" ? "Do not add a column" : "Leave it on")];
  }
  function attnCard(st, item) {
    const [title, what, tone] = attn(item), d = item.detail || {}, wall = ["add_column", "take_column_off"].includes(item.kind);
    return card(tone, title, item.where && h("p", {}, h("b", {}, where(item.where))), [what].flat().map(p => h("p", {}, p)),
      wall ? wallSteps(st, item) : item.kind === "column_missing" ? columnButtons(item)
        : item.choices.map(c => h("button", { class: c === item.choices[0] ? "" : "ghost", onclick: answer(item, { choice: c }) },
          (c === "pocket_is_right" && d.tray ? "The tray is right" : CHOICE[c]) + (c === "reverify" && d.reverify_seconds ? ` (${about(d.reverify_seconds)})` : ""))),
      item.job_id && item.kind !== "fault" && !wall && h("p", { class: "note" }, "The job carries on once this is answered."));
  }
  function attention(st) {
    if (!S.attention.length) return [h("div", { class: "center" }, h("b", {}, "Nothing needs you"), "The machine asks here when it does.")];
    return S.attention.map(item => attnCard(st, item));
  }

  // ---- the wall grows and shrinks (R10, ADR-0027): #columns ------------------------------------------------------------------------
  const seen = st => JSON.stringify([st.state, st.covers.closed, st.trays.map(t => t.seated), st.job && st.job.job_id, st.wall.columns]);
  function refusedCard(st) {                      // a start the machine refused, in ICD-04 section 1's words, until something changes
    const r = S.refused;
    if (!r || r.at !== seen(st)) return null;
    const d = r.data.detail || {}, link = (to, label) => h("a", { class: "btn ghost", href: "#" + to }, label), lost = st.wall.calibration_lost;
    const [title, text, ...ways] = {
      busy: d.job ? [jobWords(d.job), `${num(d.job.done)}${d.job.total != null ? " of " + num(d.job.total) : ""} done.`] : [st.state === "starting" ? "Starting up" : r.data.message],
      tray_open: [`Shut the ${d.tray} tray`],
      cover_open: ["Put the cover back", LOOP],
      needs_attention: ["The machine needs you first", null, link("attention", "Needs attention")],
      machine_fault: ["The machine has stopped", FAULT[d.cause], link("attention", "Needs attention")],
      wall_full: ["The machine is full", "The column's cards do not fit in the other columns. Nothing has moved.", link("retrieve", "Retrieve"), !MACHINE && link("export", "Export"), st.wall.columns < MOST && h("button", { class: "ghost", onclick: () => ask({ kind: "add_column" }) }, "Add a column")],
      wall_changing: ["Finish adding the column first", r.data.message],
      wall_uncalibrated: ["Calibrate the wall first", lost ? `${LOST[lost.cause]} ${LOST_WAITS}` : r.data.message, calibrateWall(null)],
    }[r.data.error] || [r.data.message || "The machine did not take that."];
    return card("warn", title, text && h("p", {}, text), ways);
  }
  function ask(what) { S.ask = what; S.refused = null; paint(); const m = document.getElementById("main"); if (what) m.scrollTop = 0; }
  async function startWall(button, body) {
    button.disabled = true;
    const r = await api("POST", "/jobs", body);
    S.ask = null;
    await refresh();
    S.refused = r.ok || !S.status ? null : { data: r.data || {}, at: seen(S.status) };
    paint();
  }
  function askCard(why) {                         // once more before the machine moves
    const a = S.ask, no = h("button", { class: "ghost", onclick: () => ask(null) }, "Not now");
    const yes = (label, body) => h("button", { disabled: !!why, onclick: e => startWall(e.target, body) }, why || label);
    const open = "Leave the power on, keep every cover on and your hands out until the screen says what to do.";
    if (a.kind === "add_column") return card("warn", "Add a column?", h("p", {}, "The retriever drives into the lift tower and waits there. Then this screen says what to put on. Have the new column made up on a table first."),
      h("p", { class: "note" }, open), yes("Start: park the retriever", { kind: "add_column" }), no);
    if (a.column == null) return card("warn", "Which column?", h("p", {}, "Columns count from the lift tower. Take the last one if you can: the others then stay where they are."),
      a.from.map(c => h("button", { class: "ghost", onclick: () => ask({ ...a, column: c.column }) }, `Column ${c.column + 1} · ${plural(c.cards, "card")}`)), no);
    const c = a.from.find(x => x.column === a.column);
    return card("warn", `Empty column ${a.column + 1}?`, h("p", {}, c.cards ? `Its ${plural(c.cards, "card")} ${c.cards === 1 ? "goes" : "go"} to other pockets first. Then the retriever parks in the lift tower, and the column can come off.` : "It holds no cards. The retriever parks in the lift tower, and then the column can come off."),
      h("p", { class: "note" }, open), yes(`Start: empty column ${a.column + 1}`, { kind: "empty_column", column: a.column }), no);
  }
  function columns(st) {
    const w = st.wall, j = st.job, why = notNow(st), from = w.column_states.filter(c => c.column >= 2 && c.state === "ready");
    const unchecked = w.column_states.filter(c => c.state === "uncalibrated"), mine = S.attention.filter(i => WALL_ASKS.includes(i.kind));
    const last = S.lastWall, out = [back("more", "More"), refusedCard(st)];
    out.push(mine.map(i => attnCard(st, i)));
    if (j && !parked(j)) out.push(jobCard(st));
    if (S.ask && !j) return [out, askCard(why)];
    out.push(card("", "The wall", kv("Columns", w.counted ? `${w.columns} of ${MOST}` : "not counted"), kv("Closed", st.covers.closed === false ? "no: it is open" : st.covers.closed ? "yes" : "not known"),
      w.column_states.map(c => kv(`Column ${c.column + 1}`, `${COLUMN[c.state]} · ${plural(c.cards, "card")}`)), kv("Room for", `${num(w.capacity.cards)} cards`),
      kv("Pockets for cards", num(w.capacity.storage_pockets))));
    if (last && !j) out.push(card(last.state === "failed" ? "warn" : "", ["Last time ", h("small", {}, `· ${KIND[last.kind].toLowerCase()} · ${ENDED[last.state]} ${clock(last.ended_at)}`)],
      last.kind !== "empty_column" && last.results.map(r => h("p", {}, `Column ${r.column + 1} is ${COLUMN[r.state] || r.state}.`)), last.message ? h("p", {}, last.message) : last.stopped_because === "wall_full" && h("p", {}, "The machine is full: the column's other cards do not fit elsewhere.")));
    if (unchecked.length && !j) out.push(card("warn", `${unchecked.map(c => `Column ${c.column + 1}`).join(" and ")}: not checked yet`, h("p", {}, "Nothing is filed there until the machine has checked it. Look into it for a card, a tool or a loose piece, and put its covers back on."),
      h("button", { disabled: !!why, onclick: e => startWall(e.target, { kind: "check_columns" }) }, why || "Check the column again")));
    const full = w.columns >= MOST ? "Four columns is the most" : null, none = !from.length;
    out.push(card("", "Change the wall", h("button", { class: "ghost", disabled: !!(why || full), onclick: () => ask({ kind: "add_column" }) }, "Add a column"),
      h("button", { class: "ghost", disabled: !!why || none, onclick: () => ask({ kind: "empty_column", from }) }, "Empty a column"),
      st.covers.closed === false && !mine.length && h("p", { class: "note" }, LOOP),
      why ? h("p", {}, why + ".") : full && h("p", {}, full + "."), h("p", { class: "note" }, none ? "Only a column you added comes off: columns 1 and 2 are the machine. It must be checked first." : "Empty a column before you take it off: its cards go to other pockets first.")));
    return out;
  }
  function more(st) {
    const v = st.version;
    return [card("", null,
      kv("Needs attention", num(S.attention.length), "#attention"), kv("Decks and missing cards", num(st.counts.checked_out + st.counts.missing), "#decks"),
      kv("Review", num(st.counts.review), "#review"), !MACHINE && kv("Export", "", "#export"), kv("Wall map and pockets", `${num(st.pockets.storage)} pockets`, "#wall"),
      kv("Columns", `${st.wall.columns}${st.wall.counted ? "" : " (not counted)"}`, "#columns"),
      kv("Calibrate", st.camera.calibrated ? "camera ✓" : "camera not yet", "#setup"), kv("The machine's screen", `dark after ${lasts(st.screen_dim_after_s)}`, "#screen"), kv("What it has done", "", "#jobs")),
      card("", "This machine", kv("Room for", `${num(st.wall.capacity.cards)} cards`),
        kv("Card data", st.card_data.loaded ? `${num(st.card_data.printings)} printings · ${st.card_data.date || ""}` : "none"), kv("Software", v.service),
        h("p", { class: "note" }, st.card_data.loaded ? "Newer card data comes with a newer release of the machine's software. The user manual, chapter 10, says how to put it on."
          : "Without card data the machine cannot name a card. The setup guide, chapter 6, says how to put it on.")),
      stopNow(),
      h("p", { class: "note" }, "Stop now switches everything off at once, pump included: a card being carried drops. The everyday stop is “Stop after this card” on Home.")];
  }
  const back = (to, label) => h("button", { class: "back", onclick: () => go(to) }, `‹ ${label}`);
  function deck(d) {                              // #decks/<id>, or #decks/none: the cards out with no deck
    if (!d) return [back("decks", "Decks"), h("p", { class: "note" }, d === false ? "None of its cards is out any more." : "…")];
    return [back("decks", "Decks"), card("", [d.name, " ", h("small", {}, `· ${plural(d.copies.length, "card")} out since ${new Date(d.out_since).toLocaleDateString()}`)],
      d.copies.map(c => { const p = known.get(c.scryfall_id), sure = p && c.outcome !== "name_only"; return [h("div", { class: "row" }, h("span", {}, p ? p.name : "A card never read",
        p && h("span", { class: "sub" }, sure ? printing(p) : "printing not reviewed")), offButton(c.card_id)), offAsk(c.card_id, sure ? `${p.name} (${printing(p)})` : p ? p.name : "a card never read")]; }),
      h("p", { class: "note" }, "Write off: for a card you lost, sold or gave away. The others stay on this list until they come back through the feed tray."))];
  }
  function decks() {
    const d = S.sub;
    if (arg() && (!d || d.copies)) return deck(d);
    if (!d) return [back("more", "More"), h("p", { class: "note" }, "…")];
    const names = Object.fromEntries((d.printing_list || []).map(p => [p.scryfall_id, p]));
    const out = [back("more", "More")];
    if (!d.decks.length && !d.missing_cards.length) out.push(h("div", { class: "center" }, h("b", {}, "No cards are out"), "Cards you take from the retrieved tray are listed here until they come back through the feed tray."));
    for (const k of d.decks) out.push(card("", [k.name || "No deck", " ", h("small", {}, `· ${plural(k.cards, "card")} · out since ${new Date(k.out_since).toLocaleDateString()}`)],
      h("a", { class: "row go", href: "#decks/" + (k.deck_id == null ? "none" : k.deck_id), style: "color:inherit;text-decoration:none" }, "Its cards"),
      h("p", { class: "note" }, "To return it: put the cards on the feed tray and press Add. Each card is matched to the copy that went out.")));
    if (d.missing_cards.length) out.push(card("warn", `Missing: ${plural(d.missing_cards.length, "card")}`, h("p", { class: "note" }, "Lost inside the machine and not found yet. If you find one, put it on the feed tray: it goes back to its own record."),
      d.missing_cards.map(m => { const name = m.name || (names[m.scryfall_id] || {}).name; return [h("div", { class: "row" }, h("span", {}, name || "A card never read", h("span", { class: "sub" }, `last in pocket ${m.last_pocket}`)), offButton(m.card_id)),
        offAsk(m.card_id, name || "a card never read")]; })));
    return out;
  }
  function review() {
    const d = S.sub;
    if (!d) return [back("more", "More"), h("p", { class: "note" }, "…")];
    if (!d.count) return [back("more", "More"), h("div", { class: "center" }, h("b", {}, "Nothing to review"), "Cards whose printing the camera was not sure of are listed here.")];
    const shown = d.items.slice(0, REVIEWED), open = shown.filter(i => i.candidates.length), ticked = open.filter(i => S.ticks[i.card_id]);
    const tick = (i, id) => { if (S.ticks[i.card_id] === id) delete S.ticks[i.card_id]; else S.ticks[i.card_id] = id; paint(); };
    const choice = (i, id) => { const p = known.get(id), on = S.ticks[i.card_id] === id;
      return h("button", { class: "small" + (on ? "" : " ghost"), ariaPressed: String(on), onclick: () => tick(i, id) }, `${on ? "✓ " : ""}${p ? printing(p) : id}`, id === i.guess && h("small", {}, " best guess")); };
    const out = [back("more", "More"), h("p", { class: "note" }, `${plural(d.count, "card")} to review${d.count > shown.length ? `; the oldest ${shown.length} are shown` : ""}. Compare the machine's picture with the printings, tap the right one, then confirm. Tap a picture to see it large. Leaving one is fine: it can be retrieved by name without its printing.`)];
    for (const i of shown) out.push(card("", (known.get(i.guess) || {}).name || "A card the camera could not read", h("div", { class: "beside" }, photo(i.photo_url, (known.get(i.guess) || {}).name || "a card it could not read", "", h("div", { class: "photo none" }, "The machine has no picture of this card")),
      h("div", {}, h("p", { class: "note" }, i.reason), h("div", { class: "choices" }, i.candidates.map(id => choice(i, id)), h("button", { class: "small ghost", onclick: () => go("correct/" + i.card_id) }, i.outcome === "none" ? "Say which card it is" : "Another card"))))));
    if (open.length) out.push(h("div", { class: "foot" },
      ticked.length < open.length && h("button", { class: "ghost", onclick: () => { for (const i of open) S.ticks[i.card_id] = S.ticks[i.card_id] || i.guess; paint(); } }, "Tick the best guess of the others"),
      h("button", { disabled: !ticked.length, onclick: async e => {
        const n = ticked.length, r = await act(e.target, "POST", "/review", { answers: ticked.map(i => ({ card_id: i.card_id, scryfall_id: S.ticks[i.card_id] })) });
        if (r.ok) { S.ticks = {}; toast(`${plural(n, "card")} confirmed.`); }
        openQuiet("review"); } }, ticked.length ? `Confirm ${plural(ticked.length, "card")}` : "Nothing ticked yet")));
    return out;
  }
  async function saveFile(button, path, name) {      // through `http`, not a link: in the playground there is no server behind a link
    button.disabled = true;
    try {
      const r = await http(BASE + path, { method: "GET" });
      if (!r.ok) { const e = await r.json().catch(() => null); toast(e && e.message || "The file could not be made."); return; }
      const url = URL.createObjectURL(await r.blob());
      h("a", { href: url, download: name }).click();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch { toast("Can't reach the machine's software."); } finally { button.disabled = false; }
  }
  function exports() {
    const d = S.sub, slug = s => s.normalize("NFKD").replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase().slice(0, 60);
    const two = (query, name) => h("div", { class: "two" },
      h("button", { class: "ghost", onclick: e => saveFile(e.target, "/export/moxfield.csv" + query, name + ".csv") }, "Moxfield CSV"),
      h("button", { class: "ghost", onclick: e => saveFile(e.target, "/export/decklist.txt" + query, name + ".txt") }, "Plain list"));
    return [back("more", "More"), card("", "The whole collection", two("", "card-catalog"),
      h("p", { class: "note" }, "Every card in the machine and out in decks. A card whose printing is not reviewed is written by its name only; missing cards and cards the camera could not read are left out.")),
      d && d.decks.filter(k => k.deck_id != null).map(k => card("", [k.name, " ", h("small", {}, `· ${plural(k.cards, "card")} out`)], two("?deck_id=" + k.deck_id, slug(k.name) || "deck-" + k.deck_id))),
      h("p", { class: "note" }, "Import the CSV on moxfield.com yourself: the machine never logs in anywhere. It does not track condition or language, so every row says Near Mint and English.")];
  }
  function wall(st) {
    const d = S.sub;
    if (!d) return [back("more", "More"), h("p", { class: "note" }, "…")];
    const cols = Math.max(...d.items.map(p => p.column * 3 + p.k)) + 1, cap = 100, sel = S.selPocket && d.items.find(p => p.pocket_id === S.selPocket);
    const letter = { input: "F", output: "R", reject: "X", scratch: "S" };
    const grid = level => h("div", { class: "wall", style: `grid-template-columns:repeat(${cols},1fr)` }, [0, 1].flatMap(row => Array.from({ length: cols }, (_, c) => {
      const p = d.items.find(x => x.level === level && x.row === row && x.column * 3 + x.k === c);
      if (!p) return h("div", { class: "absent", title: "photo station" }, "⎚");
      return h("div", { class: `${p.state === "ok" ? "" : p.state} ${S.selPocket === p.pocket_id ? "sel" : ""}`, onclick: () => { S.selPocket = p.pocket_id; paint(); } },
        h("i", { style: `height:${Math.min(100, p.count / cap * 100)}%` }), h("b", {}, letter[p.role] || (p.count || "")));
    })));
    return [back("more", "More"), card("", "Wall map", h("p", { class: "note" }, "Top level (back row above, front row below)"), grid(1), h("p", { class: "note" }, "Bottom level"), grid(0),
      h("p", { class: "note" }, "A number is how many cards the catalog has there. F, R, X: the feed, retrieved and reject trays; S: scratch pockets the machine digs onto; ⎚: the photo station.")),
      sel && card(sel.state === "suspect" ? "warn" : "", `Pocket ${sel.pocket_id}`, kv("Where", where(sel)), kv("Use", sel.role), kv("Cards", num(sel.count)), kv("State", sel.state === "ok" ? "trusted" : sel.state),
        sel.state === "ok" && sel.role !== "input" && h("button", { class: "ghost", onclick: e => act(e.target, "POST", `/pockets/${sel.pocket_id}/suspect`, undefined, () => open("wall")) }, "I disturbed this pocket: stop trusting it"))];
  }
  function setup(st) {
    const why = notNow(st), wall = "Before you press it: every cover on, the three trays empty and pushed in.";
    if (S.ask && S.ask.kind === "bin") return [back("more", "More"), card("", "Which bin?", h("p", {}, "Columns count from the lift tower. The retriever touches that bin's pockets only."),
      h("p", { class: "note" }, "If the bin at the photo station moved, calibrate the whole wall instead: this does not measure the photo station again."), h("p", { class: "note" }, wall), why && h("p", {}, why + "."),
      S.ask.columns.flatMap(c => [1, 0].map(level => h("button", { class: "ghost", disabled: !!why, onclick: e => act(e.target, "POST", "/jobs", { kind: "calibrate", what: "bin", column: c, level }, () => go("home")) },
        `Column ${c + 1} · ${level ? "top" : "bottom"} level`))), h("button", { class: "ghost", onclick: () => ask(null) }, "Not now"))];
    const ready = st.wall.column_states.filter(c => c.state === "ready").map(c => c.column);
    return [back("more", "More"), calibrated(st),
      card("", "Camera", kv("Calibrated", st.camera.calibrated ? `${new Date(st.camera.taken_at).toLocaleDateString()} ✓` : "no"), !st.camera.calibrated && h("p", {}, cameraWhy(st.camera)),
        h("p", { class: "note" }, "Take every card off the retrieved tray, and put at least five different cards on the feed tray. They come back on the retrieved tray. Calibrate the wall first if you have not: doing that afterwards can undo this."),
        calibrateCamera(st, () => go("home"))),
      card("", "Columns and levels", h("p", { class: "note" }, "The retriever touches every pocket to learn where it is. Do it after building or moving the machine. If you only took out or changed one bin, that bin is enough."), h("p", { class: "note" }, wall),
        h("button", { class: "ghost", disabled: !!why, onclick: e => act(e.target, "POST", "/jobs", { kind: "calibrate", what: "full" }, () => go("home")) }, why || "Calibrate the whole wall"),
        h("button", { class: "ghost", disabled: !!why || !ready.length, onclick: () => ask({ kind: "bin", columns: ready }) }, "Calibrate one bin"))];
  }
  const DIMS = [30, 60, 120, 300, 600, 1800, 3600];                  // s; ICD-04 `Settings` takes 30 to 3600
  const lasts = s => s % 60 ? `${s} s` : s % 3600 ? `${s / 60} min` : plural(s / 3600, "hour");
  function screenTime(st) {
    const now = st.screen_dim_after_s, all = [...new Set([...DIMS, now])].sort((a, b) => a - b);
    return [back("more", "More"), card("", "Goes dark after", h("p", { class: "note" }, "How long the screen on the machine stays bright when nobody touches it. Your phone is not changed."),
      h("div", { class: "choices" }, all.map(s => h("button", { class: "small" + (s === now ? "" : " ghost"), ariaPressed: String(s === now), onclick: e => act(e.target, "PUT", "/settings", { screen_dim_after_s: s }) }, (s === now ? "✓ " : "") + lasts(s)))),
      h("p", { class: "note" }, "A touch wakes it and does nothing else. It also wakes when the machine needs you, when a tray is pulled out and when a job ends."))];
  }
  function jobsList() {
    const d = S.sub;
    if (!d) return [back("more", "More"), h("p", { class: "note" }, "…")];
    return [back("more", "More"), card("", "What it has done", d.jobs.length ? d.jobs.map(j => h("div", { class: "row" },
      h("span", {}, doing(j), h("span", { class: "sub" }, j.message || (j.total != null ? `${num(j.done)} of ${num(j.total)}` : j.done ? plural(j.done, "card") : ""))),
      h("span", { class: "n" }, `${ENDED[j.state] || j.state}`, h("br"), clock(j.ended_at || j.started_at)))) : h("p", { class: "note" }, "Nothing yet."))];
  }

  const SUB = { copies: () => "/printings/" + arg() + "/copies", decks: () => "/decks" + (arg() && "/" + arg()), review: () => "/review?limit=" + REVIEWED, wall: () => "/pockets", jobs: () => "/jobs?limit=30", export: () => "/decks" };
  const REVIEWED = 20;                            // cards on one Review screen: a phone draws them at once, a person does no more in one go [assumed]
  const CALIBRATES = ["home", "add", "setup"];    // the screens that say how a calibration ended
  async function lastCalibration() {
    const last = S.status && S.status.last_job;
    if (!last || last.kind !== "calibrate" || S.lastCal && S.lastCal.job_id === last.job_id) return;
    const r = await api("GET", "/jobs/" + encodeURIComponent(last.job_id));
    if (r.ok) { S.lastCal = r.data; paint(); }
  }
  async function open(t) {
    S.sub = null;
    if (SUB[t]) { const at = location.hash, r = await api("GET", SUB[t]()); if (location.hash === at) { if (r.ok) know(r.data.printing_list); S.sub = r.ok ? r.data : false; paint(); } }
    if (t === "correct") fixSearch();
    if (t === "add") { const r = await api("GET", "/jobs?limit=20"); if (r.ok) { S.lastIntake = r.data.jobs.find(j => j.kind === "intake" && j.ended_at) || null; paint(); } }
    if (CALIBRATES.includes(t)) lastCalibration();
    if (t === "columns") { const r = await api("GET", "/jobs?limit=20"); if (r.ok) { S.lastWall = r.data.jobs.find(j => WALL_JOBS.includes(j.kind) && j.ended_at) || null; paint(); } }
    if (t === "retrieve") estimate();
  }
  const SCREENS = { home, add, search, retrieve, more, attention, copies, decks, review, wall, columns, setup, screen: screenTime, jobs: jobsList, correct, export: exports };
  const TITLE = { home: "Card Catalog", add: "Add cards", search: "Search", retrieve: "Retrieve", more: "More", attention: "Needs attention", copies: "Copies",
                  decks: "Decks", review: "Review", wall: "Wall map", columns: "Columns", setup: "Calibrate", screen: "The machine's screen", jobs: "History", correct: "Correct a card", export: "Export" };
  const UNDER = { attention: "more", decks: "more", review: "more", wall: "more", columns: "more", setup: "more", screen: "more", jobs: "more", export: "more", copies: "search", correct: "search" };

  let lastJobEnd = null, lastSig = "";
  function paint() {
    if (holding) return;                                               // a press being held is not painted over
    const st = S.status, t = SCREENS[tab()] ? tab() : "home", main = document.getElementById("main");
    document.getElementById("title").textContent = TITLE[t];
    for (const a of document.querySelectorAll("#tabs a")) a.classList.toggle("on", a.dataset.tab === (UNDER[t] || t));
    const pill = document.getElementById("pill"), banner = document.getElementById("banner"), barred = !banner.hidden;
    if (!st) {
      pill.textContent = S.reach === false ? "No answer" : "…"; pill.className = "pill quiet"; banner.hidden = true;
      lastSig = "";
      main.replaceChildren(S.reach === false ? h("div", { class: "center" }, h("b", {}, "Can't reach the machine's software"), "The app keeps trying every second. Nothing is moving.") : h("div", { class: "center" }, "…"));
      return;
    }
    const [word, tone] = S.reach === false ? ["No answer", "quiet"] : STATE[st.state] || [st.state, ""];
    pill.textContent = word; pill.className = "pill " + tone;
    const more = document.querySelector('#tabs a[data-tab="more"]');
    if (S.attention.length) more.dataset.n = S.attention.length; else delete more.dataset.n;
    const first = S.attention.find(i => !waitsFor(i)), open = st.trays.find(x => !x.seated);
    if (first && t !== "attention" && !(t === "columns" && WALL_ASKS.includes(first.kind))) { const [title, , bt] = attn(first); banner.hidden = false; banner.className = bt === "bad" ? "bad" : ""; banner.replaceChildren(h("b", {}, title), where(first.where) || "Tap to see what to do."); banner.onclick = () => go("attention"); }
    else if (st.state === "tray_open" && open) { banner.hidden = false; banner.className = ""; banner.replaceChildren(h("b", {}, `The ${open.tray} tray is out`), "Nothing moves until it is pushed in."); banner.onclick = null; }
    else banner.hidden = true;
    if (st.last_job && lastJobEnd && st.last_job.ended_at !== lastJobEnd) { if (t === "add" || t === "columns") openQuiet(t); else if (CALIBRATES.includes(t)) lastCalibration(); if (SUB[t]) openQuiet(t); }
    lastJobEnd = st.last_job ? st.last_job.ended_at : lastJobEnd || "none";
    const sig = JSON.stringify([t, arg(), st, S.attention, S.pull, S.estimate, S.estimateErr, S.mode, S.rows, S.sub, S.lastIntake, S.selPocket, S.reach, S.searchErr, S.ticks, S.fixRows, S.fixPick, S.fixErr, S.ask, S.refused, S.lastWall, S.lastCal, S.camJob, S.sure, S.waits]);
    if (sig === lastSig) return;                                       // nothing on this screen changed: a text box keeps its place
    lastSig = sig;
    const active = document.activeElement, id = active && active.id, pos = active && active.selectionStart, scroll = main.scrollTop, asked = main.querySelector(".asks");
    main.replaceChildren(...[SCREENS[t](st)].flat(Infinity).filter(Boolean));
    main.scrollTop = scroll;
    const asks = main.querySelector(".asks");
    if (asks && (!asked || barred === banner.hidden)) asks.scrollIntoView({ block: "nearest" });      // it just opened, or the bar at the top came or went
    if (id) { const el = document.getElementById(id); if (el) { el.focus(); try { el.setSelectionRange(pos, pos); } catch { /* not a text box */ } } }
  }
  function openQuiet(t) { setTimeout(() => { if (tab() === t) open(t).catch(() => {}); }, 0); }

  // The screen on the tower goes dark (ADR-0025, ICD-04 `Settings`). The time is read from every status, so a change on a phone counts at once.
  // The page paints itself black and tells the program that shows it on the tower (release/software/screen.py), which switches the backlight.
  // Only that browser has `machineBacklight`; in any other the page is just black.
  // It also goes back to Home, for whoever walks up next: after two minutes without a touch, or as it goes dark if that is sooner (T-0530).
  const HOME_AFTER = 120;                         // s [assumed: the wireframes' figure; settled by the first build]
  function stays(t) {                             // somebody may be at the machine with full hands, following what this screen says
    const asked = S.attention.filter(i => !waitsFor(i));
    return t === "attention" && asked.some(i => i.kind !== "suspect_pocket") || t === "columns" && asked.some(i => WALL_ASKS.includes(i.kind))
      || ["attention", "add", "setup"].includes(t) && !!S.status && !traysShut(S.status);
  }
  function goHome() { if (location.hash !== "#home") go("home"); document.getElementById("main").scrollTop = 0; }
  function forgetSearch() { clearTimeout(searchTimer); S.q = ""; S.rows = S.searchErr = null; }
  function darkens() {
    let last = performance.now(), had = null, lit = null;
    const dark = h("div", { id: "dark", hidden: true }, "Touch to wake"), show = () => {
      dark.hidden = !S.status || performance.now() - last < S.status.screen_dim_after_s * 1000;
      if (dark.hidden !== lit && window.machineBacklight) window.machineBacklight(dark.hidden ? "on" : "off");
      lit = dark.hidden;
    };
    const wake = () => { last = performance.now(); show(); };
    // The touch that wakes it lands on the black sheet, which stays until that touch is over: nothing under it is pressed.
    for (const e of ["click", "pointercancel"]) dark.addEventListener(e, wake);
    dark.addEventListener("pointerup", () => setTimeout(wake, 300));   // a long press ends without a click
    for (const e of ["pointerdown", "keydown", "input"]) window.addEventListener(e, ev => { if (dark.hidden) last = performance.now(); else if (e === "keydown") { ev.preventDefault(); ev.stopPropagation(); wake(); } }, true);
    document.body.append(dark);
    setInterval(() => {
      if (S.status) {
        const now = JSON.stringify([S.attention.map(i => i.id), S.status.state === "tray_open", S.status.last_job && S.status.last_job.ended_at]);
        if (had !== null && now !== had) last = performance.now();
        had = now;
      }
      const idle = (performance.now() - last) / 1000;
      if (idle >= Math.min(HOME_AFTER, S.status ? S.status.screen_dim_after_s : HOME_AFTER) && !stays(tab())) {
        if (idle >= HOME_AFTER) forgetSearch();
        goHome();
      }
      show();
    }, 500);
  }
  if (MACHINE) darkens();

  let opened = null;                              // the address a tap opened while the first status was still on its way
  window.addEventListener("hashchange", e => { opened = location.hash; small(); if (tab() === "correct") fixStart(new URL(e.oldURL).hash.slice(1)); S.selPocket = S.ask = S.refused = S.sure = null; S.sub = null; paint(); open(tab()); });
  refresh().then(() => { if (opened !== location.hash || !SUB[tab()]) open(tab()); });       // its list is there already: not emptied and asked for again
  live();
})();
