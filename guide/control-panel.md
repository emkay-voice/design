# The control panel

- A skill or plugin that benefits from its own page in OpenVoiceOS' control panel
  gets a `controlpanel.json` (it can also write a plugin's own place in `mycroft.conf`),
  with its texts in every language.
- The rest just get a `settingsmeta.json`, which the control panel shows as a settings form.
- Everything you can change by voice or in Emkay's menus can also be changed in the control panel.
- The page's icon is the skill's icon (`controlpanel.svg` may be a simpler version of it).
