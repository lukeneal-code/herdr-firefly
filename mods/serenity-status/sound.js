// The Firefly layout's sounds, in one place. One Director runs per window (the status bar owns it: the one
// block that is never hidden) and does two jobs:
//
//   1. Cues it plays itself, by watching what changes between renders: an agent starting or
//      stopping work, a different tab, space or side panel, a sting when the layout opens, and
//      a room's own sting on arriving in a space that is another room than the one left.
//   2. Herdr's own two alerts (an agent finished / needs you). Herdr plays those itself from
//      settings.json, so a mod can't add its own without both sounding at once. While this layout
//      is shown the Director points settings.json's sounds.done / sounds.blocked at the theme's
//      files, and puts back what was there when the layout goes away.
//
// Everything respects Settings > Alerts > Play sounds.
import { agents, appHome, checking, focused, layout, playSound, readTextFile, settings, writeTextFile } from "herdr";
import { stingName } from "./lib.js";

const DIR = "mods/serenity-status/sounds";
const DONE = `${DIR}/done.mp3`;
const BLOCKED = `${DIR}/blocked.mp3`;
const SETTINGS = `${appHome()}/settings.json`;
const BEFORE = `${appHome()}/data/serenity-status/alerts-before.json`;
const STARTUP_GAP = 20000;    // a hot reload or a quick layout flip doesn't replay the sting
const CLICK_GAP = 90;         // ms between interface ticks
const STARTUP_LENGTH = 5000;  // the opening sting is still sounding: no arrival over it
const STING_GAP = 1500;       // flicking through spaces plays one arrival, then plain ticks
// The set is mean on purpose. Now and then one of these two plays its light version instead: about
// one time in TREAT_ODDS, and never twice running.
const TREATS = { start: "start-treat", stop: "stop-treat" };
const TREAT_ODDS = 6;

function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

// Another theme may be borrowing the alerts when this one opens (a switch straight from one
// themed layout to another). Its files are not the person's own choice: that is in the record
// the other theme kept.
const BORROWED = /^mods\/([a-z0-9-]+)\/sounds\/(?:done|blocked)\.mp3$/;
async function personal(value, key) {
  const other = typeof value === "string" ? BORROWED.exec(value) : null;
  if (!other) return value ?? null;
  const theirs = parse(await readTextFile(`${appHome()}/data/${other[1]}/alerts-before.json`).catch(() => null));
  return typeof theirs?.[key] === "string" ? theirs[key] : null;
}

function parse(text) {
  try {
    const value = JSON.parse(text);
    return value !== null && typeof value === "object" && !Array.isArray(value) ? value : null;
  } catch {
    return null;
  }
}

export class Director {
  constructor() {
    this.statuses = null;     // address -> status at the last render
    this.focus = undefined;   // { space, tab } at the last render
    this.panel = undefined;   // which side panel was open at the last render
    this.lastClick = 0;
    this.room = undefined;     // the shown space's room at the last render
    this.opened = 0;          // when the opening sting last started
    this.lastSting = 0;
    this.before = null;       // the alert sounds settings.json had before this layout took them
    this.live = false;
    this.treated = false;     // the last start or stop was a treat
  }

  play(name) {
    if (!this.live || settings()?.sounds?.enabled === false) return;
    if (TREATS[name]) {
      this.treated = !this.treated && Math.random() * TREAT_ODDS < 1;
      if (this.treated) name = TREATS[name];
    }
    try {
      playSound(`${DIR}/${name}.mp3`);
    } catch {
      // A missing file must never break the sidebar.
    }
  }

  // Called from init. A check loads the mod for real, so it must not touch settings or make noise.
  open(cx) {
    if (checking()) return;
    this.live = true;
    const now = Date.now();
    const seen = Number(localStorage.getItem("startup") ?? 0);
    if (!(now - seen < STARTUP_GAP)) {
      localStorage.setItem("startup", String(now));
      this.opened = now;
      this.play("startup");
    }
    cx.spawn(async () => {
      // settings.json can change under us (the layout we came from putting its own sounds back):
      // a write on a stale read is refused, so read again and retry.
      for (let tries = 0; tries < 3; tries++) {
        if (await this.adopt().then(() => true, () => false)) break;
      }
    });
  }

