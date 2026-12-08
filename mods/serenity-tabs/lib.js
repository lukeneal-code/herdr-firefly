// 旅人卡片 MOD 的純函式：不碰 herdr / gpui-kit，可以被 node 直接載入測試。
// 這裡只做資料處理；讀快取、畫畫面都在 main.js。

// The five rooms of Serenity. A space is one of them (roomOf): its colours paint the window (skin,
// and the theme named here), its picture stands beside the space and its sting plays on arrival.
// The crew is the same nine everywhere; `host` is whose room it is, and who its first tab gets.
export const ROOMS = ["cargo", "bridge", "engine", "galley", "shuttle"];
const ROOM = {
  cargo: { name: "Cargo Bay", theme: "firefly", host: "mal" },
  bridge: { name: "The Bridge", theme: "firefly-bridge", host: "wash" },
  engine: { name: "Engine Room", theme: "firefly-engine", host: "kaylee" },
  galley: { name: "The Galley", theme: "firefly-galley", host: "book" },
  shuttle: { name: "Inara's Shuttle", theme: "firefly-shuttle", host: "inara" },
};
const known = (room) => typeof room === "string" && Object.hasOwn(ROOM, room);
export const roomName = (room) => (known(room) ? ROOM[room].name : null);
export const roomTheme = (room) => (known(room) ? ROOM[room].theme : null);
export const placePath = (room) => (known(room) ? `mods/serenity-spaces/art/${room}.png` : null);
export const stingName = (room) => (known(room) ? `arrive-${room}` : null);

// The crew. jobs.json pins a tab name to one of these.
export const JOBS = ["mal", "zoe", "wash", "inara", "jayne", "kaylee", "simon", "river", "book"];

// A number made from an id: always the same for that id, unrelated from one id to the next.
const pickFrom = (id) => [...id].reduce((n, c) => (n * 31 + c.codePointAt(0)) % 9973, 7);

// Which room each space is: Map of space id -> room.
//  1. A name pinned in rooms.json gets that room.
//  2. Every other space starts from a pick made from its own id and takes the next room no space
//     has yet. Herdr's ids are random, so a new space's room is too, and it keeps it when other
//     spaces open, close or move. Rooms repeat only once all five are in use.
export function roomOf(spaces, pins) {
  const out = new Map();
  const list = (spaces ?? []).filter((s) => s && typeof s.id === "string");
  const used = new Set();
  for (const s of list) {
    const pin = pins && typeof pins === "object" && typeof s.name === "string" && Object.hasOwn(pins, s.name) ? pins[s.name] : null;
    if (known(pin)) { out.set(s.id, pin); used.add(pin); }
  }
  for (const s of list) {
    if (out.has(s.id)) continue;
    if (ROOMS.every((e) => used.has(e))) used.clear();
    const start = pickFrom(s.id);
    const room = ROOMS.map((_, i) => ROOMS[(start + i) % ROOMS.length]).find((e) => !used.has(e));
    out.set(s.id, room);
    used.add(room);
  }
  return out;
}

// The shown space's room (the first space's when none is shown yet; the cargo bay with no spaces).
export function shownRoom(spaces, pins) {
  const list = spaces ?? [];
  const shown = list.find((s) => s?.active) ?? list[0];
  return (shown && roomOf(list, pins).get(shown.id)) || "cargo";
}

// rooms.json as read, kept to what roomOf understands: { "space name": "engine", ... }.
export function cleanPins(value) {
  const out = {};
  if (value === null || typeof value !== "object" || Array.isArray(value)) return out;
  for (const key of Object.keys(value)) if (known(value[key])) out[key] = value[key];
  return out;
}

