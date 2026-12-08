# Firefly

A layout for Herdr set aboard Serenity. Every space is one of five rooms on the ship, each a gentle tint of the same warm, low-glare palette, and every tab is one of her crew of nine, drawn as an animated pixel-art sprite that speaks in character. The Black shows faintly behind the terminals, and the sounds are a fiddle, steel strings and an upright bass in the key of the show's theme, played low and mean, with a light moment now and then.

![Firefly](preview.png)

The five rooms:

![The other four rooms](rooms.png)

| Room | Colours | Space picture | Whose room (its first tab) | Arrival sound |
|---|---|---|---|---|
| Cargo Bay | brown coat and leather tan | ribs, a catwalk, the airlock door, crates | Mal | the bass walks the flat seventh up to home, a boot heel lands, the guitar strikes home bare |
| The Bridge | blue-grey steel, an amber frame | the Black through the windows, the console, a dinosaur on watch | Wash | the fiddle alone, scraped: E flat falling to C over the open G |
| Engine Room | rust and copper | the great wheel turning, a string of lights | Kaylee | a dead chug on low C, the slide growling up from the flat seventh to home |
| The Galley | ochre wood and faded green | the long table under its lamp, the painted vine | Shepherd Book | the light one: the guitar fingerpicked clean, fifth, home, major third, and a harmonic |
| Inara's Shuttle | burgundy and silk rose, a gilt frame | drapes, a lantern, the couch, a round port | Inara | a zheng, the fifth, up to E flat and down to home, over a bare fifth held low |

**How a space gets its room:**

- At random: a new space's room is picked from its id (Herdr's ids are random), taking the next room no open space has yet. Rooms repeat only once all five are in use.
- `mods/serenity-spaces/rooms.json` pins a space name to a room: `{ "my-project": "engine" }`. Values are `cargo | bridge | engine | galley | shuttle`. A pin applies as soon as the file is saved.

In every room `blocked` is a red and `done` a gold, so a status reads the same everywhere; `working` is a cool colour. All five are soft on purpose: backgrounds lifted off black (lightness 8.6 of 100), text at about 11:1 rather than 16:1, no pure white, the terminal's colours in one band of 6.5 to 9:1, and frames drawn at a fifth strength.

**What you see:**

