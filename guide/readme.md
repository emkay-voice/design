# README

Write for someone who has never heard of the skill: what it does, what to say,
and how to change it. Keep the order below; leave out what doesn't apply and
add sections where the skill needs them.

```markdown
# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-grimm-tales/main/story-512.png' card_color='#2BB39A' width='50' height='50' style='vertical-align:bottom'/> Grimm Tales

One or two sentences: what it does. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

## Examples        – things to say
## Settings        – what can be changed, and where
## Without the control panel – the same settings in a file (see below)
## Languages
## …               – whatever this skill needs (how it works, where things come from)
## Category
**Entertainment**
## Tags
#stories #fairytales
## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-grimm-tales/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
```

- **The first line** is the icon and the name. `card_color` is the icon's tile colour.
- **Full addresses for pictures and links.** PyPI shows the README on its own,
  without the repo around it, so `icon.png` or `docs/screens.svg` come out as
  broken pictures there. Pictures point at
  `https://raw.githubusercontent.com/emkay-voice/<repo>/<default branch>/<path>`,
  links to files in the repo at `https://github.com/emkay-voice/<repo>/blob/<default branch>/<path>`.
  They work the same on GitHub. The audit checks it.
- **Say "made for Emkay"** near the top where it is, and that it works on any
  OpenVoiceOS when it does.
- **Questions and ideas** comes right before License: the discussion category
  that fits the repo for questions, ideas and show and tell, the repo's own
  issues for what doesn't work. `python tools/questions.py <repo>` writes it
  (and `python tools/questions.py <repo> README.md` puts it in). The audit checks it.
- **License is the last section**, always with the "Made by" line. Credits for
  borrowed texts, data or brand logos go under it.
- **Category and Tags** follow OpenVoiceOS' skill README convention (the store and Klondike read them).
- Badges and pictures are welcome; one good picture beats many.

## Without the control panel

Every skill and plugin with settings has this section, right after Settings. It is for the one who
has no control panel, or would rather write in a file: where the settings are, what they are
called, what they mean, what they are when nobody has changed them, and an example to copy.

A **skill** keeps them in its own file:

````markdown
## Without the control panel

The settings are in `~/.config/mycroft/skills/<skill id>/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `music` | `true` | Background music from the jam band |
| `answer_seconds` | `60` | How long it waits for your move before it says "take your time" |

For example, no music and more time to think:

```json
{
  "music": false,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work at once.
````

A **plugin** has its part of `mycroft.conf`. The example shows the way in from the outermost `{ }`:

````markdown
## Without the control panel

The settings are in `~/.config/mycroft/mycroft.conf`, under `PHAL` → `ovos-PHAL-plugin-network-scanner`:

| Setting | Default | What it does |
|---|---|---|
| `away_minutes` | `10` | How long a followed device must be gone before it has "left" |

For example, to wait a little longer:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-network-scanner": {
      "away_minutes": 15
    }
  }
}
```

If `mycroft.conf` already has a `PHAL` part, put the plugin's part inside it. Restart OpenVoiceOS
afterwards.
````

- **Look in the code, not in the old README** – for the names, the defaults and the place. The
  skill id is the entry point's name in `pyproject.toml` (`ovos-skill-bricks.emkay-voice`). A
  plugin's place is where the code reads it: `PHAL`, `media_providers`, `tts`, `stt`,
  `listener` → `audio_transformers` …
- **Every setting is in the table**, also those the control panel doesn't show, and those from a
  library the skill builds on that somebody would want to change (`answer_seconds` is
  ovos-patient-listening's). What the skill only remembers for itself goes in one line after the
  example, so nobody changes it: "The skill keeps `recent` here too; leave it be."
- **Default** is written as in the file: `true`, `20`, `"auto"`, `[]`.
- **The example is whole, valid JSON** with one or two settings somebody would want to change, not
  all of them, and not set to their defaults. No real tokens or addresses: `"YOUR-TOKEN"`.
- **Say when it works**: at once, or after a restart. Try it: a setting read when the skill
  starts needs a restart, one read when it is used doesn't.
- **Say it once.** What is in the table isn't repeated in Settings, which is about the control
  panel, the voice and the menus.
- **Providers and sources**: the skill's README says how to turn one on and off in the file, and
  links to each one's README for its own settings. A television or radio provider's settings are in
  the skill's file, under `providers` and the provider's name.
- **Terms**: when a setting turns on something with terms to accept, the terms, or a link to them,
  stand right above the example that turns it on, with the words "Turning it on means you have read
  and accept them". Never put it in an example about something else.
- **No settings, no section.**
- `python tools/settings.py <repo>` compares the section with the code, and the daily audit does it
  for every repo. It sees what the code reads from its own settings, a DEFAULTS table and the
  control panel's forms, not everything there could be.

Example skills (`*-example`) are templates for newcomers: no "Made by" line, since
it would follow into their own skills. Their License section just says `Apache-2.0`,
and they have no Questions and ideas section, for the same reason.
