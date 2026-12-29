# <img src='icons/emkay.png' card_color='#000000' width='50' height='50' style='vertical-align:bottom'/> emkay-voice design

How emkay-voice does things, so its skills and plugins look and feel alike –
in the store, on GitHub and on PyPI. Short on purpose: each page is a few
rules, why, and an example. When in doubt, look at a repo that does it well
(ovos-skill-exercise-coach is the reference skill).

It builds on OpenVoiceOS' own formats and only says what emkay-voice adds, so a
skill can move to OpenVoiceOS without being rebuilt.

| Page | What |
|---|---|
| [icons](guide/icons.md) | The three icon families, the sizes, brand logos |
| [readme](guide/readme.md) | How a README starts and ends |
| [skill.json](guide/skill-json.md) | What we put in each language's `skill.json` |
| [pyproject](guide/pyproject.md) | The fields we fill in `pyproject.toml` |
| [repo](guide/repo.md) | Names, topics, license, versions and releases |
| [languages](guide/languages.md) | Which languages and what gets translated |
| [glossary](guide/glossary.md) | Emkay's own words in English, Danish, Swedish and Norwegian |
| [control panel](guide/control-panel.md) | `controlpanel.json` or just `settingsmeta.json` |
| [one look](guide/one-look.md) | Settings, menus and corners alike in Emkay, Emkay Home and on a device |
| [issues](guide/issues.md) | The labels, and the one overview of all issues |
| [bus](guide/bus.md) | `docs/bus.yaml`: the bus messages a repo sends and hears |
| [store](guide/store.md) | What it takes to get into the Emkay store |
| [docs](guide/docs.md) | How we write READMEs, guides and [the manual](https://github.com/emkay-voice/manual) |

## Tools

- `python tools/make_icons.py` – draws every icon in [icons/](icons) (SVG and 512 px PNG).
- `python tools/make_expressions.py` – draws the emkay face in every expression, as one sheet
  ([faces/](faces)).
- `python tools/family.py` – runs every repo's own tests with the newest release of
  everything it builds on. Every night it keeps the issue "Family tests" up to date
  with what fails.
- `python tools/audit.py` – checks every emkay-voice skill and plugin against
  these pages and prints what is missing – also which of
  [Emkay's languages](languages.json) a repo's texts lack. It also runs every day as a
  GitHub Action and keeps one issue in this repo up to date.
- `python tools/localize.py --dry-run` – says which of OVOS Localize's translations would be
  merged ([the rules](guide/languages.md#translations-from-ovos-localize)). A GitHub Action
  merges them every third hour.
- `python tools/triage.py --dry-run` – says which issues would go into the project *Emkay overview*,
  and which labels would follow it ([issues](guide/issues.md)). A GitHub Action does it every hour.

## The icons

<img src="icons/overview.png" alt="All of emkay-voice's drawn icons" width="760">

## Questions and ideas

Ask, share an idea or show what you made in [Emkay Dev](https://github.com/orgs/emkay-voice/discussions/categories/emkay-dev) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/design/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

Jaxie helped with the design of the face's expressions: the open mouth when it speaks, and the crazy
and evil faces.
