# One look: settings, menus and corners

Emkay in a browser, Emkay Home and an Emkay on a device of its own
(emkay-bootable: a Raspberry Pi, a Mark II, later a PC) are one family. Someone
who knows one knows the others, so they share one way of showing settings, one
menu and the same corners – the same logic, the same look and feel – the same
possibilities where the machine allows them (Emkay Dev and Emkay Terminal, the
lock, the corners), and where it can, the same code behind them.

- **Settings are described pages.** Everything a person can set – a skill's,
  the house's, the device's own (where it thinks, Home Assistant, the screen)
  – is a `controlpanel.json` page answered over the bus, not a page made by
  hand in HTML. See [control panel](control-panel.md).
- **One drawing of them:** [ovos-gui-web](https://github.com/emkay-voice/ovos-gui-web)'s
  settings shell (`createSettings`): ⚙ with the pinned pages and *All settings*,
  ‹ and ×, the lock, the same tiles. On a screen next to the face; in a browser
  as the shell without a face (Emkay Home's house page); in OpenVoiceOS' control
  panel as the same pages.
- **The same corners everywhere**, from ovos-gui-web's corners spec:
  *where it listens* and *What happened?*, plus a distribution's own buttons
  (the dashboard in Emkay Assist, *Where Emkay thinks* on a device). No control
  panel button on a device's screen – the control panel is reached from the web
  page.
- **The same face and speech bubbles** – ovos-gui-web's display, whatever
  thinks: Emkay, the house, Home Assistant.
- **Emkay's look:** the panel's `webui.branding` (name, colours, logo), and
  Emkay's icon as the favicon and at the top of a page – not a device's own
  face, since the same page runs on a Pi, a Mark II or a PC.
- **When the shell can't draw something, it goes into ovos-gui-web** (a new
  block or corner), not into a special page in one repo – so the other two get
  it too.
- **One implementation, used by all three.** A feature lives once – in
  ovos-gui-web, emkay-terminal or another shared package – and Emkay, the house
  and the device use it; a copy in one repo is a step on the way, with an issue
  to move it. Emkay Terminal's window, for one, is `emkay_terminal.web`.
- **Who answers the pages:** Emkay's app in a browser; `emkay_home/panelpage.py`
  in the house; on a device, one small service that answers in every mode – also
  with Home Assistant, when no OpenVoiceOS runs.

Why: three products that look and work alike are one thing to learn, one thing
to document in [the manual](https://github.com/emkay-voice/manual), and one
place to fix.
