import { View, div, svg, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, spaces, panes, run, openOverlay, theme, window, shared, setShared, layout, layoutOptions, settings, appHome, readTextFile, knownAgents } from "herdr";
import { assignJobs, castName, jobIn, portraitPath, shownRoom, skin, speechColor, taskTitle } from "./lib.js";

const JOBS_FILE = `${appHome()}/mods/serenity-agents/jobs.json`;

const SENTENCE = "firefly.sentence";
// The sentence line in the status bar: set on hover, cleared on leave only if it is still ours.
function sentence(text) {
  return (hovered) => {
    if (hovered) setShared(SENTENCE, text);
    else if (shared(SENTENCE) === text) setShared(SENTENCE, null);
  };
}

function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

export default class Tabs extends View {
  init(_props, cx) {
    this.pressed = null;
    this.jobs = {};
    cx.spawn(async (cx) => {
      const text = await readTextFile(JOBS_FILE).catch(() => null);
      try { const parsed = JSON.parse(text); if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) this.jobs = parsed; } catch {}
      cx.notify();
    });
    this.panels = JSON.parse(localStorage.getItem("panels") ?? "{}");
    // How to start Claude Code: the program table's way (programs.json can change it), else plain `claude`.
    this.claude = ["claude"];
    cx.spawn(async (cx) => {
      const found = (await knownAgents().catch(() => [])).find(a => a.key === "claude");
      if (found?.run?.length) { this.claude = found.run; cx.notify(); }
    });
  }

  // The side panel is remembered per space: switching shows that space's choice
  // (closed if it never had one), and opening or closing it records it.
  syncPanel(space, panel, body, enabled) {
    if (!space || !panel) return;
    const now = panel.hidden ? null : body?.active ?? null;
    if (space.id !== this.space) {
      const first = this.space === undefined;
      this.space = space.id; this.pending = null;
      if (!(first && !(space.id in this.panels))) {
        const stored = this.panels[space.id] ?? null, want = enabled.includes(stored) ? stored : null;
        if (want !== now) {
          this.pending = { want, until: Date.now() + 1000 };
          if (want) { run("layout.select", { stack: "panel-body", child: want }); run("layout.show", { id: "panel" }); }
          else run("layout.hide", { id: "panel" });
          return;
        }
      }
    }
    // Until the restore lands (or something else won), the old state isn't a choice.
    if (this.pending) {
      if (this.pending.want !== now && Date.now() < this.pending.until) return;
      this.pending = null;
    }
    if (this.panels[space.id] === now) return;
    this.panels[space.id] = now;
    localStorage.setItem("panels", JSON.stringify(this.panels));
  }

  render() {
    const pins = shared("firefly.pins");
    const t = skin(theme(), shownRoom(spaces(), pins));
    const space = spaces().find(p => p.active);
    const shown = space?.tabs ?? [];
    const assigned = assignJobs(spaces(), agents(), this.jobs, pins);
    const stop = (_e, cx) => cx.stop_propagation();
    const button = (id, label, action) => div().id(id).size(26).flex_none().flex().items_center().justify_center().text_color(t.dim).hover(s => s.bg(t.hover).text_color(t.foreground))
      .on_mouse_down("left", stop).on_click(action).child(label);
    // "+" starts Claude Code where the shown space is.
    const newClaude = () => run("tab.new", { space: space?.id, argv: this.claude });
    // The star: the Black behind the terminals, off or back on. The status bar's mod does the
    // work (it owns the look); the layout's "The Black" switch is the state, so Settings agrees.
    const backdropOn = layoutOptions().backdrop_on !== false;
    const newMenu = (_e, cx) => { cx.stop_propagation(); openOverlay({ mod: "new-menu", kind: "popup", width: 250, height: 512 }); };
    const item = (c, i) => {
      const lead = panes().find(p => p.tab === c.id && p.program?.agent) ?? panes().find(p => p.tab === c.id);
      const program = lead?.program;
      const name = /^tb\d+$/.test(c.name) ? program?.name ?? "Terminal" : c.name;
      const job = jobIn(c.id, assigned);
      const portrait = portraitPath(job);
      // The label: the character's name, then what the tab is for. A name the person gave the tab
      // stays; a tab Herdr named follows its agent's title (as Herdr's own tab bar does).
      const who = castName(job);
      const live = taskTitle({ title: lead?.title, address: lead?.terminal, programName: program?.name, programKey: program?.key });
      const task = c.named && c.name !== program?.name ? c.name : live ?? (c.named ? c.name : null);
      const text = who ? (task ? `· ${task}` : "") : name;
      const shownText = c.zoomed ? `${text} Z`.trim() : text;
      return h_flex().id(`tab-${c.id}`).h(48).px(8).gap(7).items_center().flex_none().text_size(12.8)
        .border(1).border_color(c.active ? t.border : t.chrome).bg(c.active ? t.raised : t.chrome).text_color(c.active ? t.foreground : t.muted)
        .hover(s => s.bg(t.hover))
        .on_hover(sentence(`Go and see ${who ?? name}`))
        .on_mouse_down("left", (e, cx) => { cx.stop_propagation(); this.pressed = i; if (e.click_count === 2) run("tab.rename", { id: c.id }); })
        .on_mouse_up("left", () => {
          const from = this.pressed; this.pressed = null;
          if (from !== null && from !== i) run("tab.move", { id: shown[from].id, index: space.tabs.findIndex(x => x.id === c.id) + 1 });
          else run("tab.select", { id: c.id });
        })
        .on_mouse_down("right", (_e, cx) => { cx.stop_propagation(); openOverlay({ mod: "menu", kind: "popup", width: 200, props: { tab: "tab", target: { id: c.id, space: space.id } } }); })
        // The middle button closes the tab, as in a browser.
        .on_mouse_down("middle", (_e, cx) => { cx.stop_propagation(); run("tab.close", { id: c.id }); })
        .when(Boolean(portrait), el => el.child(image(portrait).size(44).flex_none()))
        .when(!portrait && Boolean(program?.icon), el => el.child(program.tint ? svg(program.icon).size(14).text_color(t.muted) : image(program.icon).size(14)))
        .when(Boolean(who), el => el.child(div().flex_none().font_semibold().text_color(c.active ? speechColor(job) : t.muted).child(who)))
        .when(shownText !== "", el => el.child(div().max_w(170).truncate().child(shownText)))
        .when(c.status === "working", el => el.child(svg("mods/workspace-chrome/spinner.svg").size(12).flex_none().text_color(t.working).spin(900)))
        .when(c.status === "blocked" || c.status === "done", el => el.child(div().size(6).rounded(3).bg(t[c.status])))
        .when(c.active, el => el.child(div().id(`close-${c.id}`).text_color(t.dim).on_mouse_down("left", stop).on_click((_e, cx) => { cx.stop_propagation(); run("tab.close", { id: c.id }); }).child(svg("mods/pane/close.svg").size(12))));
    };
    const root = layout(), sidebar = find(root, "sidebar"), w = window();
    // Old saved rails and a dragged-narrow sidebar can be smaller than the window buttons.
    const lightsPadding = w?.platform === "macos" && w.titlebar === "none" && !w.fullscreen && root?.traffic_lights
      ? Math.max(10, (root.traffic_lights[0] + 64) / settings().zoom - (sidebar?.hidden ? 0 : sidebar?.size?.px ?? 0))
      : 10;
    const panel = find(root, "panel"), body = find(root, "panel-body");
    const enabled = [...(shared("workspace.panels") ?? ["files", "changes"]), "inbox"];
    this.syncPanel(space, panel, body, enabled);
    const panelButton = (id, label, icon, verb) => {
      const on = panel && !panel.hidden && body?.active === id;
      return h_flex().id(`panel-${id}`).h(26).px(8).gap(5).flex_none().items_center()
        .text_size(12).bg(on ? t.selected : t.chrome).text_color(on ? t.foreground : t.muted)
        .hover(s => s.bg(t.hover)).on_mouse_down("left", stop).on_hover(sentence(verb))
        .on_click(() => {
          if (on) run("layout.hide", { id: "panel" });
          else { run("layout.select", { stack: "panel-body", child: id }); run("layout.show", { id: "panel" }); }
        }).child(image(icon).size(20).flex_none()).child(label);
    };
    return h_flex().size_full().min_w(0).px(10).pl(lightsPadding).gap(3).items_center().bg(t.chrome).border_b(1).border_color(t.border)
      .on_mouse_up("left", () => { this.pressed = null; })
      .child(h_flex().id("tab-scroll").flex_1().min_w(0).h_full().items_center().gap(3).overflow_x_scrollbar().children(shown.map(item)))
      .child(button("tab-new", "+", newClaude).on_mouse_down("right", newMenu).on_hover(sentence("Send Claude a wave")))
      .child(button("tab-backdrop", image("mods/serenity-tabs/art/backdrop.png").size(20).flex_none().opacity(backdropOn ? 1 : 0.4), () => run("serenity-status.backdrop"))
        .on_hover(sentence(backdropOn ? "Shutter out the Black" : "Look out at the Black")))
      .when(enabled.includes("files"), el => el.child(panelButton("files", "Files", "mods/serenity-tabs/art/files.png", "Search the Cortex")))
      .when(enabled.includes("changes"), el => el.child(panelButton("changes", "Changes", "mods/serenity-tabs/art/changes.png", "Check the manifest")))
      .child(panelButton("inbox", "Inbox", "mods/serenity-tabs/art/inbox.png", "Read the waves"))
      .when(w?.buttons, el => el.child(button("minimize", w.platform === "windows" ? svg("mods/serenity-tabs/win-min.svg").size(16) : "−", () => run("window.minimize")))
        .child(button("maximize", w.platform === "windows" ? svg(`mods/serenity-tabs/${w.maximized ? "win-restore" : "win-max"}.svg`).size(16) : "□", () => run("window.maximize")))
        .child(button("close-window", w.platform === "windows" ? svg("mods/serenity-tabs/win-close.svg").size(16) : svg("mods/pane/close.svg").size(13), () => run("window.close"))));
  }
}