// A room's colours laid over the theme's: the bars recolour in the same frame as the space
// changes, without waiting for the window's theme to follow (and where it can't follow at all).
// BEGIN ROOM_SKINS (written by tools/themes/build.py)
const ROOM_SKINS = {
  cargo: {"background": "#1d1712", "foreground": "#d4c9bf", "muted": "#a69889", "dim": "#7f7162", "accent": "#c09c6e", "accent_foreground": "#1d1712", "solid": "#d4c9bf", "solid_foreground": "#1d1712", "selection": "#453829", "selected": "#c09c6e30", "working": "#69acb9", "blocked": "#c86f66", "done": "#c2a76a", "idle": "#756a5e", "unknown": "#a790ba", "canvas": "#19130e", "chrome": "#221c17", "surface": "#221c17", "popover": "#251f1a", "raised": "#302a24", "hover": "#c09c6e1c", "border": "#a1836638", "input": "#29241e", "ansi0": "#1d1712", "ansi1": "#d48b86", "ansi2": "#86ad8a", "ansi3": "#bba670", "ansi4": "#80a2c2", "ansi5": "#b594b4", "ansi6": "#77acad", "ansi7": "#c4b9af", "ansi8": "#746a5f", "ansi9": "#e7a19b", "ansi10": "#9cc1a0", "ansi11": "#ceb987", "ansi12": "#98b7d5", "ansi13": "#c9aac8", "ansi14": "#91c1c2", "ansi15": "#dfd8cf"},
  bridge: {"background": "#13191f", "foreground": "#c2cdd6", "muted": "#8d9daa", "dim": "#667683", "accent": "#77a8c8", "accent_foreground": "#13191f", "solid": "#c2cdd6", "solid_foreground": "#13191f", "selection": "#2b3c48", "selected": "#77a8c830", "working": "#68aeae", "blocked": "#c96f66", "done": "#c2a76a", "idle": "#616e78", "unknown": "#a492bc", "canvas": "#0f141a", "chrome": "#171e23", "surface": "#171e23", "popover": "#1b2127", "raised": "#252c32", "hover": "#77a8c81c", "border": "#9c856338", "input": "#1f252b", "ansi0": "#13191f", "ansi1": "#d48b8c", "ansi2": "#8aac86", "ansi3": "#c0a471", "ansi4": "#7da3c0", "ansi5": "#b394b7", "ansi6": "#79adaa", "ansi7": "#b2bdc6", "ansi8": "#626d78", "ansi9": "#e8a0a2", "ansi10": "#a1c19d", "ansi11": "#d2b888", "ansi12": "#95b9d4", "ansi13": "#c7abcb", "ansi14": "#91c1be", "ansi15": "#d1dae2"},
  engine: {"background": "#211613", "foreground": "#dac8c0", "muted": "#af958b", "dim": "#886e64", "accent": "#d69270", "accent_foreground": "#211613", "solid": "#dac8c0", "solid_foreground": "#211613", "selection": "#48362d", "selected": "#d6927030", "working": "#70ae9a", "blocked": "#c96f66", "done": "#c3a76b", "idle": "#7c6860", "unknown": "#ad8fb6", "canvas": "#1b120e", "chrome": "#251a17", "surface": "#251a17", "popover": "#291e1a", "raised": "#342824", "hover": "#d692701c", "border": "#a7806e38", "input": "#2d221e", "ansi0": "#211613", "ansi1": "#d48c82", "ansi2": "#83ad8d", "ansi3": "#b8a770", "ansi4": "#83a1c3", "ansi5": "#b893b1", "ansi6": "#78acb0", "ansi7": "#cab8b0", "ansi8": "#7b6860", "ansi9": "#e7a298", "ansi10": "#9ac2a3", "ansi11": "#cbbb88", "ansi12": "#9bb7d6", "ansi13": "#ccaac6", "ansi14": "#91c1c4", "ansi15": "#e5d6d0"},
  galley: {"background": "#1c1810", "foreground": "#d1cbbc", "muted": "#a29a85", "dim": "#7b735e", "accent": "#8bab80", "accent_foreground": "#1c1810", "solid": "#d1cbbc", "solid_foreground": "#1c1810", "selection": "#323d2e", "selected": "#8bab8030", "working": "#6eabc0", "blocked": "#c96f66", "done": "#c2a76a", "idle": "#726c5b", "unknown": "#a990b8", "canvas": "#17130c", "chrome": "#201c14", "surface": "#201c14", "popover": "#242018", "raised": "#2e2b22", "hover": "#8bab801c", "border": "#94886238", "input": "#28241c", "ansi0": "#1c1810", "ansi1": "#d48c84", "ansi2": "#84ad8b", "ansi3": "#baa771", "ansi4": "#82a2c3", "ansi5": "#b793b3", "ansi6": "#78acaf", "ansi7": "#c0bbac", "ansi8": "#726c5d", "ansi9": "#e8a19a", "ansi10": "#9cc2a2", "ansi11": "#ccba87", "ansi12": "#99b7d6", "ansi13": "#cbaac7", "ansi14": "#91c1c3", "ansi15": "#ddd9cd"},
  shuttle: {"background": "#201617", "foreground": "#dbc7c9", "muted": "#b09498", "dim": "#886d71", "accent": "#d58f97", "accent_foreground": "#201617", "solid": "#dbc7c9", "solid_foreground": "#201617", "selection": "#493537", "selected": "#d58f9730", "working": "#77ae92", "blocked": "#c96f66", "done": "#c2a76b", "idle": "#7d676a", "unknown": "#9b94c0", "canvas": "#1c1113", "chrome": "#251a1c", "surface": "#251a1c", "popover": "#291d1f", "raised": "#34282a", "hover": "#d58f971c", "border": "#99866338", "input": "#2d2224", "ansi0": "#201617", "ansi1": "#d48b88", "ansi2": "#87ad89", "ansi3": "#bda671", "ansi4": "#7fa2c2", "ansi5": "#b594b5", "ansi6": "#78adad", "ansi7": "#cbb7b9", "ansi8": "#7b676a", "ansi9": "#e7a19e", "ansi10": "#9ec19f", "ansi11": "#cfb987", "ansi12": "#97b8d5", "ansi13": "#c9abc9", "ansi14": "#91c1c0", "ansi15": "#e6d5d8"},
};
// END ROOM_SKINS
export function skin(base, room) {
  return known(room) && ROOM_SKINS[room] ? { ...base, ...ROOM_SKINS[room] } : base;
}
// One colour of a room's, for a mark that is its own whatever space is shown.
export function roomColor(room, key, fallback) {
  return (known(room) && ROOM_SKINS[room]?.[key]) || fallback;
}

