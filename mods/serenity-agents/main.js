// The Firefly layout's agent cards (from Traveler's): one card per agent with its character, the character's
// name, what the agent is working on (its terminal title) and, as a subtitle, what it says it is
// doing right now (its status report). The model line comes from the cache a status line script may write.
// 只讀快取檔、不跑指令、不連網、不讀對話紀錄與憑證。
import { View, div, image, svg } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { agents, appHome, panes, readTextFile, run, setAgentOrder, setShared, settings, shared, spaces, terminals, theme, watchFolder, window } from "herdr";
import { appLabel, assignJobs, cachePath, castName, frameAt, jobIn, lineSeed, modelText, parseCache, portraitPath, remoteCachePath, shownRoom, skin, speechColor, speechLines, spriteFrames, taskTitle } from "./lib.js";

const HOME = appHome();
const SESSIONS_DIR = `${HOME}/data/traveler/sessions`;
const JOBS_FILE = `${HOME}/mods/serenity-agents/jobs.json`;
const PIC = 72;
// Full-body sprites are 36x48 pixels at 4x: 72x96 points, two pixels per point on Retina.
const SPRITE_W = 72;
const SPRITE_H = 96;
// The pixel font the names and subtitles are set in (bundled in mods/serenity-chrome/fonts).
// At 16px every character is 8px wide, so a subtitle line holds (card width / 8) characters.
const SPEECH_FONT = "PxPlus IBM VGA 8x16";
const SPEECH_CELL = 8;
// The list's padding (6 each side) plus a card's padding and frame (9 each side).
const CARD_INSET = 30;
// Subtitle columns until the block has been measured: the layout's 268px sidebar.
const DEFAULT_COLS = 29;
const SENTENCE = "firefly.sentence";

// The sentence line in the status bar: set on hover, cleared on leave only if it is still ours.
function sentence(text) {
  return (hovered) => {
    if (hovered) setShared(SENTENCE, text);
    else if (shared(SENTENCE) === text) setShared(SENTENCE, null);
  };
}

// 肖像：有全身動圖就畫 render 算好的那一格；否則配到職業畫肖像圖；沒配到退回程式圖示（單色用 svg、圖片用 image），都沒有就留空。
function portrait(a, assigned, sprite, t) {
  const job = jobIn(a.tab, assigned);
  if (sprite) return image(sprite).w(SPRITE_W).h(SPRITE_H).flex_none();
  const src = portraitPath(job);
  if (src) return image(src).w(PIC).h(PIC).flex_none();
  const p = a.program;
  if (!p?.icon) return div().w(PIC).h(PIC).flex_none();
  return p.tint
    ? svg(p.icon).size(PIC).flex_none().text_color(t.foreground)
    : image(p.icon).w(PIC).h(PIC).flex_none();
}

// Tag row: a small framed label, then "model · effort" when known.
function tag(label, model, t) {
  const color = label.builder ? t.unknown : t.accent;
  return h_flex()
    .w_full()
    .min_w(0)
    .h(16)
    .gap(6)
    .items_center()
    .child(
      div()
        .flex_none()
        .px(5)
        .border(1)
        .border_color(color)
        .text_size(10)
        .text_color(color)
        .child(label.text),
    )
    .when(model !== null, (el) => el.child(modelLine(model, t)));
}

function modelLine(model, t) {
  return div().flex_1().min_w(0).truncate().text_size(11).text_color(t.dim).child(model);
}

export default class SerenityAgents extends View {
  init(_props, cx) {
    this.jobs = {};
    this.cache = {};
    this.remote = {};
    this.tick = 0;
    this.started = Date.now();
    this.nextFrame = null;
    this.seen = new Set();
    this.watching = false;
    this.width = null;
    this.loadJobs(cx);
    this.load(cx);
    this.loadRemote(cx);
    this.watch(cx);
    // 資料是數字，最多 30 秒看一次就夠；也讓「舊」標記自己出現，順便重試監看。
    cx.timer.every(30000, (cx) => {
      this.load(cx);
      this.watch(cx);
      // 遠端每 60 秒讀一次，跟 statusLine 的更新間隔一樣；遠端資料夾不能監看。
      if (++this.tick % 2 === 0) this.loadRemote(cx);
    });
  }

  // 監看快取資料夾：有變更就重讀。資料夾不存在或不被允許時結束迴圈，
  // 交給上面的計時器每 30 秒重試，不會變成緊迴圈。
  watch(cx) {
    if (this.watching) return;
    this.watching = true;
    cx.spawn(async (cx) => {
      let quick = 0;
      for (;;) {
        let changed;
        const started = Date.now();
        try {
          changed = await watchFolder(SESSIONS_DIR);
        } catch {
          break;
        }
        // 立刻回來又沒有任何變更，代表監看沒真的生效，也別讓它空轉。
        quick = Date.now() - started < 500 && (changed ?? []).length === 0 ? quick + 1 : 0;
        if (quick >= 3) break;
        this.load(cx);
      }
      this.watching = false;
    });
  }

