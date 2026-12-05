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

- **emkay-voice repos** get their Swedish and Norwegian texts in a pull request
  to the repo itself.
- **Everything else** (OpenVoiceOS' skills and plugins and other people's) only
  through [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) – never as
  pull requests straight to their repos.
- Norwegian is translated from Danish, not from English: it gives more natural
  Bokmål and is easier for a Dane to read through.
- Every such pull request carries the `machine-translated` label and says so:

  > **Machine translated.** The sv-SE / nb-NO texts in this PR are machine
  > translated and have only been loosely read through by a native Danish
  > speaker – not by a native Swedish or Norwegian speaker. Corrections from
  > native speakers are very welcome, here or via OVOS Localize.
