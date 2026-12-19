#!/bin/sh
# Install (or update) the Firefly layout into Herdr's home.
#
#   ./install.sh                  copy the layout, themes and mods into ~/.config/herdr-app
#   ./install.sh --restore-sounds put settings.json's alert sounds back to what they were before
#                                 the layout borrowed them (only needed if Herdr was killed mid-switch)
#
# Only the layout firefly.*, the themes firefly*.json and the mods serenity-* are written, and
# the layout's own keys (keys.json here) are added to the Herdr home's keys.json. Nothing else in
# the Herdr home is touched. The banners need terminal-notifier (brew install
# terminal-notifier); without it they fall back to plain ones.
set -eu

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${HERDR_APP_HOME:-$HOME/.config/herdr-app}"

if [ ! -d "$DEST" ]; then
  echo "Herdr home not found at $DEST" >&2
  exit 1
fi

if [ "${1:-}" = "--restore-sounds" ]; then
  /usr/bin/python3 - "$DEST" <<'EOF'
import json, os, sys
home = sys.argv[1]
ours = {"done": "mods/serenity-status/sounds/done.mp3", "blocked": "mods/serenity-status/sounds/blocked.mp3"}
path = os.path.join(home, "settings.json")
with open(path) as f:
    person = json.load(f)
try:
    with open(os.path.join(home, "data", "serenity-status", "alerts-before.json")) as f:
        before = json.load(f)
except (OSError, ValueError):
    before = {}
sounds = dict(person.get("sounds") or {})
changed = False
for key, mine in ours.items():
    if sounds.get(key) != mine:
        continue
    if isinstance(before.get(key), str):
        sounds[key] = before[key]
    else:
        del sounds[key]
    changed = True
if changed:
    person["sounds"] = sounds
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(person, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)
    print("alert sounds restored")
else:
    print("alert sounds were not pointing at the Firefly layout's files; nothing changed")
EOF
  exit 0
fi

mkdir -p "$DEST/layouts" "$DEST/themes" "$DEST/mods"
cp "$SRC/layouts/firefly.json" "$DEST/layouts/firefly.json"
[ -f "$SRC/layouts/firefly.png" ] && cp "$SRC/layouts/firefly.png" "$DEST/layouts/firefly.png"
cp "$SRC"/themes/firefly*.json "$DEST/themes/"
# Earlier versions had a theme per room and a sky behind the terminals. The rooms now share one
# theme, and the sky is gone: take away the old room themes and the sky's two choices.
rm -f "$DEST/themes/firefly-bridge.json" "$DEST/themes/firefly-engine.json" \
      "$DEST/themes/firefly-galley.json" "$DEST/themes/firefly-shuttle.json"
/usr/bin/python3 - "$DEST/settings.json" <<'PY'
import json, os, sys
path = sys.argv[1]
try:
    with open(path) as f:
        person = json.load(f)
except (OSError, ValueError):
    sys.exit(0)
mine = (person.get("layouts") or {}).get("firefly")
if isinstance(mine, dict) and ("backdrop" in mine or "backdrop_on" in mine):
    mine.pop("backdrop", None)
    mine.pop("backdrop_on", None)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(person, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)
    print("settings.json: removed the old sky's choices")
PY
for mod in "$SRC"/mods/serenity-*; do
  name="$(basename "$mod")"
  # --delete keeps a rebuilt sprite set exact; the two files Herdr writes into each mod are left alone.
  rsync -a --delete --exclude 'gpui-kit.d.ts' --exclude 'jsconfig.json' --exclude '.DS_Store' "$mod/" "$DEST/mods/$name/"
done

# The layout's keys (cmd-n: a new space with Claude Code in it) are added to the person's keys.json.
# A key they already bound in the same section is left as it is.
/usr/bin/python3 - "$SRC/keys.json" "$DEST/keys.json" <<'PY'
import json, os, sys
src, dest = sys.argv[1:3]
with open(src) as f:
    ours = json.load(f)
try:
    with open(dest) as f:
        person = json.load(f)
except OSError:
    person = {}
changed = False
for section, keys in ours.items():
    have = person.setdefault(section, {})
    for key, action in keys.items():
        if key in have:
            if have[key] != action:
                print("keys.json: %s in %s is already bound; left alone" % (key, section))
            continue
        have[key] = action
        changed = True
if changed:
    tmp = dest + ".tmp"
    with open(tmp, "w") as f:
        json.dump(person, f, indent=2)
        f.write("\n")
    os.replace(tmp, dest)
    print("keys.json: added the layout's keys")
PY
echo "installed into $DEST"
echo "switch to it with: herdr-app do layout.switch '{\"name\":\"firefly\"}'"
