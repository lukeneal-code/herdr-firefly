# Firefly for Herdr

![Firefly](https://play-lh.googleusercontent.com/kvC3r3lvYWajeARrM30fA02zae5eoSITAyh0dMl90O-w6opSkG5S2NHcyj9uLW5xmZW2)

A layout for [Herdr](https://herdr.dev) set aboard Serenity. Every space is one of five rooms on the ship, each with its own picture and accent, and every tab is one of her crew of nine: an animated pixel-art sprite that speaks in character while its agent works, waits or finishes. The sounds are a fiddle, steel strings and an upright bass in the key of the show's theme.

It is quiet on purpose: one dusty, low-glare palette for the whole ship, no frames, boxes or backdrops, and nothing neon. The bars and the pixel art are held under one saturation ceiling; the terminal's colours are richer, but kept dark so they don't glow.

![Firefly in the Cargo Bay](preview.png)

## Install

You need Herdr on macOS, with its home at `~/.config/herdr-app` (or `$HERDR_APP_HOME`).

```sh
git clone https://github.com/lukeneal-code/herdr-firefly.git
cd herdr-firefly
./install.sh
herdr-app do layout.switch '{"name":"firefly"}'
```

`install.sh` copies the layout, its theme and the six `serenity-*` mods into the Herdr home, and adds one key (cmd-n: a new space with Claude Code running) under `layout:firefly`. It touches nothing else there, apart from clearing what earlier versions of this layout left behind. Run it again after pulling to update. If you had an earlier version (with a theme per room), also run `herdr-app do app.theme '{"name":"firefly"}'` once.

For Claude Code to use the same muted colours, set its theme to "Dark mode (ANSI colors only)" (`/config`, or `"theme": "dark-ansi"` in `~/.claude/settings.json`). Otherwise it paints its spinner, notices and diffs in its own brighter colours.

Banners with a character's portrait need `terminal-notifier` (`brew install terminal-notifier`); without it they are plain ones.

## Make it yours

- `mods/serenity-spaces/rooms.json` pins a space name to a room: `{ "my-project": "engine" }`. Rooms are `cargo`, `bridge`, `engine`, `galley` and `shuttle`.
- `mods/serenity-agents/jobs.json` pins a tab name to one of the crew: `mal`, `zoe`, `wash`, `inara`, `jayne`, `kaylee`, `simon`, `river` or `book`.
- Settings > Alerts > Play sounds turns the sounds off.

Edit the copies in this folder and run `./install.sh`: it overwrites the installed ones.

## How it works

[RECIPE.md](RECIPE.md) describes everything: what each part shows, how the rooms and crew are handed out, every sound, the generators under `tools/` that draw the sprites and art and synthesise the audio, and the things to watch out for when changing it.

## Licence and credits

- The code is under the [Apache License 2.0](LICENSE). It is derived from Traveler by Frank Lin and from Herdr's built-in mods (both Apache 2.0), and has been changed from them throughout.
- The sprites, pictures and sounds are original, made in code by the generators here, and under the same licence. Nothing is sampled or traced from the programme, and no cue quotes its theme or score.
- The interface icons are from [Lucide](https://lucide.dev) (ISC, with MIT-licensed icons derived from Feather); the notice is beside them in `mods/serenity-chrome` and `mods/serenity-tabs`.
- The font is PxPlus IBM VGA 8x16 from the Ultimate Oldschool PC Font Pack (CC BY-SA 4.0); its licence is beside it in `mods/serenity-chrome/fonts`.

This is a fan-made layout. It is not affiliated with or endorsed by the makers of Firefly, and the names of the ship and her crew belong to their owners.