// Each character speaks in their own colour, as in the adventure games, and in their own words:
// `lines` is what they might say for each status, one of which is picked each time an agent's
// status changes (castLine). Kept plain enough to read as a status at a glance.
// The limits (tools/lines/verify.mjs): blocked and done fit one line of 29, working and idle two.
// Keep `id: { name, speech` on one line: tools/themes/build.py reads the speech colours from it.
const CAST = {
  mal: { name: "Mal", speech: "#c9a06e", lines: {
    working: ["Still flyin'.", "Keepin' her in the sky.", "Got a job. Doin' the job.", "Aimin' to misbehave.",
      "Might have us a plan.", "Just a little thrillin' heroics."],
    blocked: ["Need a word. Now.", "We got a wrinkle.", "This ain't goin' smooth.", "Your call. Make it quick.",
      "Well. Here's a complication.", "Little help, if you please."],
    done: ["Job's done. We got paid.", "Done. We're still flyin'.", "That went smooth. For once.",
      "Took the job, did the job.", "Done the impossible. Mighty.", "It's done. That's enough."],
    idle: ["Takin' in the Black.", "No job. Yet.", "Quiet. Don't trust it.", "Mighty fine day, so far.",
      "I'm thinkin'. Don't rush me.", "Just a ship and some sky."],
  } },
  zoe: { name: "Zoe", speech: "#a8aa7a", lines: {
    working: ["On it, sir.", "Handling it.", "Working. Quietly.", "Covering it, sir.", "Steady. Nearly there.",
      "Doing the job, sir."],
    blocked: ["Sir. Need you here.", "Sir? A problem.", "Need a decision, sir.", "Can't go on without you.",
      "Sir. I think we're stuck.", "This one's yours, sir."],
    done: ["Done. No one got shot.", "Done, sir.", "Handled.", "It's done. Clean, too.", "Job's finished, sir.",
      "Done. Nothing exploded."],
    idle: ["Standing by, sir.", "Watching the door.", "Quiet. I'll take it.", "Cleaning the carbine.",
      "Waiting on orders.", "Still here, sir."],
  } },
  wash: { name: "Wash", speech: "#7fb0b5", lines: {
    working: ["Flying. Leaf on the wind.", "I am a leaf on the wind.", "Steering. Mostly on purpose.",
      "Doing some fancy flying.", "Hang on, this gets clever.", "Yes, yes, this is fine."],
    blocked: ["Uh, little help up here?", "Oh god, oh god. Come look.", "This landing needs you.",
      "Curse this sudden betrayal!", "Captain? Bit of a snag.", "I'd like you here now."],
    done: ["Landed. Nobody died!", "Down, safe. I'm amazing.", "And that's how it's done.",
      "Parked her. Gently, even.", "Done! Was there ever doubt?", "We live! Again!"],
    idle: ["Just me and the dinosaurs.", "Rawr. Rawr, says the rex.", "Autopilot's got it. Probably.",
      "Feet up. Stars out.", "Anyone want to hear a joke?", "Wearing the good shirt."],
  } },
  inara: { name: "Inara", speech: "#d58a94", lines: {
    working: ["One moment. I'm working.", "Attending to it now.", "This wants a light touch.",
      "Patience. It's an art.", "It's going beautifully.", "Let me see it done well."],
    blocked: ["I need you. Do knock.", "A moment of your time?", "This needs your answer.",
      "I'd rather not guess. Come.", "We should talk. Soon.", "Your word, if you would."],
    done: ["It's done. Graciously.", "Finished, and done well.", "All settled. You're welcome.", "It's done. Tea?",
      "There. Quite lovely.", "Concluded, with some grace."],
    idle: ["Pouring tea.", "The shuttle is quiet.", "At rest. Do knock first.", "Lighting the incense.",
      "Between engagements.", "Enjoying the stillness."],
  } },
  jayne: { name: "Jayne", speech: "#d6905c", lines: {
    working: ["Workin'. Quit starin'.", "I'm on it. Back off.", "Doin' it. Ain't thinkin'.", "Me and Vera got this.",
      "Gettin' it done. Loudly.", "Workin'. This better pay."],
    blocked: ["Hey! Need you here.", "I ain't guessin'. Get here.", "Somethin's wrong. Fix it.",
      "Hey. This ain't my job.", "You gonna help or what?", "Stuck. Don't laugh."],
    done: ["Done. Where's my cut?", "Done. I'll be in my bunk.", "Finished. Pay up.", "Did it. Didn't even shoot.",
      "Done. Let's be bad guys.", "That's done. I'm eatin'."],
    idle: ["Cleanin' Vera.", "Wearin' the cunning hat.", "Bored. Somethin' to shoot?", "Liftin' weights. Go away.",
      "Ain't doin' nothin'. So?", "Thinkin' 'bout my cut."],
  } },
  kaylee: { name: "Kaylee", speech: "#93b384", lines: {
    working: ["She's hummin' along.", "Coaxin' her along, Cap'n.", "Just need a little time.",
      "Fixin' her up real nice.", "She's talkin' to me. Listen.", "Elbow deep. Happy as can be."],
    blocked: ["Cap'n? Need a hand here.", "Cap'n, she ain't happy.", "Oh! Come look at this.",
      "I can't fix this alone.", "Somethin's catchin'. Help?", "Need a part. Or you."],
    done: ["All done. Shiny!", "She's purrin' again!", "Fixed! Ain't she pretty?", "Good as new. Better, even.",
      "Done! Everything's shiny.", "There. Told you she'd fly."],
    idle: ["Sittin' with the engine.", "Strawberries! Just sayin'.", "Just listenin' to her turn.",
      "Nothin' broke. Yet.", "Wishin' for a pretty dress.", "Swingin' in my hammock."],
  } },
  simon: { name: "Simon", speech: "#8ca7ca", lines: {
    working: ["Operating. Steady now.", "Proceeding. Carefully.", "One moment. Precision.",
      "I can do this. I trained.", "Working. Please don't hover.", "Hands steady. Nearly done."],
    blocked: ["I need you. Urgently.", "I need a second opinion.", "This is beyond my remit.",
      "Complications. Come here.", "I can't proceed alone.", "Captain. It's serious."],
    done: ["Done. Patient's stable.", "Closed up. Clean work.", "It's done. Top three percent.",
      "Finished. No casualties.", "Done. Properly, I'd add.", "Success. I'm as surprised."],
    idle: ["Checking on River.", "Tidying the infirmary.", "Resting. In a waistcoat.",
      "Reading. Don't tell Jayne.", "Nothing to treat. Good.", "Being proper. As usual."],
  } },
  river: { name: "River", speech: "#b29bd0", lines: {
    working: ["Shh. I'm listening to it.", "It's all in pieces. Fixing.", "Counting. Don't interrupt.",
      "I can see how it ends.", "The numbers are behaving.", "Two by two. Almost there."],
    blocked: ["You have to come. Now.", "It won't tell me. Ask it.", "Too many voices. Help.",
      "It's waiting for you.", "I can't see past this part.", "You already know. Come."],
    done: ["It's finished. I knew.", "Solved it. With my brain.", "All the pieces fit now.",
      "Done. It was always done.", "Done. No power could stop me.", "Quiet now. It's happy."],
    idle: ["Bare feet. Cold floor.", "Listening to the Black.", "I can hear the stars turn.",
      "Dancing. Nobody's looking.", "Also, I can kill you with my brain.", "The ship's asleep. I'm not."],
  } },
  book: { name: "Shepherd Book", speech: "#a8a9ad", lines: {
    working: ["Tending to it, son.", "Patience. The work goes on.", "Walking the path. Steady.",
      "Reading on. Nearly there.", "A little faith, a little time.", "Good work takes its time."],
    blocked: ["A word, if I may.", "I'd welcome your counsel.", "A crossroads. Your choice.",
      "Son, this needs your hand.", "I can't go on without you.", "A question for you, Captain."],
    done: ["It is done. Amen.", "Finished. And honestly so.", "The work is done. Rest now.",
      "Done. I'll say a blessing.", "It's done. Go in peace.", "All mended. Praise be."],
    idle: ["Reading the good book.", "Minding the garden.", "At prayer. Do come in.", "Don't ask about the hair.",
      "Just a Shepherd, resting.", "A quiet hour. I'll take it."],
  } },
};
export function castName(job) {
  return typeof job === "string" && Object.hasOwn(CAST, job) ? CAST[job].name : null;
}
export function speechColor(job) {
  return typeof job === "string" && Object.hasOwn(CAST, job) ? CAST[job].speech : null;
}

