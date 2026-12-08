// The window's look follows the shown space's room: its colours, and its picture of the Black behind the
// terminals. Herdr has one look per layout, not per space, so both are picked again whenever the
// room changes:
//
//   - the colours with `app.theme`: the same thing as a pick from the theme menu, kept with this
//     layout (layouts/.state) and touching no other;
//   - the backdrop through the layout's "Which room's sky" option, whose five choices each put a picture
//     behind the panes. Herdr reads the choice from settings.json (layouts.firefly.backdrop),
//     which is also where Settings > Look writes it, so that is where the Wardrobe writes it.
//
// The backdrop can be put away altogether: the layout's "The Black" switch (backdrop_on), which the
// star button in the tab bar flips through this mod's `backdrop` command.
//
// One Wardrobe runs per window, owned by the status bar (the one block that is never hidden).
import { appHome, checking, readTextFile, run, settings, shared, writeTextFile } from "herdr";
import { roomTheme } from "./lib.js";

const LAYOUT = "firefly";
const OPTION = "backdrop";
const SWITCH = "backdrop_on";
const SETTINGS = `${appHome()}/settings.json`;
const GAP = 200;   // ms: holding the next-space key settles on the last room, not each one passed

const record = (value) => (value !== null && typeof value === "object" && !Array.isArray(value) ? value : null);
function parse(text) {
  try {
    return record(JSON.parse(text));
  } catch {
    return null;
  }
}

// Change this layout's choices in settings.json. `pick` is given the choices as they stand and
// returns the ones to change (null: nothing to do). The sounds' Director edits the same file, and
// so may the person: a write on a stale read is refused, so read again and retry. Resolves false
// when the file could not be changed.
async function choose(pick) {
  for (let tries = 0; tries < 5; tries++) {
    const text = await readTextFile(SETTINGS);
    const person = parse(text);
    if (person === null) return false;                    // not a file we understand: leave it be
    const layouts = record(person.layouts) ?? {};
    const mine = record(layouts[LAYOUT]) ?? {};
    const change = pick(mine);
    if (!change) return true;
    person.layouts = { ...layouts, [LAYOUT]: { ...mine, ...change } };
    if (await writeTextFile(SETTINGS, `${JSON.stringify(person, null, 2)}\n`, text).then(() => true, () => false)) return true;
  }
  return false;
}

export class Wardrobe {
  constructor() {
    this.live = false;
    this.want = null;      // the theme last asked for
    this.room = null;       // and the room it is for
    this.at = 0;           // when it was last switched
    this.waiting = false;
    this.hanging = false;  // a write of the backdrop is under way
  }

  // Called from init. A check loads the mod for real and must not change the look.
  open() {
    this.live = !checking();
  }

  // Nothing to put back: both picks belong to this layout, and the next one may already be shown.
  close() {
    this.live = false;
  }

  // Called on every render with the shown space's room. Fires once per change of room, so a
  // theme or a backdrop the person picks by hand stays until they next move to a space that is another room.
  tick(room, cx) {
    const name = roomTheme(room);
    if (!this.live || !name || shared("layout") !== LAYOUT || name === this.want) return;
    this.want = name;
    this.room = room;
    if (this.waiting) return;                 // the pending switch will pick up the newest want
    const wait = this.at + GAP - Date.now();
    if (wait <= 0) return this.apply(cx);
    this.waiting = true;
    // The timer hands over a fresh cx: the one this render was given is dead by then.
    cx.timer.after(wait, (cx) => {
      this.waiting = false;
      this.apply(cx);
    });
  }

  apply(cx) {
    const name = this.want;
    if (!this.live || !name || shared("layout") !== LAYOUT) return;
    cx.spawn(() => this.hang());
    if (settings()?.theme_dark === name) return;          // already showing (a reload, a restart)
    this.at = Date.now();
    try {
      run("app.theme", { name });
    } catch {
      // A missing theme file must never break the status bar.
    }
  }

  // Make the room's backdrop this layout's choice. One writer at a time; it goes round again if
  // the room changed while it wrote. The choice is kept up while the backdrop is switched off, so
  // switching it back on shows the right one.
  async hang() {
    if (this.hanging) return;
    this.hanging = true;
    try {
      for (let tries = 0; tries < 5; tries++) {
        const room = this.room;
        if (!this.live || !room || shared("layout") !== LAYOUT) return;
        const done = await choose((mine) => (mine[OPTION] === room ? null : { [OPTION]: room }));
        if (!done || room === this.room) return;
      }
    } catch {
      // A settings file that can't be read must never break the status bar.
    } finally {
      this.hanging = false;
    }
  }

  // The `backdrop` command: switch the backdrop off, or back on. Unset counts as on (the default).
  async toggle() {
    if (!this.live || shared("layout") !== LAYOUT) return;
    await choose((mine) => ({ [SWITCH]: mine[SWITCH] === false })).catch(() => {});
  }
}
