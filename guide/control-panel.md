# The control panel

- A skill or plugin that benefits from its own page in OpenVoiceOS' control panel
  gets a `controlpanel.json` (it can also write a plugin's own place in `mycroft.conf`),
  with its texts in every language.
- The rest just get a `settingsmeta.json`, which the control panel shows as a settings form.
- Everything the control panel can change can also be changed in a file, and the README says how:
  [Without the control panel](readme.md#without-the-control-panel).
- Everything you can change by voice or in Emkay's menus can also be changed in the control panel.
- The page's menu icon, `controlpanel.svg`, is an outline of the skill's icon, not the app icon
  itself: 24×24, a 2px stroke in one colour (`stroke="#000"`), `fill="none"` and no background.
  The menu draws its icons as masks, so only the shape shows; an icon with its own background
  shows as a solid block, and the control panel leaves it out.
- The page says which row of the menu it belongs in with `group`: `games` (games and
  adventures), `learning` (teachers and practice), `home` (smart home, the calendar, the house),
  `library` (reading and listening), `music`, `screen` (screensavers, photo frames), or `more`.
  For `games`, `learning` and `home` the page also defines the row in `groups`, so a control
  panel from before the rows keeps the page. Leave `order` out: a row reads A to Z.