// What anyone says for a status, when the tab has no character.
const LINES = { working: "Working on it.", blocked: "I need you.", done: "It's done.", idle: "..." };
// The agent's own words for what it is doing right now (its OSC 7501 report's `msg`) are capped here.
const SAID_MAX = 120;

// Everything a character might say for a status ([] when they have nothing of their own).
export function castLines(job, status) {
  const own = typeof job === "string" && Object.hasOwn(CAST, job) ? CAST[job].lines : null;
  return own && Object.hasOwn(own, status) ? own[status] : [];
}

// What picks an agent's line: the same for as long as its status stands, so its card, its toast and
// its banner agree and nothing flickers between frames; different the next time the status changes.
export function lineSeed(agent) {
  return `${agent?.address ?? ""}:${agent?.since ?? ""}`;
}

// A character's own line for a status, picked by `seed` (lineSeed; their first without one), else
// the plain one. The status is part of the pick: done turning to idle keeps `since`.
export function castLine(job, status, seed) {
  const own = castLines(job, status);
  if (own.length > 0) return own[seed ? pickFrom(`${seed}:${status}`) % own.length : 0];
  return Object.hasOwn(LINES, status) ? LINES[status] : String(status ?? "");
}

// The subtitle under a character: at most two lines of `cols` characters.
//  working: what the agent says it is doing, else the character's line;
//  blocked: the character's line and, when the agent says why, that on the second line;
//  anything else: the character's line.
export function speechLines(status, msg, cols, job, seed) {
  const stock = castLine(job, status, seed);
  const said = shortPaths(cleanText(msg, SAID_MAX));
  if (status === "working" && said) return wrapLines(said, cols, 2);
  if (status === "blocked" && said) return [...wrapLines(stock, cols, 1), ...wrapLines(said, cols, 1)];
  return wrapLines(stock, cols, 2);
}

