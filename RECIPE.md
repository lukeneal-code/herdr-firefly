# Firefly

A layout for Herdr set aboard Serenity. Every space is one of five rooms on the ship, and every tab is one of her crew of nine, drawn as an animated pixel-art sprite that speaks in character. It is quiet on purpose: one dusty, low-glare palette for the whole ship, with each room changing only its accent; no frames, boxes or backdrops; nothing neon. The sounds are a fiddle, steel strings and an upright bass in the key of the show's theme, played low and mean, with a light moment now and then.

![Firefly](preview.png)

| Room | Accent | Space picture | Whose room (its first tab) | Arrival sound |
|---|---|---|---|---|
| Cargo Bay | leather tan | ribs, a catwalk, the airlock door, crates | Mal | the bass walks the flat seventh up to home, a boot heel lands, the guitar strikes home bare |
| The Bridge | blue-grey steel | the Black through the windows, the console, a dinosaur on watch | Wash | the fiddle alone, scraped: E flat falling to C over the open G |
| Engine Room | rust | the great wheel turning, a string of lights | Kaylee | a dead chug on low C, the slide growling up from the flat seventh to home |
| The Galley | the vine's faded green | the long table under its lamp, the painted vine | Shepherd Book | the light one: the guitar fingerpicked clean, fifth, home, major third, and a harmonic |
| Inara's Shuttle | silk rose | drapes, a lantern, the couch, a round port | Inara | a zheng, the fifth, up to E flat and down to home, over a bare fifth held low |

**How a space gets its room:**

- At random: a new space's room is picked from its id (Herdr's ids are random), taking the next room no open space has yet. Rooms repeat only once all five are in use.
- `mods/serenity-spaces/rooms.json` pins a space name to a room: `{ "my-project": "engine" }`. Values are `cargo | bridge | engine | galley | shuttle`. A pin applies as soon as the file is saved.

**The colours.** The whole ship shares one palette, the theme `firefly`: a sepia dark (background lightness 8.6 of 100), text at about 11:1 rather than 16:1, no pure white, and the terminal's colours in one band of 4.5 to 7.5:1. A room changes only its accent: the room's name in the header and the wash on a selected row. `blocked` is a brick red, `done` an old gold and `working` a grey sage. Nothing is neon: no colour, in the themes or the pixel art, is more saturated than `DUST` in `tools/dust.py` (OKLCH chroma 0.065). Two things may go further: `blocked` (0.09), so it still reads as an alarm, and the terminal's colours (0.13), which carry the work and Claude Code's colours on its ANSI theme. They are rich rather than neon because they stay dark, in the same 4.5 to 7.5:1 band.

**What you see:**

