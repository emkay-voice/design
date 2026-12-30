# The repo

- **Name**: OpenVoiceOS' own names – `ovos-skill-…`, `ovos-PHAL-plugin-…`,
  `ovos-tts-plugin-…` and so on – one skill or plugin per repo. Emkay's own
  parts (emkay, design, dev, blocks, store …) have short names.
- **Description**: one sentence, ending "Made for Emkay, works on any OpenVoiceOS" where true.
- **Topics, right away**: `emkay`, plus a few about what it is. Then ask: *can someone who runs
  OpenVoiceOS without Emkay use this repo for something?*
  - **Yes** – add `openvoiceos` and `ovos`, plus `ovos-skill` or `ovos-plugin` if it is one.
    Klondike finds it by them. This is every skill, plugin, library and data package
    (`ovos-teacher-data-…` too), OpenVoiceOS you can run (emkay, the bootable images), the tools
    for making skills (blocks, code, dev), and what is about OpenVoiceOS (atlas, klondike,
    nugget, ovos-guide).
  - **No** – leave those two out, so Klondike doesn't list it. This is Emkay's own workings:
    design, the websites, the manuals, media, builds and models made for Emkay, the hardware
    ideas. A design document for a skill that isn't built leaves them out too, until there is
    something to install.
- **License**: Apache-2.0, everywhere (`LICENSE`, pyproject, `skill.json`, README).
- **Discussions**: only in [emkay-voice/emkay](https://github.com/emkay-voice/emkay/discussions), not in each repo.
- **Versions**: `0.1.0a1`, `0.1.0a2` … while it is alpha; the first non-alpha
  release is `0.1.0`. The version lives in `pyproject.toml` only.
- **When a version goes up**: the same everywhere – skills, plugins, Emkay, Emkay
  Home, Emkay Code and the images. What counts up by itself is the number at
  the end, and it promises nothing: the `a5` in `0.2.0a5`, or Emkay's build
  number. **The version itself (`0.1.0`, `0.1.1`, `0.2.0`) only goes up when
  Andreas has agreed to it**, never because something was merged or built.
  - `0.1.0` → `0.1.1`: something is repaired, and nothing else changes.
  - `0.1.x` → `0.2.0`: something new, or something works differently.
  - `1.0.0`: we stand by it, and don't change what others build on without saying so.
  - Work on the next one is `0.1.1a1` or `0.2.0a1` and up. An alpha may be released
    to PyPI when it is needed for a test.
  - The websites (dev, Blocks, the store, My Emkay, Atlas, the manuals) have no
    version: there is only one of each, and it is always the newest.
- **Default branch**: `main`, in every repo – no `dev` or other long-lived
  branches; work goes in a branch and a PR to `main`.
- **Releases**: `.github/workflows/publish.yml` builds and tests every push to
  `main`; pushing a tag `vX.Y.Z` (matching the version) publishes to PyPI with
  trusted publishing. Andreas sets up each PyPI project's trusted publisher.
- **Tests**: `pytest` in `tests/`, run by the same workflow. A repo
  with a `pytest` step there is also tested every night with the newest release of
  what it builds on (`tools/family.py`). A method that is meant to replace one of
  the base class's keeps its argument names; any other gets a name of its own.
- **Golden utterances**: every skill has
  `test/end2end/golden_utterances_<lang>.jsonl` for every language it speaks –
  the sentences it must get when everything else is installed too, one row
  per line (`utterance`, `lang`, `skill_id`, `intent_label`). They are what
  Emkay's nightly routing test, Klondike, Emkay Blocks and Emkay Code check
  the skill with. Only sentences that start something are rows, not what the
  skill hears while it is busy (a move in a game). `tools/golden.py` drafts
  them from the skill's own `.intent` files and `skill.json` examples; read
  the draft through. An adventure's sentences go to ovos-skill-adventure, so
  its rows are there. The audit reports a skill without them.
- **Translations**: a skill or plugin with locale files is added to
  [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) ("Submit a
  skill"), so translators find it with the rest of OpenVoiceOS. The OVOS
  Localize app must also have access to the repo (emkay-voice's settings →
  GitHub Apps → ovos-localize → Configure) – gh can't do that part. Example
  skills are left out: Blocks' CI regenerates them. The audit reports a repo
  that is missing.
- **Default skills and plugins** (those that come with every Emkay or Emkay
  Home) have a non-alpha release (`0.1.0` or later), green tests on `main`
  and golden utterances that reach them in Emkay's nightly routing test
  (emkay's `routing.yml`, with every default loaded together). New things may be in the
  store as alpha; they become defaults once they meet this (emkay#212).
- **Bus messages**: a repo that sends or hears bus messages describes them in
  `docs/bus.yaml` ([bus.md](bus.md)), read by the
  [technical manual](https://emkay.ai/technical-manual/). The audit reports a
  repo that uses the bus without one.
- **Code that isn't used is removed**, not left behind.
- **Concept**: a repo that is an idea being tried – built, but not yet used day
  to day – says so, until it has been:
  - the topic `concept` (Klondike passes topics on as tags, and the store
    leaves concept repos out),
  - this note right under the README's first line:

    ```markdown
    > **Concept** – an idea being tried out: built, but not yet used day to day.
    > It may change a lot, or be dropped. Not in the Emkay store yet.
    ```

  Take both away when it is used for real – or as soon as it is released as
  an alpha, since work that is out should be seen in the store. Instead the
  README says it is an alpha under its first line.

- **Texts nobody in the field has read**: a teacher, or another skill whose
  texts ought to be read through by people who know the field, may have a real
  release before they are. It then says *not reviewed by professionals* everywhere
  an adult meets it:

  - the README, right under the first lines, and so PyPI
  - the end of `description` in `skill.json`, in every language, and so the store
  - the control panel, in every language, when the subject is a sensitive one
    (children's rights, the brain, religion, the body, health, kitchen safety),
    and the store's *not reviewed yet* label (emkay-voice/store
    `data/categories.json` "notes", with its reason in every language)

  Take it away when the texts have been read.
