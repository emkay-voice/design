# README

Write for someone who has never heard of the skill: what it does, what to say,
and how to change it. Keep the order below; leave out what doesn't apply and
add sections where the skill needs them.

```markdown
# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-grimm-tales/main/story-512.png' card_color='#2BB39A' width='50' height='50' style='vertical-align:bottom'/> Grimm Tales

One or two sentences: what it does. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

## Examples        – things to say
## Settings        – what can be changed, and where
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

Example skills (`*-example`) are templates for newcomers: no "Made by" line, since
it would follow into their own skills. Their License section just says `Apache-2.0`,
and they have no Questions and ideas section, for the same reason.
