"""The "Questions and ideas" section of a README (guide/readme.md).

    python tools/questions.py <repo name>            print the section for a repo
    python tools/questions.py <repo name> README.md  put it into a README, before ## License

A question goes to the discussion category that fits the repo; a bug stays in
the repo's own issues. Example skills (*-example) get none: they are templates,
and the section would follow into someone else's skill.
"""
import re
import sys

ORG = "emkay-voice"
DISCUSSIONS = f"https://github.com/orgs/{ORG}/discussions"
MARK = f"github.com/orgs/{ORG}/discussions"

# (pattern on the repo name, category slug, the category's name) – first match wins
CATEGORIES = [
    (r"teacher|patient-listening", "teachers", "Teachers"),
    (r"^ovos-home-plugin-|PHAL-plugin-home$|^ovos-skill-home(-panel)?$|media-output|calendar|network-scanner",
     "smart-home", "Smart home"),
    (r"^emkay-home", "emkay-home-help", "Emkay Home Help"),
    (r"stt-plugin|tts-plugin|audio-plugin|audio-transformer|wakeword|stt-models", "plugins-voices", "Plugins & Voices"),
    (r"^(dev|blocks|code|terminal|design|ovos-routing-judge|technical-manual|atlas|ovos-prospector)$", "emkay-dev", "Emkay Dev"),
    (r"^ovos-skill-|^ovos-adventure-plugin-|^klondike$", "store-skills", "Store & Skills"),
    (r"^(emkay|my|store|manual|emkay-kiosk)$", "emkay-help", "Emkay Help"),
]


def category(name):
    for pattern, slug, title in CATEGORIES:
        if re.search(pattern, name, re.I):
            return slug, title
    return None, None


def section(name):
    if name.endswith("-example"):
        return ""
    slug, title = category(name)
    where = (f"[{title}]({DISCUSSIONS}/categories/{slug}) in Emkay's discussions" if slug
             else f"[Emkay's discussions]({DISCUSSIONS})")
    return ("## Questions and ideas\n\n"
            f"Ask, share an idea or show what you made in {where} – reading needs no account. "
            f"Something that doesn't work goes in this repo's [issues](https://github.com/{ORG}/{name}/issues).\n\n")


def put_in(name, readme):
    """The README with the section before ## License; unchanged if it has one or can't take one."""
    text = section(name)
    if not text or MARK in readme:
        return readme
    m = re.search(r"^## License", readme, re.M)
    if not m:
        return readme
    return readme[:m.start()] + text + readme[m.start():]


if __name__ == "__main__":
    repo = sys.argv[1]
    if len(sys.argv) > 2:
        path = sys.argv[2]
        with open(path, encoding="utf-8") as f:
            old = f.read()
        new = put_in(repo, old)
        if new != old:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            print("added")
        else:
            print("unchanged")
    else:
        print(section(repo), end="")
