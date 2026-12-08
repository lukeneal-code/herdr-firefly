"""lib.js is one file kept in six mods (a mod can't import from another mod's folder). The agents
mod holds the copy to edit; the generators write their blocks into it and copy it to the rest."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB_MODS = ("serenity-agents", "serenity-tabs", "serenity-toast", "serenity-spaces", "serenity-chrome", "serenity-status")


def lib_path(mod=LIB_MODS[0]):
    return os.path.join(ROOT, "mods", mod, "lib.js")


def sync():
    """Copy the agents mod's lib.js to every other mod that uses it."""
    with open(lib_path()) as f:
        src = f.read()
    for mod in LIB_MODS[1:]:
        if os.path.isdir(os.path.join(ROOT, "mods", mod)):
            with open(lib_path(mod), "w") as f:
                f.write(src)


def write_block(name, body):
    """Replace what lies between the `// BEGIN <name>` line and `// END <name>`, then sync."""
    with open(lib_path()) as f:
        src = f.read()
    a, b = src.index(f"// BEGIN {name}"), src.index(f"// END {name}")
    head = src[a:src.index("\n", a) + 1]
    with open(lib_path(), "w") as f:
        f.write(src[:a] + head + body + src[b:])
    sync()


if __name__ == "__main__":
    sync()
    print("lib.js copied to", ", ".join(LIB_MODS[1:]))