  // Called from close(): the layout was switched away, or the app is quitting.
  async close() {
    if (!this.live) return;
    this.live = false;
    await this.restore().catch(() => {});
  }

  // Called on every render of the status bar, with the shown space's room (null until the pins
  // are read). Reading agents(), focused() and layout() here is also what makes Herdr re-render
  // the bar when they change.
  tick(room) {
    const list = agents();
    const next = {};
    let cue = null;
    for (const a of list) {
      next[a.address] = a.status;
      const was = this.statuses?.[a.address];
      if (was === undefined) continue;                       // first sight of this agent: no cue
      if (was !== "working" && a.status === "working") cue = cue ?? "start";
      // Finishing unwatched ("done") and needing you ("blocked") are Herdr's alerts, not ours.
      if (was === "working" && a.status === "idle") cue = "stop";
    }
    this.statuses = next;

    const f = focused();
    const focus = f ? { space: f.space, tab: f.tab } : null;
    const root = layout();
    const side = find(root, "panel");
    const panel = side && !side.hidden ? (find(root, "panel-body")?.active ?? "open") : null;
    let click = null;
    if (this.focus !== undefined && focus) {
      if (this.focus?.space !== focus.space) click = "space";
      else if (this.focus?.tab !== focus.tab) click = "tab";
    }
    if (this.panel !== undefined && this.panel !== panel) click = click ?? "panel";
    this.focus = focus;
    this.panel = panel;

    // Arriving: the space changed and so did the room. A room that changes under a space that
    // stays shown (a pin edited, spaces reordered) is silent, and so is the first render.
    let sting = null;
    if (room) {
      if (click === "space" && this.room !== undefined && this.room !== room) sting = stingName(room);
      this.room = room;
    }
    const now = Date.now();
    if (sting && (now - this.opened < STARTUP_LENGTH || now - this.lastSting < STING_GAP)) sting = null;

    if (sting) {
      this.lastSting = now;
      this.lastClick = now;
      this.play(sting);
    } else if (cue) {
      this.play(cue);
    } else if (click) {
      if (now - this.lastClick >= CLICK_GAP) {
        this.lastClick = now;
        this.play(click);
      }
    }
  }

  // Point Herdr's two alerts at the theme's files, remembering what they were.
  async adopt() {
    const text = await readTextFile(SETTINGS);
    const person = parse(text);
    if (person === null) return;
    const sounds = parse(JSON.stringify(person.sounds ?? {})) ?? {};
    const saved = parse(await readTextFile(BEFORE).catch(() => null));
    if (sounds.done === DONE && sounds.blocked === BLOCKED) {
      this.before = saved ?? { done: null, blocked: null };
      return;
    }
    // Never record our own files as "before": a half-finished swap keeps the older record.
    const before = {
      done: sounds.done === DONE ? (saved?.done ?? null) : await personal(sounds.done, "done"),
      blocked: sounds.blocked === BLOCKED ? (saved?.blocked ?? null) : await personal(sounds.blocked, "blocked"),
    };
    const beforeText = await readTextFile(BEFORE).catch(() => null);
    await writeTextFile(BEFORE, `${JSON.stringify(before, null, 2)}\n`, beforeText);
    this.before = before;
    person.sounds = { ...sounds, done: DONE, blocked: BLOCKED };
    await writeTextFile(SETTINGS, `${JSON.stringify(person, null, 2)}\n`, text);
  }

  // Put the alerts back. Only touches a key that still points at this theme's file.
  async restore() {
    const before = this.before ?? parse(await readTextFile(BEFORE).catch(() => null)) ?? { done: null, blocked: null };
    const text = await readTextFile(SETTINGS);
    const person = parse(text);
    if (person === null) return;
    const sounds = parse(JSON.stringify(person.sounds ?? {})) ?? {};
    let changed = false;
    for (const [key, ours] of [["done", DONE], ["blocked", BLOCKED]]) {
      if (sounds[key] !== ours) continue;
      if (typeof before[key] === "string") sounds[key] = before[key];
      else delete sounds[key];
      changed = true;
    }
    if (!changed) return;
    person.sounds = sounds;
    await writeTextFile(SETTINGS, `${JSON.stringify(person, null, 2)}\n`, text);
  }
}
