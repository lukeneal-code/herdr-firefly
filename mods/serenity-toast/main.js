// The Firefly layout's notifications (from Herdr's own toast mod). Herdr posts a notification when an
// agent needs you or finished while you weren't looking; this mod shows it in the voice of the
// character that agent's tab was given:
//
//   1. in the window, as a toast with the character's portrait, name and line;
//   2. as a macOS banner too, when Herdr isn't the app in front (terminal-notifier, with the
//      portrait as its picture; clicking it goes to the agent). Falls back to osascript.
//
// Notifications that are not about an agent (errors, machine logins) keep Herdr's layout.
import { View, div, image } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { agents, appHome, checking, closeOverlay, exec, home, props, readTextFile, run, shared, spaces, theme, window } from "herdr";
import { assignJobs, bannerPath, castLine, castName, lineSeed, portraitPath, shownRoom, skin, speechColor, taskTitle } from "./lib.js";

const JOBS_FILE = `${appHome()}/mods/serenity-agents/jobs.json`;
const SPEECH_FONT = "PxPlus IBM VGA 8x16";
const BUNDLE = "dev.herdr.app";
const DOT = { error: "blocked", warning: "working", success: "done", info: "accent" };
// One banner per notification, however many times Herdr builds the toast for it.
const SENT_GAP = 4000;

// The agent a notification is about: Herdr's own carry `agent.focus {terminal}` as their action.
function subject(p) {
  const terminal = p?.action?.name === "agent.focus" ? p.action.args?.terminal : null;
  if (typeof terminal !== "string") return null;
  return agents().find((a) => a.address === terminal) ?? null;
}

// Needs you, or finished? The agent's own status says; a title is the fallback.
function statusOf(agent, p) {
  if (agent.status === "blocked" || agent.status === "done") return agent.status;
  return p.level === "warning" || p.level === "error" || /need|wait|block/i.test(p.title ?? "") ? "blocked" : "done";
}