// "Reading /private/tmp/a/b/shot.png" says more as "Reading …/b/shot.png": a file path of four or
// more parts keeps its last two.
function shortPaths(text) {
  if (text === null) return null;
  return text.split(" ").map((word) => {
    if (!/^(?:~|\.{0,2})\//.test(word)) return word;
    const parts = word.split("/").filter(Boolean);
    return parts.length > 3 ? `…/${parts.slice(-2).join("/")}` : word;
  }).join(" ");
}

// Word-wraps for the pixel font, where every character is one cell wide: at most `maxLines` lines
// of `cols` characters, ending in "…" when text is left over. A word longer than a line is split.
export function wrapLines(text, cols, maxLines) {
  const width = Math.max(1, Math.floor(cols) || 1);
  const limit = Math.max(1, Math.floor(maxLines) || 1);
  const lines = [];
  let line = [];
  for (const word of String(text ?? "").split(/\s+/).filter(Boolean)) {
    let rest = [...word];
    while (rest.length > 0) {
      const room = width - line.length - (line.length > 0 ? 1 : 0);
      if (rest.length <= room) {
        if (line.length > 0) line.push(" ");
        line.push(...rest);
        rest = [];
      } else if (line.length > 0) {
        lines.push(line);
        line = [];
      } else {
        lines.push(rest.slice(0, width));
        rest = rest.slice(width);
      }
    }
  }
  if (line.length > 0) lines.push(line);
  if (lines.length > limit) {
    const last = lines[limit - 1];
    lines.length = limit;
    lines[limit - 1] = [...(last.length >= width ? last.slice(0, width - 1) : last), "…"];
  }
  return lines.map((l) => l.join(""));
}

// A terminal title without the status glyphs programs put in front ("✳ Fix the login").
// The same rule as Herdr's own agents list (mods/sheet-side/agents.js).
export function cleanTitle(title) {
  const text = cleanText(title, 200) ?? "";
  return text.replace(/^(?:\[ [!.] \] |[✋⏳]️?(?=\s)|(?!(?:\p{Emoji}️|[#*]⃣))[^\p{L}\p{N}\p{Ps}\p{Pi}\p{Emoji_Presentation}])+/u, "").trim();
}

// What an agent is working on, for people: its terminal title when the title says something
// (not its address, its program's name, a folder path or user@host), else its session name,
// else the name the person gave its tab. null when nothing says.
export function taskTitle({ title, address, programName, programKey, sessionName, tabName, tabNamed } = {}) {
  const raw = typeof title === "string" ? title : "";
  const live = cleanTitle(raw);
  const lower = live.toLowerCase();
  const same = (other) => typeof other === "string" && other.trim().toLowerCase() === lower;
  const path = /^[~/]|^[A-Za-z]:\\/.test(raw.replace(/^[^\p{L}\p{N}~/]+/u, ""));
  if (live !== "" && !path && !live.includes("@") && !same(address) && !same(programName) && !same(programKey)) return live;
  const session = cleanName(sessionName);
  if (session !== null) return session;
  return tabNamed === true ? cleanText(tabName, NAME_MAX) : null;
}

const JOB_SET = new Set(JOBS);
const SESSIONS_DIR = "data/traveler/sessions";
const PORTRAITS_DIR = "mods/serenity-agents/art";
const SPRITES_DIR = "mods/serenity-agents/sprites";

// 本機終端機代號：跟 scripts/traveler-statusline.mjs 寫檔名的規則一致，不收路徑字元。
const LOCAL_ID = /^[A-Za-z0-9][A-Za-z0-9_-]*$/;

// 字串欄位：去掉控制字元與文字方向控制字元、收斂空白、去頭尾，最多 max 字；
// 跟 scripts/traveler-statusline.mjs 同一套規則，讀的時候再擋一次。
function cleanText(value, max) {
  if (typeof value !== "string") return null;
  const s = value.replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029\u202a-\u202e\u2066-\u2069]/g, "").replace(/\s+/g, " ").trim();
  return s === "" ? null : [...s].slice(0, max).join("");
}

// session 名稱（Claude Code 的 /rename）最多 80 字。
const NAME_MAX = 80;
export function cleanName(value) {
  return cleanText(value, NAME_MAX);
}

// 模型與 effort 名稱比 session 名稱短：卡片上一行放得下就好。
const MODEL_MAX = 40;
function cleanModel(value) {
  return cleanText(value, MODEL_MAX);
}

// 分頁名稱配職業：完全相符才配，不分大小寫、忽略前後空白。
// 只掃自己的鍵，所以 constructor、__proto__ 這類原型鏈名稱不會誤中。
export function jobFor(name, jobs) {
  if (typeof name !== "string") return null;
  const wanted = name.trim().toLowerCase();
  if (wanted === "") return null;
  if (jobs === null || typeof jobs !== "object" || Array.isArray(jobs)) return null;
  for (const key of Object.keys(jobs)) {
    if (key.trim().toLowerCase() !== wanted) continue;
    const job = jobs[key];
    return typeof job === "string" && JOB_SET.has(job.trim()) ? job.trim() : null;
  }
  return null;
}

// Hands each tab one of the crew: Map of tab id -> job.
//  1. A name pinned in jobs.json gets its character, for the first tab with that name in its
//     space. A second tab with the same name is treated like any other tab.
//  2. The room's host (Wash on the bridge, Kaylee in the engine room) goes to the first tab that
//     has no character yet.
//  3. Every other tab starts from a pick made from its own id (so it tends to keep its face when
//     other tabs open, close or move) and takes the next of the crew nobody in that space is yet.
// Faces repeat within a space only once all nine are in use. A tab known only through an agent
// (its space not in the list) joins that agent's space, else the cargo bay.
export function assignJobs(spaces, agents, jobs, pins) {
  const rooms = roomOf(spaces, pins);
  const groups = new Map();   // space id -> { room, tabs }
  const seen = new Set();
  const add = (space, id, name) => {
    if (typeof id !== "string" || id === "" || seen.has(id)) return;
    seen.add(id);
    if (!groups.has(space)) groups.set(space, { room: rooms.get(space) ?? "cargo", tabs: [] });
    groups.get(space).tabs.push({ id, name: typeof name === "string" ? name : "" });
  };
  for (const s of spaces ?? []) for (const t of s?.tabs ?? []) add(s.id, t.id, t.name);
  for (const a of agents ?? []) add(a.space, a.tab, a.tab_name);
  const out = new Map();
  for (const { room, tabs } of groups.values()) {
    const cast = JOBS;
    const used = new Set();
    for (const t of tabs) {
      const job = jobFor(t.name, jobs);
      if (job && !used.has(job)) { out.set(t.id, job); used.add(job); }
    }
    for (const t of tabs) {
      if (out.has(t.id)) continue;
      if (cast.every((j) => used.has(j))) used.clear();
      const start = pickFrom(t.id);
      const order = [ROOM[room].host, ...Array.from({ length: cast.length }, (_, i) => cast[(start + i) % cast.length])];
      const job = order.find((j) => !used.has(j));
      out.set(t.id, job);
      used.add(job);
    }
  }
  return out;
}

// The character a tab was given, by tab id.
export function jobIn(tabId, assigned) {
  return typeof tabId === "string" ? assigned.get(tabId) ?? null : null;
}

// image() reads paths relative to the Herdr home; only known, drawn characters get one, so no path can escape.
export function portraitPath(job) {
  return drawn(job) ? `${PORTRAITS_DIR}/${job}.png` : null;
}

// The same portrait, large, for a macOS banner's picture.
export function bannerPath(job) {
  return drawn(job) ? `mods/serenity-toast/art/banner-${job}.png` : null;
}

// Sprite frames are sprites/<job>-<state>-<n>.png; each holds for its own number of milliseconds.
// 不用 GIF：image() 播 GIF 時每個螢幕更新週期都重畫整個視窗，縮到 Dock 也照畫；
// 逐格換圖只在換格那一刻重畫一次。
// BEGIN SPRITE_DELAYS (written by tools/sprites/build.py; milliseconds per frame)
const SPRITE_DELAYS = {
  mal: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [260, 180, 420, 160, 160, 340] },
  zoe: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [300, 120, 120, 300, 120, 460] },
  wash: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [260, 180, 260, 180, 140, 140, 320] },
  inara: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [300, 200, 240, 240, 200, 480] },
  jayne: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [240, 160, 160, 160, 240, 480] },
  kaylee: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [200, 140, 200, 140, 200, 420] },
  simon: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [320, 120, 120, 120, 300, 420] },
  river: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [320, 220, 220, 320, 220, 260] },
  book: { rest: [1800, 140, 900, 700], blocked: [220, 150, 170, 260], working: [520, 300, 160, 160, 420, 520] },
};
// END SPRITE_DELAYS
// A character has pictures once tools/sprites/build.py has drawn it.
function drawn(job) {
  return typeof job === "string" && JOB_SET.has(job) && Object.hasOwn(SPRITE_DELAYS, job);
}