  loadJobs(cx) {
    cx.spawn(async (cx) => {
      const text = await readTextFile(JOBS_FILE).catch(() => null);
      let jobs = {};
      try {
        const parsed = JSON.parse(text);
        if (parsed !== null && typeof parsed === "object" && !Array.isArray(parsed)) jobs = parsed;
      } catch {
        jobs = {};
      }
      this.jobs = jobs;
      cx.notify();
    });
  }

  // 每個本機 agent 讀自己那份快取；遠端的由 loadRemote 讀。
  load(cx) {
    const wanted = [];
    for (const a of agents()) {
      const path = cachePath(HOME, a.address);
      if (path === null) continue;
      this.seen.add(a.address);
      wanted.push({ address: a.address, path });
    }
    cx.spawn(async (cx) => {
      const next = {};
      for (const w of wanted) {
        const text = await readTextFile(w.path).catch(() => null);
        next[w.address] = parseCache(text);
      }
      this.cache = next;
      cx.notify();
    });
  }

  // 遠端 agent 讀它那台的快取檔（透過 Herdr 原有的連線，不執行指令）；連不上就是 null，畫面顯示「—」。
  loadRemote(cx) {
    const wanted = [];
    for (const a of agents()) {
      const r = remoteCachePath(a.address);
      if (r === null) continue;
      this.seen.add(a.address);
      wanted.push({ address: a.address, ...r });
    }
    if (wanted.length === 0) return;
    cx.spawn(async (cx) => {
      const next = {};
      for (const w of wanted) {
        const text = await readTextFile(w.path, { on: w.on }).catch(() => null);
        next[w.address] = parseCache(text);
      }
      this.remote = next;
      cx.notify();
    });
  }

  // 動圖換格：視窗在前景才排下一次換格（只排一個），換格時重畫一次；
  // 視窗不在前景（縮到 Dock、切到別的 App）就停在第一格、不排計時器，完全不重畫。
  sprites(list, cx) {
    // window() 可能是 null（視窗還沒建好、或在 herdr-app check 裡）：當成不在前景。
    const live = window()?.active === true;
    const elapsed = Date.now() - this.started;
    let wait = Infinity;
    const out = {};
    for (const a of list) {
      const frames = spriteFrames(jobIn(a.tab, this.assigned), a.status);
      if (!frames) continue;
      if (!live) {
        out[a.address] = frames[0].path;
        continue;
      }
      const f = frameAt(frames, elapsed);
      wait = Math.min(wait, f.wait);
      out[a.address] = frames[f.index].path;
    }
    this.nextFrame?.cancel();
    this.nextFrame = Number.isFinite(wait)
      ? cx.timer.after(Math.max(wait, 16), (cx) => {
          this.nextFrame = null;
          cx.notify();
        })
      : null;
    return out;
  }