- **Left sidebar, 268px.** Header 46px with the shown space's room in its accent colour, footer 69px (Settings, Add machine).
- **Spaces** (4 parts of the sidebar to the agents' 3). A 76px row per space with its room's 72px picture, the space's name, the room's name in the room's own colour, and up to two git lines. The **+** and cmd-n make a space with Claude Code already running in its first tab; cmd-n is the layout's own key (`keys.json`), which `install.sh` adds under `layout:firefly`.
- **Agents.** One framed card per agent from every space: a 72x96 animated sprite, the character's name in capitals in their own colour and a DOS pixel font, what the agent is working on, where it is, the program tag and model, and a two-line subtitle in the character's colour.
- **Tab bar, 58px.** The shown space's tabs, each with a 44px portrait, the character's name and "· task", then **+** (a new Claude Code tab; right-click for Herdr's full new menu), the star (the Black off or back on; dimmed while it is off), then Files, Changes and Inbox.
- **Status bar, 28px.** Machine, branch, agent count, and in the middle the sentence line: what the pointer would do, as an adventure game spells it out ("Set course for serenity", "Talk to Kaylee").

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

- **Colours.** When the shown space's room changes, the status bar's mod picks that room's theme for the window (`app.theme`), the same thing as a pick from Herdr's theme menu. The sidebar, tab bar and status bar also carry the colours themselves (`skin()` in `lib.js`), so they change in the same frame.
- **The Black.** Each pane of the shown tab has its room's sky behind its text, about a tenth as strong as it was drawn: stars, a drift of lit dust in the room's colours and a small ship with her tail alight. The star button in the tab bar switches it off and on, as do "The Black" in Settings > Look and "The Black: off or on" in the command palette.
- **Sprites.** `working` runs the character's own loop. `blocked` is a four-frame talk loop. `done`, `idle` and no status share the resting pose, which blinks and fidgets.
- **Subtitles.** Working: what the agent says it is doing, else the character's line. Blocked: the character's line and, when the agent says why, that on the second line. Otherwise the character's line; an idle one is dim.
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

- Layout `layouts/firefly.json`: a sidebar (chrome header, spaces, agents, chrome footer), the tab bar, the panes with the Files, Changes and Inbox panel beside them, and the status bar. The pane border is the theme colour `border`. It has two options. `backdrop` ("Which room's sky") has a choice per room, and each choice puts that room's picture behind the panes (`set` on `main`'s pane `background`). `backdrop_on` ("The Black") is a switch whose `off` sets the same field to the theme's `background` colour; it is declared second, so it wins. `terminal_opacity` is 0.7, which is how faint the pictures are.
- Themes `firefly.json` (the Cargo Bay; named like the layout, so Herdr offers it only there) and `firefly-bridge`, `-engine`, `-galley`, `-shuttle`.
- `lib.js` holds the five rooms (`ROOMS`, `roomOf`, `shownRoom`), the crew (`CAST`, `JOBS`), `assignJobs`, the colours (`ROOM_SKINS`, `skin`, `roomColor`) and the frame delays. It exists in all six mods because a mod can't import from another mod's folder. Edit the `serenity-agents` copy and run `/usr/bin/python3 tools/libsync.py`; the two generators that write into it copy it too.
- `serenity-status` is the one block that is never hidden, so it runs the layout's two directors and reads `rooms.json` for everyone (into shared `firefly.pins`):
  - `sound.js`, the `Director`: the cues above. Herdr plays its own two alerts from `settings.json`, so while this layout is shown the Director points `sounds.done` and `sounds.blocked` at its files and puts back what was there when the layout goes away (kept in `data/serenity-status/alerts-before.json`).
  - `look.js`, the `Wardrobe`: one `app.theme` call per change of room, only while `shared("layout")` is `firefly`, never during a check. With the theme it picks the sky: a layout's picture can't be changed by a command, so it writes the room into `settings.json` as `layouts.firefly.backdrop`, where Herdr reads the option's choice. Both directors write that file, so each write is refused on a stale read and tried again. It also flips `backdrop_on` for the mod's one command, `serenity-status.backdrop`.
- `serenity-chrome` (header and footer), `serenity-spaces`, `serenity-agents`, `serenity-tabs`, `serenity-toast`: each takes its colours through `skin()` and its characters through `assignJobs`.
- Shipped mods used: `pane`, `files`, `changes`, `inbox`, `menu`, `new-menu`, `picker`.
- Generators, run with `/usr/bin/python3` (needs numpy, scipy, Pillow; `lame` for MP3), in this order:
  1. `tools/themes/build.py` writes the five themes and the `ROOM_SKINS` block from one table, and refuses colours that fail its checks from either side: text that would not read (on the terminal or the bars, the nine speech colours included), and anything that would glare.
  2. `tools/black/build.py` draws the five skies (1920x1200 JPEGs in `mods/serenity-status/black/`) in the themes' colours. `verify.py` judges them as they show at the layout's `terminal_opacity`: bright parts 1.04 to 1.12 to 1 against the background, text still reading on the brightest pixel, under 500 KB. `preview.py <out.png>` shows them with text over them (`--raw` as drawn).
  3. `tools/sprites/build.py` draws 127 frames (36x48 at 4x). `engine.py` is how a figure is drawn; `cast_crew.py` is who: head maps, costumes, props and each working loop. `verify.py` checks size, pixel grid, hard alpha and at most 16 colours a character. `close.py <out.png> <name or "crew">` renders a 6x close-up.
  4. `tools/art/build.py` draws the five room pictures, the nine portraits (and a 12x copy of each for banners) and the four icons. It needs the sprites first: a portrait is the sprite's own head and shoulders.
  5. `tools/audio/key.py` measures the key of the show's main title from its 30 s store preview (nothing is kept) and writes `key.json`. `build.py` synthesises the fifteen cues on that home note; `verify.py` holds each to its declared notes, to limits on length, level and brightness, and keeps the major third out of all but the light ones.
- `install.sh` copies the layout, the themes and the `serenity-*` mods into the Herdr home (`$HERDR_APP_HOME`, else `~/.config/herdr-app`) and adds the layout's key. Then `herdr-app do layout.switch '{"name":"firefly"}'`.
- The key: `key.py` reads the main title as B flat major's notes standing on C (the bass is on C and its fifth), 2.8 cents sharp, with both thirds of C in it. That is a folk tune on C with a flat seventh and a blue third, which is how it is usually written out. The cues take the minor side of it: home is a bare fifth on C with no third, E flat and B flat colour it, phrases fall to home or are bent up into it, and G flat is the note that leans. Three cues are light on purpose and take the major third: the galley's arrival and the two treats (`LIGHT` in `build.py`, `TREAT_ODDS` in `sound.js`).
- All art and audio is original and made in code. Nothing is sampled or traced from the programme and no cue quotes its theme or its score. This is a fan-made layout, not affiliated with or endorsed by the makers of Firefly. Code is derived from Traveler by Frank Lin and Herdr's built-in mods (Apache License 2.0, in `LICENSE`). The interface icons are Lucide's (ISC, notice beside them). The font is PxPlus IBM VGA 8x16 from the Ultimate Oldschool PC Font Pack (CC BY-SA 4.0, licence beside it).

**Watch out:**

- **Four of the themes show in every layout's theme picker.** Herdr hides a theme elsewhere only when it is named exactly like its layout.
- **Picking a theme by hand** in this layout lasts until you next move to a space that is another room. So does picking under "Which room's sky". Switching the Black off stays off until you switch it on.
- **`terminal_opacity` is not the share that shows.** Herdr lays the terminal's background over the picture twice, so 0.7 shows 9% of it (`share` in `tools/black/common.py`). Change it in `layouts/firefly.json`, run `tools/black/verify.py`, then `./install.sh`.
- **The Black is only behind plain terminal background.** A program that paints its own background covers it. With two panes, each has its own whole sky.
- **A window in the background follows late.** Herdr draws a covered window only when something changes, so its colours can sit one room behind until its next frame.
- **`herdr-app check` on a mod in this folder** leaves `gpui-kit.d.ts` and `jsconfig.json` in it. Delete them, or check the installed copy.
- **`install.sh` overwrites the installed `rooms.json` and `jobs.json`.** Pins you want to keep go in the source copies.
- The layout edits `settings.json` while it is shown (the two alert sounds and the sky). If Herdr is killed during a layout switch the sounds can stay pointed at this layout's files: `./install.sh --restore-sounds` puts them back.
- `herdr-app check` runs `init` for real; the directors and the toast return early when `checking()`.
- Never keep a `cx` for later: a timer's callback is handed its own.
- Banners need `terminal-notifier` (`brew install terminal-notifier`) and its permission in System Settings > Notifications; without it they fall back to plain ones.
- The subtitle is wrapped in code for the pixel font: 29 characters a line in the 268px sidebar. A character's working or idle line must fit two lines of 29. A blocked or done line must fit one: blocked shares the subtitle with the agent's reason, and both show on the toast's single line. `node tools/lines/verify.mjs` checks it.
- A character's head map can't use the palette keys `e` and `m`: there they mean an eye and the mouth. The palette is single characters and nearly full.
- The acoustic voices carry more top than a bass and a bleep would. Keep them low: nothing pitched above A4 but the harmonics and the whistle, the mix rolled off above 3.5 kHz, and `verify.py`'s brightness limits only a little above what the cues measure.
- Dirt goes on one voice at a time (`grit` in `build.py`), never on the mix: distortion across a chord makes notes nobody played, and `verify.py` fails the cue. A slow bend or two short notes a tone apart can read as a wrong note too.

**Done when:**

- `/usr/bin/python3 tools/themes/build.py`, `tools/sprites/verify.py`, `tools/audio/verify.py` and `tools/black/verify.py` exit 0, and so does `node tools/lines/verify.mjs`.
- `herdr-app check` passes for all six `serenity-*` mods, and `herdr-app status` shows no errors after `layout.switch {"name":"firefly"}`.
- With five spaces open, each shows a different theme, header, picture and sky, and the first tab of each is its host. A sixth space repeats one of them. Pinning a space's name in `rooms.json` changes its room at once.
- A notification about an agent shows as a toast with that agent's character.
- Switching to another layout and back raises no errors, and `settings.json` `sounds` holds only the shown layout's files (none under `main`).