// 全身動圖：working 揮劍、blocked 舉手、其餘狀態（done、idle、沒有狀態）都是休息。
// 回傳每一格的 { path, ms }；沒有動圖的職業回傳 null。
export function spriteFrames(job, status) {
  if (!drawn(job)) return null;
  const state = status === "working" || status === "blocked" ? status : "rest";
  return SPRITE_DELAYS[job][state].map((ms, i) => ({ path: `${SPRITES_DIR}/${job}-${state}-${i}.png`, ms }));
}

// 播了 elapsed 毫秒時該畫第幾格，以及離換下一格還有幾毫秒。
export function frameAt(frames, elapsed) {
  const total = frames.reduce((n, f) => n + f.ms, 0);
  let t = ((elapsed % total) + total) % total;
  for (let i = 0; i < frames.length; i++) {
    if (t < frames[i].ms) return { index: i, wait: frames[i].ms - t };
    t -= frames[i].ms;
  }
  return { index: 0, wait: frames[0].ms };
}

// 程式標籤：看 agent 自己回報的 app（OSC 7501），只認這三種；builder 沒有 HP/SP 的來源。
const APPS = new Map([
  ["claude-code", { text: "Claude", builder: false }],
  ["codex", { text: "Codex", builder: true }],
  ["opencode", { text: "OpenCode", builder: true }],
]);
export function appLabel(app) {
  const found = typeof app === "string" ? APPS.get(app) : undefined;
  return found ? { ...found } : null;
}