- **Left sidebar, 268px.** Header 46px with the shown space's room in its accent, footer 69px (Settings, Add machine).
- **Spaces** (half the sidebar). A 54px row per space with a 36px tile of its room's picture, the space's name, the room's name in that room's accent, and one dim git line ("3 uncommitted · 1 unpushed · no remote") when there is something to say. The shown space has a faint wash of its accent; nothing is framed. The **+** and cmd-n make a space with Claude Code already running in its first tab; cmd-n is the layout's own key (`keys.json`), which `install.sh` adds under `layout:firefly`.
- **Agents** (the other half). One card per agent from every space, unframed: a 72x96 animated sprite, the character's name in their own colour, what the agent is working on, the program and model in dim ("Claude · Opus 5.5"), a small status dot, and a two-line subtitle in a DOS pixel font. The focused agent's card has the accent wash; a blocked one has a thin brick-red bar down its left edge.
- **Tab bar, 42px.** The shown space's tabs, each with a 22px portrait, the character's name and "· task"; the shown tab is a raised fill, the rest plain. Then **+** (a new Claude Code tab; right-click for Herdr's full new menu), Files, Changes and Inbox.
- **Status bar, 28px.** Machine, branch, agent count and how many need you, and the palette's key.

**The crew.** The same nine in every room. A room's first tab is its host; the rest are handed out as tabs open, and faces repeat within a space only once all nine are in use. `mods/serenity-agents/jobs.json` pins a tab name to one of them (`mal | zoe | wash | inara | jayne | kaylee | simon | river | book`).

| Character | Working loop | Working | Blocked | Done | Idle |
|---|---|---|---|---|---|
| Mal | draws his pistol, looks along it, thumbs the hammer | Still flyin'. | Need a word. Now. | Job's done. We got paid. | Takin' in the Black. |
| Zoe | works the lever of her carbine | On it, sir. | Sir. Need you here. | Done. No one got shot. | Standing by, sir. |
| Wash | two plastic dinosaurs, and a betrayal | Flying. Leaf on the wind. | Uh, little help up here? | Landed. Nobody died! | Just me and the dinosaurs. |
| Inara | pours tea into a bowl | One moment. I'm working. | I need you. Do knock. | It's done. Graciously. | Pouring tea. |
| Jayne | runs a cloth along a very large rifle | Workin'. Quit starin'. | Hey! Need you here. | Done. Where's my cut? | Cleanin' Vera. |
| Kaylee | leans on a spanner until the nut gives | She's hummin' along. | Cap'n? Need a hand here. | All done. Shiny! | Sittin' with the engine. |
| Simon | readies a syringe | Operating. Steady now. | I need you. Urgently. | Done. Patient's stable. | Checking on River. |
| River | turns slowly on bare feet | Shh. I'm listening to it. | You have to come. Now. | It's finished. I knew. | Bare feet. Cold floor. |
| Shepherd Book | reads, and turns a page | Tending to it, son. | A word, if I may. | It is done. Amen. | Reading the good book. |

Those are the first of six lines each has for every status (`CAST` in `lib.js` holds them all). One is picked each time an agent's status changes, from the agent's address and the moment of the change, so its card, its toast and its banner say the same thing and the line holds until the status next changes. The same line can come up twice running.

**How it behaves:**

- **Colours.** The window keeps the one theme. The sidebar, tab bar and status bar carry the ship's palette and the shown room's accent themselves (`skin()` in `lib.js`), so the accent changes in the same frame as the space, and the bars keep their look whatever theme the window is on.
- **Sprites.** `working` runs the character's own loop. `blocked` is a four-frame talk loop. `done`, `idle` and no status share the resting pose, which blinks and fidgets.
- **Subtitles,** in the muted ink. Working: what the agent says it is doing, else the character's line. Blocked: the character's line and, when the agent says why, that on the second line. Otherwise the character's line; an idle one is dim.
- **Popups.** A notification about an agent shows as a toast in the voice of that agent's character, and as a macOS banner with their portrait.
- **Clicks.** A card focuses its agent; the middle button closes it. A tab selects, drags to reorder, double-clicks to rename; the middle button closes it.
- **Sounds,** only while this layout is shown, all in C:

  | Cue | When | What |
  |---|---|---|
  | `startup` | the layout opens | a boot on the deck, the bass growling under the bow; the guitar walks C, G, B flat, C and leans on E flat; the slide falls E flat to C; the heel again, home struck bare, the fiddle scraping over it |
  | `start` | an agent starts work | a pistol's hammer thumbed back, then one low C bent up from B flat |
  | `stop` | an agent stops while you watch | E flat pulled off to C, the bass and a boot heel under it |
  | `start-treat`, `stop-treat` | about one `start` or `stop` in six, never twice running | the light versions: picked notes and a whistle up to home; home with its major third and a harmonic |
  | `done` | an agent finished while you were away (Herdr's alert) | the guitar walks G, B flat, C, home is struck bare on a boot heel, the slide answers falling E flat to C, and one high harmonic at the end is the coin |
  | `blocked` | an agent needs you (Herdr's alert) | the bass growls on home twice under the bow, the fiddle shakes on the flat fifth against it, unresolved |
  | `tab`, `space`, `panel` | moving about | dead strings, picked hard: home; flat seventh then home; the fifth |
  | `arrive-<room>` | moving to a space that is another room | a short figure that comes home on that room's instrument |

  No arrival sound plays on opening, within 5 s of the opening cue, or within 1.5 s of the last one. Settings > Alerts > Play sounds turns all of it off.

**Built from:**

- Layout `layouts/firefly.json`: a sidebar (chrome header, spaces, agents, chrome footer), the tab bar, the panes with the Files, Changes and Inbox panel beside them, and the status bar. The pane's border and its focus line are both the theme colour `border` (a fifth-strength frame colour), so a focused pane is not lit up.
- Theme `firefly.json`, named like the layout, so Herdr offers it only there.
- `lib.js` holds the five rooms (`ROOMS`, `roomOf`, `shownRoom`), the crew (`CAST`, `JOBS`), `assignJobs`, the colours (`ROOM_SKINS`, `skin`, `roomColor`) and the frame delays. It exists in all six mods because a mod can't import from another mod's folder. Edit the `serenity-agents` copy and run `/usr/bin/python3 tools/libsync.py`; the two generators that write into it copy it too.
- `serenity-status` is the one block that is never hidden, so it runs the sounds and reads `rooms.json` for everyone (into shared `firefly.pins`). `sound.js`, the `Director`, plays the cues above. Herdr plays its own two alerts from `settings.json`, so while this layout is shown the Director points `sounds.done` and `sounds.blocked` at its files and puts back what was there when the layout goes away (kept in `data/serenity-status/alerts-before.json`).
- `serenity-chrome` (header and footer), `serenity-spaces`, `serenity-agents`, `serenity-tabs`, `serenity-toast`: each takes its colours through `skin()` and its characters through `assignJobs`.
- Shipped mods used: `pane`, `files`, `changes`, `inbox`, `menu`, `new-menu`, `picker`.
- Generators, run with `/usr/bin/python3` (needs numpy, scipy, Pillow; `lame` for MP3), in this order:
  1. `tools/themes/build.py` writes the theme and the `ROOM_SKINS` block (the palette with each room's accent) from one table, and refuses colours that fail its checks from every side: text that would not read (on the terminal or the bars, the nine speech colours included), anything that would glare, and anything more saturated than `tools/dust.py` allows.
  2. `tools/sprites/build.py` draws 127 frames (36x48 at 4x). `engine.py` is how a figure is drawn; `cast_crew.py` is who: head maps, costumes, props and each working loop. Every pixel goes through `dust()` (`tools/dust.py`) as it is written, which keeps a colour's hue and lightness and takes off any saturation above the ceiling: the palette stays as designed, the screen gets the dusty version. `verify.py` checks size, pixel grid, hard alpha and at most 16 colours a character. `close.py <out.png> <name or "crew">` renders a 6x close-up.
  3. `tools/art/build.py` draws the five room pictures, the nine portraits (and a 12x copy of each for banners) and the three icons, through the same `dust()`. It needs the sprites first: a portrait is the sprite's own head and shoulders.
  4. `tools/audio/key.py` measures the key of the show's main title from its 30 s store preview (nothing is kept) and writes `key.json`. `build.py` synthesises the fifteen cues on that home note; `verify.py` holds each to its declared notes, to limits on length, level and brightness, and keeps the major third out of all but the light ones.
- `install.sh` copies the layout, the theme and the `serenity-*` mods into the Herdr home (`$HERDR_APP_HOME`, else `~/.config/herdr-app`) and adds the layout's key. It also clears what earlier versions left there: the four per-room themes and the sky's two choices in `settings.json`. Then `herdr-app do layout.switch '{"name":"firefly"}'`. Coming from an earlier version, also run `herdr-app do app.theme '{"name":"firefly"}'` once while the layout is shown, since the window may still be on a room theme that is gone.
- Claude Code paints some things in its own colours (its spinner, notices, diffs), which a terminal theme can't reach. Its theme "Dark mode (ANSI colors only)" (`/config`, or `"theme": "dark-ansi"` in its settings) makes it use the terminal's colours, so this palette covers it too.
- The key: `key.py` reads the main title as B flat major's notes standing on C (the bass is on C and its fifth), 2.8 cents sharp, with both thirds of C in it. That is a folk tune on C with a flat seventh and a blue third, which is how it is usually written out. The cues take the minor side of it: home is a bare fifth on C with no third, E flat and B flat colour it, phrases fall to home or are bent up into it, and G flat is the note that leans. Three cues are light on purpose and take the major third: the galley's arrival and the two treats (`LIGHT` in `build.py`, `TREAT_ODDS` in `sound.js`).
- All art and audio is original and made in code. Nothing is sampled or traced from the programme and no cue quotes its theme or its score. This is a fan-made layout, not affiliated with or endorsed by the makers of Firefly. Code is derived from Traveler by Frank Lin and Herdr's built-in mods (Apache License 2.0, in `LICENSE`). The interface icons are Lucide's (ISC, notice beside them). The font is PxPlus IBM VGA 8x16 from the Ultimate Oldschool PC Font Pack (CC BY-SA 4.0, licence beside it).

**Watch out:**

- **Picking another theme by hand** recolours the terminals and Herdr's own screens; the layout's bars keep the Firefly palette.
- **A window in the background follows late.** Herdr draws a covered window only when something changes, so its accent can sit one room behind until its next frame.
- **`herdr-app check` on a mod in this folder** leaves `gpui-kit.d.ts` and `jsconfig.json` in it. Delete them, or check the installed copy.
- **`install.sh` overwrites the installed `rooms.json` and `jobs.json`.** Pins you want to keep go in the source copies.
- The layout edits `settings.json` while it is shown (the two alert sounds). If Herdr is killed during a layout switch the sounds can stay pointed at this layout's files: `./install.sh --restore-sounds` puts them back.
- `herdr-app check` runs `init` for real; the directors and the toast return early when `checking()`.
- Never keep a `cx` for later: a timer's callback is handed its own.
- Banners need `terminal-notifier` (`brew install terminal-notifier`) and its permission in System Settings > Notifications; without it they fall back to plain ones.
- The subtitle is wrapped in code for the pixel font: 29 characters a line in the 268px sidebar. A character's working or idle line must fit two lines of 29. A blocked or done line must fit one: blocked shares the subtitle with the agent's reason, and both show on the toast's single line. `node tools/lines/verify.mjs` checks it.
- A character's head map can't use the palette keys `e` and `m`: there they mean an eye and the mouth. The palette is single characters and nearly full.
- The acoustic voices carry more top than a bass and a bleep would. Keep them low: nothing pitched above A4 but the harmonics and the whistle, the mix rolled off above 3.5 kHz, and `verify.py`'s brightness limits only a little above what the cues measure.
- Dirt goes on one voice at a time (`grit` in `build.py`), never on the mix: distortion across a chord makes notes nobody played, and `verify.py` fails the cue. A slow bend or two short notes a tone apart can read as a wrong note too.

**Done when:**

- `/usr/bin/python3 tools/themes/build.py`, `tools/sprites/verify.py` and `tools/audio/verify.py` exit 0, and so does `node tools/lines/verify.mjs`.
- `herdr-app check` passes for all six `serenity-*` mods, and `herdr-app status` shows no errors after `layout.switch {"name":"firefly"}`.
- With five spaces open, each shows a different accent, header and picture, the window's theme never changes, and the first tab of each is its host. A sixth space repeats one of them. Pinning a space's name in `rooms.json` changes its room at once.
- A notification about an agent shows as a toast with that agent's character.
- Switching to another layout and back raises no errors, and `settings.json` `sounds` holds only the shown layout's files (none under `main`).