  card(a, sprite, t, live) {
    const cache = this.cache[a.address] ?? this.remote[a.address] ?? null;
    // blocked 一眼看得出來：框線與狀態文字都用 t.blocked，蓋過 focused 的 t.accent。
    const frame = a.status === "blocked" ? t.blocked : a.focused ? t.accent : t.border;
    const statusColor = a.status === "blocked" ? t.blocked : t[a.status] ?? t.dim;
    const job = jobIn(a.tab, this.assigned);
    const who = castName(job);
    const ink = speechColor(job);
    // Idle is nobody talking: the subtitle goes dim. Otherwise it is in the speaker's own colour.
    const speech = a.status === "idle" || !ink ? t.dim : ink;
    const label = appLabel(a.app);
    const model = modelText(cache?.model, cache?.effort);
    const tab = live.tabs.get(a.tab);
    const task = taskTitle({
      title: a.title,
      address: a.address,
      programName: a.program?.name,
      programKey: a.program?.key,
      sessionName: cache?.name,
      tabName: tab?.name,
      tabNamed: tab?.named,
    });
    // Where it is: the space, then the tab (its own name unless that is already the title).
    const tabText = tab?.named ? (tab.name === task ? null : tab.name) : `tab ${a.tab_name || a.tab_index}`;
    const where = [a.space_name, tabText].filter(Boolean).join(" · ");
    const lines = speechLines(a.status, live.said.get(a.address), live.cols, job, lineSeed(a));
    return v_flex()
      .id(`serenity-${a.address}`)
      .w_full()
      .flex_none()
      .p(8)
      .gap(6)
      .bg(`${t.surface}c8`)
      .border(1)
      .border_color(frame)
      .cursor_pointer()
      .hover((s) => s.bg(t.hover))
      .on_click(() => run("agent.focus", { terminal: a.address }))
      // The middle button closes the agent: its pane (which ends it), or the terminal itself
      // when it has no pane of its own (a sub-agent).
      .on_mouse_down("middle", (_e, cx) => {
        cx.stop_propagation();
        if (panes().some((p) => p.pane === a.pane)) run("pane.close", { pane: a.pane });
        else run("terminal.kill", { terminal: a.address });
      })
      .on_hover(sentence(`Talk to ${who ?? (a.tab_name || a.address)}`))
      .child(
        h_flex()
          .w_full()
          .min_w(0)
          .gap(10)
          .items_center()
          .child(portrait(a, this.assigned, sprite, t))
          .child(
            v_flex()
              .flex_1()
              .min_w(0)
              .gap(4)
              .child(
                h_flex()
                  .w_full()
                  .min_w(0)
                  .gap(8)
                  .items_center()
                  // The character's name, in their colour.
                  .child(
                    div().flex_1().min_w(0).truncate().font_family(SPEECH_FONT).text_size(16).line_height("16px")
                      .text_color(ink ?? t.foreground).child(who ? who.toUpperCase() : a.tab_name || a.address),
                  )
                  // A dot in the status colour keeps the theme's meaning; the words are the character's.
                  .child(div().flex_none().size(7).bg(statusColor)),
              )
              // What it is working on: up to two lines.
              .child(
                div().w_full().min_w(0).max_h(34).overflow_hidden().whitespace_normal().line_height("17px")
                  .text_color(task ? t.foreground : t.dim)
                  .when(Boolean(task), (el) => el.font_semibold())
                  .child(task ?? "No task yet"),
              )
              .child(div().w_full().min_w(0).truncate().text_size(11).text_color(t.dim).child(where))
              // Program tag: gold for Claude, purple for builders (orange means blocked).
              // Claude: model on the tag row. Builders: model on its own row, so long names fit.
              .when(Boolean(label), (el) => el.child(tag(label, label.builder ? null : model, t)))
              .when(Boolean(label?.builder) && model !== null, (el) => el.child(h_flex().w_full().min_w(0).child(modelLine(model, t)))),
          ),
      )
      // The subtitle: what the agent says it is doing. Always two lines tall, so cards keep their height.
      .child(
        v_flex()
          .w_full()
          .min_w(0)
          .h(32)
          .flex_none()
          .children(
            lines.map((line) =>
              div().w_full().min_w(0).h(16).truncate().font_family(SPEECH_FONT).text_size(16).line_height("16px")
                .text_color(speech).child(line),
            ),
          ),
      );
  }

  render(cx) {
    const pins = shared("firefly.pins");
    const t = skin(theme(), shownRoom(spaces(), pins));
    const list = agents();
    this.assigned = assignJobs(spaces(), list, this.jobs, pins);
    setAgentOrder(list.map((a) => a.address));
    // 剛出現的 agent 先補讀一次快取，不用等下一次計時器。
    const fresh = list.filter((a) => !this.seen.has(a.address));
    if (fresh.some((a) => cachePath(HOME, a.address) !== null)) this.load(cx);
    if (fresh.some((a) => remoteCachePath(a.address) !== null)) this.loadRemote(cx);
    const sprites = this.sprites(list, cx);
    // What each agent says it is doing right now: the `msg` of its status report.
    const said = new Map();
    for (const term of terminals()) {
      if (typeof term?.report?.msg === "string") said.set(term.address, term.report.msg);
    }
    const tabs = new Map(spaces().flatMap((s) => s.tabs ?? []).map((tab) => [tab.id, tab]));
    const cols = this.width ? Math.max(8, Math.floor((this.width - CARD_INSET) / SPEECH_CELL)) : DEFAULT_COLS;
    const live = { said, tabs, cols };
    return v_flex()
      .id("who")
      .size_full()
      .min_h(0)
      // The block's width in the px written here (the reported size is in window px, zoom included).
      .on_size_change((size, cx) => {
        const width = Math.round(size.width / (Number(settings().zoom) || 1));
        if (width === this.width) return;
        this.width = width;
        cx.notify();
      })
      .text_color(t.foreground)
      .text_size(13)
      .child(
        v_flex()
          .flex_1()
          .min_h(0)
          .gap(6)
          .p(6)
          .overflow_y_scrollbar()
          .children(list.map((a) => this.card(a, sprites[a.address] ?? null, t, live)))
          .when(list.length === 0, (el) =>
            el.child(div().p(8).text_size(12).text_color(t.dim).child("No agents")),
          ),
      );
  }
}