// 快取只給本機終端機；遠端代號（vps/t7）沒有本機檔案。
export function cachePath(appHomeDir, address) {
  if (typeof appHomeDir !== "string") return null;
  const base = appHomeDir.replace(/\/+$/, "");
  if (base === "") return null;
  if (typeof address !== "string" || !LOCAL_ID.test(address)) return null;
  return `${base}/${SESSIONS_DIR}/${address}.json`;
}

// 遠端 agent（imac/t1）：那台自己的 statusLine 寫在它的預設 Herdr 資料夾，
// readTextFile 帶 on 時相對路徑從那台的家目錄算起（2026-11-03 用 hc file read --on 實測）。
const MACHINE = /^[A-Za-z0-9][A-Za-z0-9._-]*$/;
export function remoteCachePath(address) {
  if (typeof address !== "string") return null;
  const parts = address.split("/");
  if (parts.length !== 2 || !MACHINE.test(parts[0]) || !LOCAL_ID.test(parts[1])) return null;
  return { on: parts[0], path: `.config/herdr-app/${SESSIONS_DIR}/${parts[1]}.json` };
}

// 快取內容：{ updatedAt, sessionName, model, effort }（其餘欄位這裡不用）。
// 單一欄位壞掉只讓該欄位變 null；updatedAt 不合法就整份當作讀不到。
export function parseCache(text) {
  if (typeof text !== "string" || text.trim() === "") return null;
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    return null;
  }
  if (data === null || typeof data !== "object" || Array.isArray(data)) return null;
  const updatedAt = data.updatedAt;
  if (typeof updatedAt !== "number" || !Number.isFinite(updatedAt) || updatedAt < 0) return null;
  return {
    updatedAt,
    name: cleanName(data.sessionName),
    model: cleanModel(data.model),
    effort: cleanModel(data.effort),
  };
}

// 卡片上的「模型 · effort」一行：沒有模型就不顯示（effort 單獨出現沒有意義）。
export function modelText(model, effort) {
  const m = cleanModel(model);
  if (m === null) return null;
  const e = cleanModel(effort);
  return e === null ? m : `${m} · ${e}`;
}
