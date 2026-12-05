# Languages

Emkay's skills, plugins and their texts cover every language Emkay supports:

`ca-ES da-DK de-DE en-US es-ES eu-ES fr-FR gl-ES it-IT nb-NO nl-NL pt-BR pt-PT sv-SE`

The list lives in [languages.json](../languages.json); tools and the daily audit
read it from there, so a language is added in one place.

How a language gets in:

- **OpenVoiceOS has translated it at least 80 %** (as when Emkay started), or
- **it is Scandinavian** – Swedish (`sv-SE`) and Norwegian Bokmål (`nb-NO`) are in
  on purpose, next to Danish. They are machine translated and only loosely read
  through by a native Dane – a Dane can read and understand them, but they are
  not checked by a Swede or a Norwegian. Emkay shows them as machine translated,
  with a way to help through OVOS Localize.

What gets translated:

- Everything a user hears or reads is translated: dialogs, intents and `.voc`
  files, `skill.json`'s name, description and examples, control-panel texts.
- Use the same words as Emkay does for the same thing, so it reads as one product
  – see the [glossary](glossary.md).
- Tests check that every language has every text, with the same `{fields}`.
- READMEs and code comments are in English.

## Machine translations

- **Every repo gets a pull request** with its Swedish and Norwegian texts – our
  own emkay-voice repos and OpenVoiceOS' skills alike. For OpenVoiceOS' skills
  that is what Jarbas prefers over a batch through OVOS Localize (Dec 2026).
- **Each such PR adds ovoscope tests** for the new languages:
  `test/end2end/golden_utterances_<lang>.jsonl`, one line per example utterance
  with the intent it should hit. They test the translation, and OVOS' intents
  dataset is built from them, so they help retrain the m2v intent models.
- Single fixes afterwards can go through [OVOS Localize](https://openvoiceos.github.io/ovos-localize/)
  as usual.
- Norwegian is translated from Danish, not from English: it gives more natural
  Bokmål and is easier for a Dane to read through.
- Every such pull request carries the `machine-translated` label and says so:

  > **Machine translated.** The sv-SE / nb-NO texts in this PR are machine
  > translated and have only been loosely read through by a native Danish
  > speaker – not by a native Swedish or Norwegian speaker. Corrections from
  > native speakers are very welcome, here or via OVOS Localize.