// terminal-notifier reads a leading bracket or dash as syntax.
function plain(text) {
  const s = String(text ?? "").replace(/\s+/g, " ").trim();
  return /^[\[\](<{-]/.test(s) ? `\\${s}` : s;
}

export default class SerenityToast extends View {
  init(_props, cx) {
    this.jobs = {};
    this.copied = false;
    cx.spawn(async (cx) => {
      const text = await readTextFile(JOBS_FILE).catch(() => null);
      try {
        const parsed = JSON.parse(text);
        if (parsed !== null && typeof parsed === "object" && !Array.isArray(parsed)) this.jobs = parsed;
      } catch {
        this.jobs = {};
      }
      cx.notify();
      await this.banner().catch(() => {});
    });
  }

  // Who is speaking, what they say and about what. null when the notification isn't an agent's.
  who(p) {
    const agent = subject(p);
    if (!agent) return null;
    const job = assignJobs(spaces(), agents(), this.jobs, shared("firefly.pins")).get(agent.tab) ?? null;
    const name = castName(job);
    if (!name) return null;
    const status = statusOf(agent, p);
    const tab = spaces().flatMap((s) => s.tabs ?? []).find((t) => t.id === agent.tab);
    const task = taskTitle({
      title: agent.title,
      address: agent.address,
      programName: agent.program?.name,
      programKey: agent.program?.key,
      tabName: tab?.name,
      tabNamed: tab?.named,
    });
    return { agent, job, name, status, line: castLine(job, status, lineSeed(agent)), task: task ?? p.title ?? null };
  }

  // The macOS banner: only when Herdr isn't the app in front, and never during a check.
  async banner() {
    const p = props() ?? {};
    const w = window();
    if (checking() || w === null || w.platform !== "macos" || w.active === true) return;
    const who = this.who(p);
    if (!who) return;
    const key = `sent:${who.agent.address}:${who.status}`;
    const now = Date.now();
    if (now - Number(localStorage.getItem(key) ?? 0) < SENT_GAP) return;
    localStorage.setItem(key, String(now));

    const picture = `${appHome()}/${bannerPath(who.job)}`;
    const go = `'${home()}/.local/bin/herdr-app' do agent.focus --terminal '${who.agent.address.replace(/[^A-Za-z0-9._\/-]/g, "")}'`;
    const args = ["-title", plain(who.name), "-message", plain(who.line), "-contentImage", picture,
      "-group", `herdr-${who.agent.address}`, "-activate", BUNDLE, "-execute", go];
    if (who.task) args.push("-subtitle", plain(who.task));
    let sent = false;
    try {
      sent = (await exec("terminal-notifier", args, { timeout: 10000 })).code === 0;
    } catch {
      sent = false;
    }
    if (!sent) {
      // No terminal-notifier: a plain banner, no picture and no click-through.
      const script = ["-e", "on run argv", "-e",
        "display notification (item 1 of argv) with title (item 2 of argv) subtitle (item 3 of argv)", "-e", "end run"];
      try {
        sent = (await exec("osascript", [...script, who.line, who.name, who.task ?? ""], { timeout: 10000 })).code === 0;
      } catch {
        sent = false;
      }
    }
    // Handed to the system and nobody can see the window: nothing left for the toast to do.
    if (sent && window()?.visible === false) closeOverlay(p.overlay);
  }

  render(cx) {
    const t = skin(theme(), shownRoom(spaces(), shared("firefly.pins")));
    const p = props() ?? {};
    const who = this.who(p);
    const go = () => {
      if (p.action?.name) run(p.action.name, p.action.args ?? {});
      closeOverlay(p.overlay);
    };
    const frame = (el) => el
      .id("toast")
      .when(p.fitHeight, (e) => e.w_full().min_h(70).flex_none().py(10))
      .when(!p.fitHeight, (e) => e.size_full())
      .items_center()
      .bg(t.popover)
      .cursor_pointer()
      .hover((s) => s.bg(t.hover))
      .on_click(go);

    if (who) {
      const ink = speechColor(who.job) ?? t.foreground;
      const status = who.status === "blocked" ? t.blocked : t.done;
      const pixel = (text, color) => div().w_full().min_w(0).truncate().font_family(SPEECH_FONT).text_size(16).line_height("16px")
        .text_color(color).child(text);
      return frame(h_flex())
        .px(10)
        .gap(10)
        .border_l(3)
        .border_color(status)
        .child(image(portraitPath(who.job)).size(44).flex_none())
        .child(
          v_flex()
            .flex_1()
            .min_w(0)
            .gap(2)
            .overflow_hidden()
            .child(h_flex().w_full().min_w(0).gap(8).items_center()
              .child(pixel(who.name.toUpperCase(), ink).flex_1())
              .child(div().flex_none().size(7).bg(status)))
            .child(pixel(who.line, t.foreground))
            .when(Boolean(who.task), (el) => el.child(div().w_full().min_w(0).truncate().text_size(11).text_color(t.muted).child(who.task))),
        );
    }

    // Anything else: Herdr's own toast, in this theme's colours.
    const login = /^([a-z0-9][a-z0-9_.-]{0,31}) needs login; run hc machine login \1$/.exec(p.body ?? "");
    const command = login ? `hc machine login ${login[1]}` : null;
    const text = (value) => p.fitHeight
      ? div().child(value)
      : div().truncate().child(typeof value === "string" ? value.split("\n", 1)[0] : value);
    return frame(h_flex())
      .px(18)
      .gap(12)
      .child(p.icon ? image(p.icon).w(18).h(18).flex_none() : div().size(8).flex_none().bg(t[DOT[p.level] ?? "accent"]))
      .child(
        v_flex()
          .flex_1()
          .overflow_hidden()
          .child(text(login ? `${login[1]} needs a login: run` : p.title ?? "").font_semibold().text_size(13).text_color(t.foreground))
          .when(!login && Boolean(p.body), (el) => el.child(text(p.body).text_size(12).text_color(t.muted)))
          .when(Boolean(login), (el) => el.child(h_flex().gap(8).items_center()
            .child(div().flex_1().min_w(0).truncate().tooltip(command).text_size(12).text_color(t.muted).child(command))
            .child(div().id("toast-login-copy").flex_none().px(6).py(3).bg(t.raised)
              .text_size(12).text_color(t.foreground).cursor_pointer().hover((s) => s.bg(t.hover))
              .on_click((_e, cx) => { cx.stop_propagation(); cx.write_to_clipboard(command); this.copied = true; cx.notify(); })
              .child(this.copied ? "Copied" : "Copy")))),
      );
  }
}
