import { View, div, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { appHome, checking, nextCommand, readTextFile, setShared, spaces, agents, theme, run, watchFolder, window, keys, shared } from "herdr";
import { cleanPins, shownRoom, skin } from "./lib.js";
import { Director } from "./sound.js";
import { Wardrobe } from "./look.js";

// The sentence line: what the pointer would do, as the adventure games spelled it out.
// The other mods of this layout set this on hover; with nothing under the pointer it idles on the verb.
//
// This bar is the one block that is never hidden, so it also runs the layout's two directors (its
// sounds, and the window's colours and backdrop following the shown space's room) and reads
// rooms.json for everyone: the pins go into shared state, where every mod and each new toast
// finds them. It also takes the layout's one command, `serenity-status.backdrop` (the tab bar's star
// button and the palette send it): the Black off, or back on.
const SENTENCE = "firefly.sentence";
const SPEECH_FONT = "PxPlus IBM VGA 8x16";
const PINS = "firefly.pins";
const PINS_DIR = `${appHome()}/mods/serenity-spaces`;
const PINS_FILE = `${PINS_DIR}/rooms.json`;

function formatShortcut(keys, mac) {
  const labels = mac
    ? { control: "⌃", alt: "⌥", shift: "⇧", platform: "⌘", function: "Fn" }
    : { control: "Ctrl", alt: "Alt", shift: "⇧", platform: "Super", function: "Fn" };
  const modifier = new Map([
    ["ctrl", "control"], ["alt", "alt"], ["shift", "shift"], ["fn", "function"],
    ["cmd", "platform"], ["super", "platform"], ["win", "platform"],
    ["secondary", mac ? "platform" : "control"],
  ]);
  const keyLabels = new Map([...Object.entries(labels), ["escape", "Esc"], ["pageup", "Page Up"], ["pagedown", "Page Down"]]);
  const lowerAscii = text => text.replace(/[A-Z]/g, letter => letter.toLowerCase());

  return (keys ?? "").split(/\p{White_Space}+/u).filter(Boolean).map(stroke => {
    const parts = stroke.split("-");
    const held = new Set();
    let key;
    for (let i = 0; i < parts.length; i++) {
      const part = parts[i];
      const lower = lowerAscii(part);
      const mod = modifier.get(lower);
      if (mod) {
        held.add(mod);
      } else if (i === parts.length - 1) {
        if (/^[A-Z]$/.test(part)) held.add("shift");
        key = lower;
      } else if (parts[i + 1] === "" && stroke.endsWith("-")) {
        key = "-";
        break;
      } else if (parts[i + 1].length > 1 && parts[i + 1].startsWith(">")) {
        key = part;
        i++;
      } else {
        return stroke;
      }
    }
    // A modifier-only stroke presses the first held key in GPUI's priority order.
    if (key === undefined) {
      key = ["shift", "control", "alt", "platform", "function"].find(mod => held.has(mod));
      if (key === undefined) return stroke;
      held.delete(key);
    }
    const first = [...key][0] ?? "";
    const label = keyLabels.get(key) ?? first.toUpperCase() + key.slice(first.length);
    return [...Object.keys(labels).filter(mod => held.has(mod)).map(mod => labels[mod]), label].join(mac ? "" : " ");
  }).join(", ");
}

export default class SerenityStatus extends View {
  init(_props, cx) {
    this.pinned = false;      // rooms.json has been read: until then nothing is themed or stung
    this.director = new Director();
    this.wardrobe = new Wardrobe();
    this.director.open(cx);
    this.wardrobe.open();
    this.loadPins(cx);
    if (!checking()) this.watchPins(cx);
    if (!checking()) this.listen(cx);
  }

  listen(cx) {
    cx.spawn(async (cx) => {
      for (;;) {
        let command;
        try {
          command = await nextCommand();
        } catch {
          break;
        }
        if (command === "backdrop") await this.wardrobe.toggle();
        cx.notify();
      }
    });
  }

  loadPins(cx) {
    cx.spawn(async (cx) => {
      const text = await readTextFile(PINS_FILE).catch(() => null);
      let pins = {};
      try { pins = cleanPins(JSON.parse(text)); } catch {}
      if (!checking() && JSON.stringify(pins) !== JSON.stringify(shared(PINS) ?? {})) setShared(PINS, pins);
      this.pinned = true;
      cx.notify();
    });
  }

  // rooms.json edited while the layout is shown: the pins change at once. A watch that returns
  // straight away with nothing three times running isn't working, and is left alone.
  watchPins(cx) {
    cx.spawn(async (cx) => {
      let quick = 0;
      for (;;) {
        const started = Date.now();
        let changed;
        try {
          changed = await watchFolder(PINS_DIR);
        } catch {
          break;
        }
        quick = Date.now() - started < 500 && (changed ?? []).length === 0 ? quick + 1 : 0;
        if (quick >= 3) break;
        this.loadPins(cx);
      }
    });
  }

  async close() {
    this.wardrobe.close();
    await this.director.close();
  }

  // The palette key as actually bound, not a hardcoded one; without a
  // binding the hint stays useful ("commands") instead of lying.
  hint(t) {
    const b = keys().find((k) => k.section === "global" && k.action === "app.palette");
    const key = formatShortcut(b?.keys, window()?.platform === "macos");
    return key ? `${key}  commands` : "commands";
  }

  render(cx) {
    const room = shownRoom(spaces(), shared(PINS));
    const t = skin(theme(), room);
    this.director.tick(this.pinned ? room : null);
    if (this.pinned) this.wardrobe.tick(room, cx);
    const space = spaces().find(s => s.active);
    const list = agents();
    const needs = list.filter(a => a.status === "blocked").length;
    const said = shared(SENTENCE);
    const sentence = typeof said === "string" && said !== "" ? said : null;
    const label = (icon, text) => h_flex().gap(6).items_center().child(svg(`mods/workspace-chrome/${icon}.svg`).size(13)).child(text);
    return h_flex().size_full().px(14).gap(16).items_center().bg(t.chrome).border_t(1).border_color(t.border).text_size(11.8).text_color(t.muted)
      .child(label(space?.machine ? "server" : "monitor", space?.machine ?? "This computer"))
      .when(Boolean(space?.branch), el => el.child(label("branch", space.branch)))
      .child(h_flex().gap(6).items_center().child(div().size(6).rounded(3).bg(t.dim)).child(`${list.length} ${list.length === 1 ? "agent" : "agents"}`)
        .when(needs > 0, el => el.child(div().text_color(t.blocked).child(`· ${needs} ${needs === 1 ? "needs" : "need"} you`))))
      .child(h_flex().flex_1().min_w(0).justify_center()
        .child(div().truncate().font_family(SPEECH_FONT).text_size(16).line_height("16px")
          .text_color(sentence ? t.foreground : t.dim).child(sentence ?? "Set course for")))
      .child(div().id("palette").text_color(t.dim).on_click(() => run("app.palette")).child(this.hint(t)));
  }
}
