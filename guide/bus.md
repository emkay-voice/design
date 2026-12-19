# Bus messages: docs/bus.yaml

Every repo that sends or hears messages on the OpenVoiceOS bus describes them
in **`docs/bus.yaml`**. The
[technical manual](https://emkay.ai/technical-manual/) reads it every night,
together with the code, for its pages on each component and each message,
and its Health page shows where the two don't agree. The audit reports a
repo that uses the bus without one.

It lives next to the code, so a change to a message and its description go
in the same commit.

## The format

```yaml
# The bus messages this repo sends and hears – read by the Emkay technical manual
# (emkay.ai/technical-manual), format: github.com/emkay-voice/design/blob/main/guide/bus.md

emits:                          # what this repo sends
  ovos.home.changed:
    when: a device's state changed (from the hub, or after a set)
    data:
      devices: "{id: {capability: value}} – only what changed"

listens:                        # what this repo hears and answers
  ovos.home.set:
    does: changes devices – absolute or relative values, checked against each capability
    data:
      changes: "{device id: {capability: value}}"
      transition_ms: optional
    reply: "{ok, results: [{id, ok, error?}]}"
```

| Key | Under | |
|---|---|---|
| `when` | `emits` | **required** – when it is sent, in a line |
| `does` | `listens` | **required** – what the repo does with it, in a line |
| `data` | both | `{key: meaning}`, or one line (`"{id, name}"`) |
| `reply` | `listens` | what `<message>.response` carries |
| `example` | both | one message as JSON |
| `group` | `listens` | `read`, `control` or `admin` – what [peers](https://github.com/emkay-voice/ovos-PHAL-plugin-peers) may lend it as |
| `owner` | both | `emkay` for an Emkay message under a prefix OpenVoiceOS also uses (`ovos.phal.…`, `ovos.alerts.…`), so the manual doesn't show it as OVOS' own |

- **Everything the repo sends and hears**, OpenVoiceOS' own messages too
  (`speak`, `recognizer_loop:utterance`, `mycroft.volume.get` …) – with a
  line on what this repo does with them. What they are is OVOS'
  [message spec](https://openvoiceos.github.io/message_spec/), not ours to
  repeat.
- **A control-panel page's messages** (`query`, `send` in
  `controlpanel.json`) are heard by the repo, so they go under `listens`.
- **A name built while the code runs** is written out: a pattern
  (`ovos.teacher.{id}.learners`), or each name it can be.
- **Plain English**, like the rest of the guide: what happens, not how the
  code does it.

## Drafting it

The technical manual's `tools/draft_bus.py` drafts the file from the code,
and takes the text from the repo's own Markdown tables where they describe a
message (a row starting with the message in backticks, as in a `SPEC.md`):

```sh
git clone https://github.com/emkay-voice/technical-manual
python technical-manual/tools/draft_bus.py path/to/repo --write
```

What it can't know is `TODO` – read it through and write those before
committing. A repo whose messages change keeps the file up to date in the
same commit.
