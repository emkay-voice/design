# Docs and the manual

How emkay-voice writes about itself – in READMEs, guides and
[the manual](https://github.com/emkay-voice/manual) (emkay.ai/manual).

## Who we write for

Someone curious who isn't (yet) a developer – a "semi-nerd". Technical is
fine; unexplained is not.

- **The idea first, then how it works.** Every chapter or long section opens
  with what it is for and why, in plain words, before bus messages, config
  keys or code.
- **One example beats a definition.** *"Turn off the light in the kitchen"*
  before `ovos.home.set`.
- **English**, short sentences, OVOS' own words (skill, plugin, PHAL, pipeline),
  explained once in the manual's [Words](https://github.com/emkay-voice/manual/blob/main/docs/14-words.md).
- **Emkays are devices**, not phones: phone, tablet, PC, TV.

## Languages

Docs are in **English only** – READMEs, guides and the manual. Emkay's twelve
languages are for what a user hears and reads *in the product* (see
[languages](languages.md)); docs change every week, and a translation nobody
can proofread would soon be wrong in eleven of them.

What we do instead, so nobody hits a dead end:

- Pages are marked `lang="en"`, so a browser offers to translate them, and code
  and message names are `translate="no"`, so they survive a translation.
- The manual shows a one-line note in the visitor's language (when it is one of
  Emkay's) saying it is in English and that the browser can translate it.
- emkay.ai pages that point to a guide are in every Emkay language, like the
  kiosk page; the guide itself stays English.
- Write so translation goes well: short sentences, no idioms, no text that
  only works as a pun.

## What goes where

| | Holds |
|---|---|
| A repo's **README** | everything about that skill or plugin – the last word on details |
| A repo's **SPEC.md / docs/** | a contract or a design, for those building on it |
| **The manual** | the big picture: the idea, how the parts fit, and one entry per skill and plugin that links to its README |
| **emkay.ai** pages | short, for everyone, in every Emkay language – they point to the guides |

The manual describes **what is built**, not plans. When a repo changes how
something works, the manual's chapter changes in the same week. A new skill or
plugin gets its row in the manual's [skills](https://github.com/emkay-voice/manual/blob/main/docs/11-skills.md)
or [plugins](https://github.com/emkay-voice/manual/blob/main/docs/12-plugins.md) chapter.

## Pictures

- **Icons** come from the repos (see [icons](icons.md)); in a table they are 40–48 px,
  in the first column. The manual keeps 128 px copies in `images/icons/<repo>.png`.
- **Diagrams** are plain SVG in Emkay's colours – background `#05070a`, cards
  `#141b24`, lines `#2c3846`, text `#fff` / `#c7d0dc`, accent `#22a7f0`, with
  green `#3ecf8e` and amber `#ffb347` when three things must be told apart.
  Rounded boxes, one idea per diagram, readable on a phone.
- **Screenshots** from [emkay-voice/media](https://github.com/emkay-voice/media)
  – cropped so no burned-in subtitles show.
- No pictures of real people; brand logos only for a brand's own plugin.

## Formatting

- Tables for comparing, lists for steps, a `> quote` for the one rule a chapter turns on.
- Message contracts in a code block, one message per line: name, data, `->` answer.
- Links to the repo the section describes, at the end of the section.
