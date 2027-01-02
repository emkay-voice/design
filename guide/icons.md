# Icons

Every skill and plugin has an icon: a 512 × 512 square with rounded corners
(`rx 96`), drawn in [tools/make_icons.py](../tools/make_icons.py). What makes
them look alike is the shape – the same tile, one clear symbol – not that they
all carry Emkay's face.

## Four families

| Family | Looks | Use it for |
|---|---|---|
| **Emkay** | black tile, white strokes (26 px), Emkay's face | things that are about Emkay itself: Guardian, the store, the house, the house’s buttons (ovos-skill-home-panel), peers, the house’s music (lender and peer provider), sync, the browser plugins, Hears/Speaks/Thinks, the terminal, the screen in a terminal (ovos-gui-tui), Emkay Brick, the profiles, the media, the wake word, the speech models |
| **Tile** | a coloured tile, one white symbol, no face | skills and plugins meant for any OpenVoiceOS: calculator, geography, the calendar, the reading providers … |
| **Teacher** | dark navy (`#1E2735`), coloured details | the teacher and music skills: exercise coach, dance, music, maths, reading, language, AI, code, rights, body, religion, tooth, health, science and space teacher, ovos-teacher-core, jam band, karaoke, MIDI |
| **Data** | one grey tile (`#37474F`) and one drum for all, a white sign on it for what is inside | data packages – things to fetch, not skills: food, words, sentences, pictures, bricks. A new one needs only a new sign (`data()` in the tool) |
| **Example** | Emkay Dev's blue (`#22a7f0`), a dashed frame, one white symbol | the example skills Emkay Dev and Blocks start from – meant to be replaced |

Emkay's own logo and menu icons are drawn here too (`emkay`, `settings`, `panel` …);
emkay-voice/emkay's `tools/make_icons.py` fetches them into its `web/menu/`.

Emkay's face: two eyes – a grey ring (`#555`) with a white arc on top – and a
smile. Accent colour `#22a7f0`. Use `face()` in the tool, never draw it by hand.

A plugin that does the device part of a skill gets the skill's icon
(ovos-network-log has Guardian's shield, ovos-PHAL-plugin-home has the house, ovos-xray has What happened?'s magnifying glass, `activity`).

## Tile colours

Pick a colour no other tile uses, so two skills never look the same in the
store. Taken so far:

| Colour | Skill |
|---|---|
| `#4085DB` | calculator |
| `#40DBB0` | convert |
| `#1F8AC0` | geography, geography practice |
| `#8E24AA` | geometry, geometry practice |
| `#DB4062` | math practice |
| `#DB6140` | NATO alphabet |
| `#40A0DB` | Morse code |
| `#2D8A6D` | OPDS books |
| `#2A6EBB` | Wikidata |
| `#3A86C8` | documents |
| `#0097A7` | auto volume |
| `#2BB39A` | fairy-tale providers (storybook) |
| `#4F6D8F` | other reading providers (book) |
| `#8E44AD` | offline wiki |
| `#C45A28` | intercom |
| `#E07B39` | overheard manners |
| `#5C6BC0` | calendar (skill and plugins) |
| `#7CB342` | lists |
| `#D4483B` | recipe helper |
| `#C77700` | kitchen basics, cooking practice |
| `#8D6E63` | schedule |
| `#E6B422` | day plan |
| `#26A69A` | OCP text reading |
| `#27AE60` | science practice |
| `#F39C12` | trivia quiz |
| `#C2185B` | the house's speakers (media output) |
| `#00A86B` | this device as a speaker for others (media receiver) |
| `#7A3E48` | hygge (screensavers) |
| `#E05C8A` | photo frame |
| `#00695C` | teach me (fallback-learn) |
| `#6D4C9F` | adventures (the engine) |
| `#0E4D64` | the sunken ship (adventure) |
| `#5B1A3A` | Cloak of Darkness (adventure) |
| `#4E5D3A` | Colossal Cave (adventure) |
| `#14213D` | Emkay in space (adventure) |
| `#B9770E` | The Hatchery (adventure) |
| `#8E244D` | The Great Egg Hunt (adventure) |
| `#7F1D1D` | The Dragon's Egg (adventure) |
| `#4527A0` | Emkay's Quest (adventure) |
| `#283A7A` | The Night Watch (adventure) |
| `#2E1065` | Pixman (game) |
| `#1E3A8A` | Star Patrol (game) |
| `#D35400` | draw and guess (game) |
| `#00617A` | Light Trails (game) |
| `#1A7F3C` | The Worm (game) |
| `#2F6F4F` | network scanner (skill and plugin) |
| `#546E7A` | patient listening (the library) |
| `#F25C54` | knock knock (jokes) |
| `#FF7043` | funny faces |
| `#B5651D` | the Molbo stories |
| `#355C7D` | when (plans for later and when something happens) |
| `#A23B72` | bus names (ovos-bus-names) |
| `#FFB300` | bricks (skill and the LEGO® build buddy plugin) |
| `#9E9D24` | build buddy |
| `#5D8233` | my radio |
| `#1B5E20` | radio (the guide) |
| `#880E4F` | DR and the other radio providers |
| `#AD1457` | my music |
| `#B71C1C` | Archive TV (a TV provider) |
| `#1565C0` | TV |
| `#006978` | UN & EU (a TV provider) |
| `#5E35B1` | YouTube on TV (a TV provider) |
| `#827717` | DR and other broadcasters (TV providers) |
| `#3949AB` | inside voice (skill and noise-level plugin) |
| `#7B5E2B` | routing judge |
| `#37474F` | every data package (kept for them) |
| `#A8551C` | taking sentences apart (ovos-sentence) |
| `#4A148C` | people (ovos-people-plugin) |

## Brand logos

A plugin for a product (IKEA DIRIGERA, Philips Hue, Shelly, Home Assistant,
Music Assistant, Google Cast, Snapcast) uses the brand's own logo, unchanged, from
[Home Assistant's brands](https://github.com/home-assistant/brands) – that is
where people look for "the IKEA one". The README's License section says whose
trademark it is and that it is shown only to say what the plugin works with.
Never put Emkay's face on a brand's logo.

## In the repo

- `icon.png` (512 px) in the repo's root – what the store and Klondike find.
  An `icon.svg` beside it is welcome.
- The README's first line shows it (see [readme](readme.md)). A repo that is no package – a site, data, a model – points at
  the picture here in `icons/` instead of keeping a copy.
- `pyproject.toml` `[project.urls] Icon` and each `skill.json`'s `icon` point at
  it as a raw GitHub URL.

## Skills made in Emkay Blocks

Every skill Emkay Blocks makes starts with a stand-in `icon.svg` – the example
tile with the skill's first letter – and its README says where to put your own
icon and text ("Make it yours"). Blocks' examples swap the stand-in for their
own icon from [icons/](../icons).
