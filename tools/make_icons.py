"""emkay-voice's icons, drawn from code so they stay alike.

    python tools/make_icons.py          writes icons/<name>.svg and icons/<name>.png (512 px)

Four families (guide/icons.md says which to use when):
  * emkay   - black, white strokes, Emkay's face: things about Emkay itself
  * tile    - a coloured square, one white symbol, no face: for any OpenVoiceOS
  * teacher - dark navy, coloured details: the teacher and music skills
  * data    - one grey tile and drum for all, a sign for what is inside: data packages

Every icon is a 512 x 512 square with rounded corners (rx 96). A new icon is a
new entry in ICONS; copy icons/<name>.png into the repo as icon.png.
"""
import math
import shutil
import subprocess
from pathlib import Path

BLUE = "#22a7f0"     # Emkay's accent colour
NAVY = "#1E2735"     # the teacher family's tile
W = 'fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"'


# ---- building blocks ---------------------------------------------------------

def face(cx, cy, gap, r, mouth_y, mouth_w, width=26):
    """Emkay's eyes (a grey ring with a white arc on top) and smile around (cx, cy)."""
    eyes = "".join(
        f'<circle cx="{x}" cy="{cy}" r="{r}" stroke="#555"/>'
        f'<path d="M{x - r} {cy}a{r} {r} 0 0 1 {2 * r} 0" stroke="#fff"/>'
        for x in (cx - gap, cx + gap))
    smile = f'<path d="M{cx - mouth_w} {mouth_y}q{mouth_w} {mouth_w * 0.7:.0f} {2 * mouth_w} 0" stroke="#fff"/>'
    return f'<g fill="none" stroke-width="{width}" stroke-linecap="round">{eyes}{smile}</g>'


def tile(color, *parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
            f'<rect width="512" height="512" rx="96" fill="{color}"/>{"".join(parts)}</svg>\n')


def emkay(*parts):
    """The Emkay family: a black tile."""
    return tile("#000", *parts)


def star(cx, cy, r):
    k = r * 0.28
    return (f'<path d="M{cx} {cy - r} Q{cx + k} {cy - k} {cx + r} {cy} Q{cx + k} {cy + k} {cx} {cy + r} '
            f'Q{cx - k} {cy + k} {cx - r} {cy} Q{cx - k} {cy - k} {cx} {cy - r} Z" fill="#fff"/>')


def open_book(top, bottom, dip=30):
    """An open book seen from the front: two pages and the spine."""
    return (f'<path d="M256 {top + dip} C206 {top} 138 {top - 6} 76 {top + 14} V{bottom - 20} '
            f'C138 {bottom - 40} 206 {bottom - 34} 256 {bottom} C306 {bottom - 34} 374 {bottom - 40} 436 {bottom - 20} '
            f'V{top + 14} C374 {top - 6} 306 {top} 256 {top + dip} Z M256 {top + dip} V{bottom}" {W}/>')


def question(x, y=330):
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" '
            f'font-size="200" fill="#fff" text-anchor="middle">?</text>')


def gear(cx, cy, r_out, r_in, teeth, tooth=0.42):
    """A gear's outline: `teeth` flat-topped teeth between radius r_in and r_out."""
    pts = []
    step = 2 * math.pi / teeth
    for i in range(teeth):
        a = i * step - math.pi / 2
        half = step * tooth / 2           # half a tooth's width at the top
        for ang, r in ((a - step / 2 + half * 0.3, r_in), (a - half, r_out),
                       (a + half, r_out), (a + step / 2 - half * 0.3, r_in)):
            pts.append(f"{cx + r * math.cos(ang):.1f} {cy + r * math.sin(ang):.1f}")
    return "M" + " L".join(pts) + " Z"


def pixel_face(x0, y0, cell):
    """Emkay's face as square pixels, the way a terminal draws it with half blocks: two rings, white on top
    and grey below, and the smile, on a 26 x 18 grid of `cell` px squares from (x0, y0)."""
    out = []
    for row in range(18):
        for col in range(26):
            x, y = col + 0.5, row + 0.5
            colour = None
            for ex in (7.0, 19.0):
                if abs(math.hypot(x - ex, y - 6.5) - 3.7) < 0.95:
                    colour = "#fff" if y < 6.5 else "#555"
            dx = x - 13
            if abs(dx) < 5.2 and abs(y - (14.2 - 0.09 * dx * dx)) < 0.75:
                colour = "#fff"
            if colour:
                out.append(f'<rect x="{x0 + col * cell}" y="{y0 + row * cell}" width="{cell}" height="{cell}" fill="{colour}"/>')
    return "".join(out)


EAR = ('<path d="M150 214 a106 106 0 0 1 212 0 c0 62 -50 84 -62 122 c-12 40 -36 74 -82 74 '
       'c-30 0 -50 -16 -58 -36"/><path d="M206 222 a50 50 0 0 1 100 0 c0 30 -28 40 -40 60"/>')

HOUSE = ('<path d="M76 246 L256 92 L436 246" fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>'
         '<path d="M118 214 V418 H394 V214" fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>'
         '<path d="M342 164 V108 H384 V198" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')


DATA = "#37474F"     # every data package's tile


def data(*parts):
    """A data package: the same grey tile and drum for all of them, with a sign on it for what is inside."""
    return tile(DATA, f'<g {W}><ellipse cx="256" cy="126" rx="140" ry="46"/><path d="M116 126V386C116 442 396 442 396 386V126"/></g>', *parts)


# ---- the icons -----------------------------------------------------------------

ICONS = {
    # ---- emkay family ----
    # Emkay's own logo: just the face
    "emkay": emkay('<g fill="none" stroke-width="30" stroke-linecap="round">'
                   '<circle cx="166" cy="210" r="56" stroke="#555"/><path d="M110 210a56 56 0 0 1 112 0" stroke="#fff"/>'
                   '<circle cx="346" cy="210" r="56" stroke="#555"/><path d="M290 210a56 56 0 0 1 112 0" stroke="#fff"/>'
                   '<path d="M186 352q70 50 140 0" stroke="#fff"/></g>'),
    # Emkay built of bricks: the face on one, two studs on top (emkay-brick)
    "emkay-brick": emkay(
        f'<g {W}><rect x="86" y="176" width="340" height="236" rx="18"/><path d="M130 176V122H218V176M294 176V122H382V176"/></g>',
        face(256, 272, 60, 34, 346, 44, 24)),
    # a screen with a play button, and the smile under it: Emkay's films and songs (media)
    "media": emkay(
        f'<g {W}><rect x="76" y="112" width="360" height="236" rx="28"/><path d="M196 412q60 40 120 0"/></g>',
        f'<path d="M222 174L312 230L222 286z" fill="{BLUE}" stroke="{BLUE}" stroke-width="16" stroke-linejoin="round"/>'),
    # the face, called from both sides: the wake word (hey-emkay-wakeword)
    "wakeword": emkay(
        face(256, 232, 66, 40, 326, 52),
        f'<path d="M104 176q-44 80 0 160M408 176q44 80 0 160" fill="none" stroke="{BLUE}" stroke-width="26" stroke-linecap="round"/>'),
    # sound that becomes lines of text (stt-models)
    "stt-models": emkay(
        f'<path d="M84 226V286M132 176V336M180 126V386M228 206V306" fill="none" stroke="{BLUE}" stroke-width="26" stroke-linecap="round"/>',
        f'<path d="M288 186H428M288 256H428M288 326H374" {W}/>'),
    # Emkay Home: the house with its chimney, the face in it (also ovos-skill-home, ovos-PHAL-plugin-home)
    "emkay-home": emkay(HOUSE, face(256, 290, 50, 32, 362, 40, 22)),
    # a shield, the face on it: Guardian (also ovos-network-log)
    "guardian": emkay(
        '<path d="M256 64 L416 118 V244 Q416 384 256 452 Q96 384 96 244 V118 Z" fill="none" '
        'stroke="#fff" stroke-width="26" stroke-linejoin="round"/>',
        face(256, 226, 58, 34, 318, 48, 22)),
    # a globe of meridians with a route of messages across it: OVOS Atlas (emkay-voice/atlas)
    "atlas": tile(
        NAVY,
        '<g fill="none" stroke="#22a7f0" stroke-width="19" stroke-linecap="round">'
        '<circle cx="256" cy="256" r="160"/><ellipse cx="256" cy="256" rx="72" ry="160"/>'
        '<path d="M100 208h312M100 304h312M256 96v320"/></g>',
        '<path d="M184 208 328 304M328 304 328 160" fill="none" stroke="#3ecf8e" stroke-width="13" '
        'stroke-dasharray="16 19"/>',
        '<g fill="#3ecf8e"><circle cx="184" cy="208" r="26"/><circle cx="328" cy="304" r="26"/>'
        '<circle cx="328" cy="160" r="19"/></g>'),
    # a pickaxe and a gold nugget: OVOS Klondike Mercantile (emkay-voice/klondike), digging GitHub for OVOS
    "klondike": tile(
        NAVY,
        '<path d="M150 392 L326 178" fill="none" stroke="#c7d0dc" stroke-width="28" stroke-linecap="round"/>',
        '<path d="M206 128 Q318 104 404 214" fill="none" stroke="#22a7f0" stroke-width="34" stroke-linecap="round"/>',
        '<path d="M318 354 L360 318 L414 330 L436 374 L406 414 L348 418 L314 390 Z" fill="#ffb347"/>',
        '<path d="M370 342 l6 16 16 6 -16 6 -6 16 -6 -16 -16 -6 16 -6 z" fill="#fff"/>'),
    # a gold pan with nuggets in it, under the atlas' map of points and lines: ovos-prospector, Klondike's
    # gold and the atlas' map as answers
    "prospector": tile(
        NAVY,
        '<g fill="none" stroke="#22a7f0" stroke-width="14" stroke-linecap="round"><path d="M150 188 L256 130 L362 188 L300 244"/></g>',
        '<g fill="#22a7f0"><circle cx="150" cy="188" r="24"/><circle cx="256" cy="130" r="24"/>'
        '<circle cx="362" cy="188" r="24"/><circle cx="300" cy="244" r="20"/></g>',
        '<path d="M88 300 Q256 262 424 300 L392 376 Q256 418 120 376 Z" fill="#c7d0dc"/>',
        '<path d="M120 310 Q256 286 392 310" fill="none" stroke="#8b97a8" stroke-width="12" stroke-linecap="round"/>',
        '<path d="M212 330 L238 312 L270 320 L278 346 L254 362 L222 358 Z" fill="#ffb347"/>',
        '<path d="M300 336 L318 326 L338 334 L336 354 L314 360 Z" fill="#ffb347"/>',
        '<path d="M246 324 l5 12 12 5 -12 5 -5 12 -5 -12 -12 -5 12 -5 z" fill="#fff"/>'),
    # a terminal window with the face and a prompt in it: Emkay Terminal
    "terminal": emkay(
        f'<g {W}><rect x="72" y="92" width="368" height="328" rx="30"/><path d="M72 156 H440"/>'
        '<path d="M124 330 L164 356 L124 382 M196 382 H256"/></g>',
        face(256, 226, 58, 28, 282, 40, 22)),
    # a terminal window with the face drawn in square pixels: ovos-gui-tui, the screen in a terminal
    "gui-tui": emkay(
        f'<g {W}><rect x="64" y="84" width="384" height="344" rx="34"/><path d="M64 156 H448"/></g>',
        pixel_face(100, 180, 12)),
    # a shopping bag with the face on it: the store
    "store": emkay(
        f'<g {W}><path d="M116 186 H396 L374 436 Q372 452 356 452 H156 Q140 452 138 436 Z"/>'
        '<path d="M198 186 V150 a58 58 0 0 1 116 0 V186"/></g>',
        face(256, 276, 50, 30, 362, 44, 22)),
    # two cards, the face on the front one: an Emkay for each occasion (profiles)
    "profiles": emkay(
        f'<path d="M176 96 H392 a32 32 0 0 1 32 32 V340" fill="none" stroke="{BLUE}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"/>',
        f'<rect x="88" y="164" width="264" height="260" rx="32" {W}/>',
        face(220, 268, 52, 32, 340, 42, 22)),
    # a screen on a stand, the face on the screen: kiosk
    "kiosk": emkay(
        f'<g {W}><rect x="84" y="88" width="344" height="244" rx="30"/><path d="M256 332 V404 M172 424 H340"/></g>',
        face(256, 196, 64, 32, 268, 46, 22)),
    # a browser window, the face in it: the browser plugins
    "browser": emkay(
        f'<g {W}><rect x="64" y="84" width="384" height="344" rx="34"/><path d="M64 164 H448"/></g>',
        f'<g fill="{BLUE}"><circle cx="112" cy="124" r="14"/><circle cx="156" cy="124" r="14"/><circle cx="200" cy="124" r="14"/></g>',
        face(256, 270, 56, 32, 352, 46, 22)),
    # Hears: a microphone with the face in its head, sound coming in (STT plugins)
    "hears": emkay(
        f'<g {W}><rect x="176" y="64" width="160" height="244" rx="80"/>'
        '<path d="M130 250 a126 126 0 0 0 252 0 M256 376 V440 M196 444 H316"/></g>',
        face(256, 170, 36, 22, 232, 30, 18),
        f'<g fill="none" stroke="{BLUE}" stroke-width="22" stroke-linecap="round">'
        '<path d="M120 120 q-34 56 0 112 M74 92 q-52 84 0 168"/></g>'),
    # Speaks: a speech bubble with the face in it, sound going out (TTS plugins)
    "speaks": emkay(
        f'<g {W}><path d="M120 84 H340 Q392 84 392 136 V300 Q392 352 340 352 H210 L132 428 V352 H120 '
        'Q68 352 68 300 V136 Q68 84 120 84 Z"/></g>',
        face(230, 196, 50, 28, 276, 42, 22),
        f'<g fill="none" stroke="{BLUE}" stroke-width="22" stroke-linecap="round">'
        '<path d="M418 176 q20 42 0 84 M450 150 q34 68 0 136"/></g>'),
    # a loudspeaker with the face on it: sound played in the browser
    "audio": emkay(
        f'<g {W}><rect x="128" y="56" width="256" height="400" rx="34"/><circle cx="256" cy="330" r="70"/></g>',
        f'<circle cx="256" cy="330" r="20" fill="{BLUE}"/>',
        face(256, 146, 44, 24, 204, 34, 18)),
    # a screen with the face on it and a play sign: video shown in the browser
    "video": emkay(
        f'<g {W}><rect x="56" y="76" width="400" height="296" rx="34"/><path d="M186 436 H326"/></g>',
        face(256, 158, 62, 32, 212, 46, 20),
        f'<path d="M238 326 L238 278 L282 302 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="12" stroke-linejoin="round"/>'),
    # Thinks: a brain, the face in it (the assist pipeline)
    "thinks": emkay(
        f'<g {W}><path d="M256 98 C232 70 168 72 158 122 C112 118 82 162 100 202 C64 226 66 290 108 306 '
        'C100 356 150 392 196 376 C210 410 248 420 256 404 C264 420 302 410 316 376 C362 392 412 356 404 306 '
        'C446 290 448 226 412 202 C430 162 400 118 354 122 C344 72 280 70 256 98 Z"/><path d="M256 98 V170"/></g>',
        face(256, 240, 58, 30, 318, 46, 22)),
    # the house with four buttons in it, one lit: the home's buttons on the screen (ovos-skill-home-panel)
    "home-panel": emkay(HOUSE,
        '<g fill="none" stroke="#fff" stroke-width="20" stroke-linejoin="round">'
        '<rect x="274" y="244" width="62" height="54" rx="14"/><rect x="176" y="328" width="62" height="54" rx="14"/>'
        '<rect x="274" y="328" width="62" height="54" rx="14"/></g>',
        f'<rect x="176" y="244" width="62" height="54" rx="14" fill="{BLUE}" stroke="{BLUE}" stroke-width="20" '
        'stroke-linejoin="round"/>'),
    # the house, the face in it and a note beside: the house's music, lent to its
    # Emkays (ovos-PHAL-plugin-media-lender in the house, ovos-media-provider-peer
    # on the Emkay)
    "house-music": emkay(HOUSE, face(208, 290, 36, 22, 350, 30, 18),
        f'<g fill="none" stroke="{BLUE}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M334 366 V250 L372 264"/></g>',
        f'<ellipse cx="312" cy="368" rx="26" ry="20" fill="{BLUE}"/>'),
    # three Emkays, linked: peers
    "peers": emkay(
        f'<g fill="none" stroke="{BLUE}" stroke-width="18" stroke-linecap="round">'
        '<path d="M210 196 L160 300 M302 196 L352 300 M226 380 H286"/></g>',
        f'<g {W.replace("26", "22")}><rect x="186" y="64" width="140" height="124" rx="26"/>'
        '<rect x="66" y="308" width="140" height="124" rx="26"/><rect x="306" y="308" width="140" height="124" rx="26"/></g>',
        face(256, 120, 26, 14, 156, 20, 12), face(136, 364, 26, 14, 400, 20, 12),
        face(376, 364, 26, 14, 400, 20, 12)),

    # ---- Emkay's own menu (emkay-voice/emkay web/menu/, fetched by its tools/make_icons.py) ----
    # a gear, the face in it: Emkay's settings
    "settings": emkay(
        f'<path d="{gear(256, 256, 196, 160, 8)}" fill="none" stroke="#fff" stroke-width="24" '
        'stroke-linejoin="round"/>',
        face(256, 236, 52, 30, 318, 42, 22)),
    # two sliders, the face between them: OVOS' control panel
    "panel": emkay(
        '<g fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round"><path d="M96 112 H416 M96 400 H416"/></g>',
        '<g fill="#000" stroke="#22a7f0" stroke-width="26"><circle cx="186" cy="112" r="36"/><circle cx="326" cy="400" r="36"/></g>',
        face(256, 236, 52, 30, 308, 42, 22)),
    # a phone with the face on its screen and an arrow down onto it: install as an app
    "install": emkay(
        f'<g {W}><rect x="150" y="64" width="212" height="384" rx="34"/><path d="M228 404 H284"/></g>',
        face(256, 200, 40, 24, 268, 34, 18),
        f'<g fill="none" stroke="{BLUE}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round">'
        '<path d="M256 300 V358 M226 330 L256 360 L286 330"/></g>'),
    # code brackets around the face, an arrow down under it: a skill from GitHub
    "github": emkay(
        f'<g {W}><path d="M150 120 L70 210 L150 300 M362 120 L442 210 L362 300"/></g>',
        face(256, 190, 44, 26, 262, 38, 20),
        f'<g fill="none" stroke="{BLUE}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round">'
        '<path d="M256 330 V430 M214 390 L256 432 L298 390"/></g>'),
    # a box with the face on its front and an arrow going in: Backup & share (emkay#339)
    "backup": emkay(
        f'<g {W}><rect x="86" y="176" width="340" height="258" rx="32"/><path d="M86 244 H426"/></g>',
        face(256, 318, 50, 28, 386, 42, 20),
        f'<g fill="none" stroke="{BLUE}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round">'
        '<path d="M256 56 V178 M212 134 L256 178 L300 134"/></g>'),
    # code brackets with the face between them and a blue slash: Emkay Dev (emkay#339)
    "emkay-dev": emkay(
        f'<g {W}><path d="M146 136 L60 256 L146 376 M366 136 L452 256 L366 376"/></g>',
        face(256, 226, 48, 28, 300, 40, 20),
        f'<path d="M222 420 L290 340" fill="none" stroke="{BLUE}" stroke-width="26" stroke-linecap="round"/>'),
    # a microphone with the face in its head, sound waves at its sides: microphone and speaker
    "sound": emkay(
        f'<g {W}><rect x="176" y="64" width="160" height="244" rx="80"/>'
        '<path d="M130 250 a126 126 0 0 0 252 0 M256 376 V440 M196 444 H316"/></g>',
        face(256, 170, 36, 22, 232, 30, 18),
        f'<g fill="none" stroke="{BLUE}" stroke-width="22" stroke-linecap="round">'
        '<path d="M96 130 q-34 56 0 112 M416 130 q34 56 0 112"/></g>'),
    # a magnifying glass with the face in it: what is happening inside Emkay
    "activity": emkay(
        f'<g {W}><circle cx="226" cy="226" r="140"/><path d="M326 326 L436 436"/></g>',
        face(226, 206, 46, 26, 278, 40, 20)),
    # a light bulb with the face in it, lit: Emkay in the smart home (Home Assistant)
    "smart-home": emkay(
        f'<g {W}><path d="M196 352 C196 300 116 268 116 196 A140 140 0 0 1 396 196 C396 268 316 300 316 352 Z"/>'
        '<path d="M206 404 H306 M222 452 H290"/></g>',
        face(256, 196, 46, 28, 268, 38, 20),
        f'<g fill="none" stroke="{BLUE}" stroke-width="22" stroke-linecap="round">'
        '<path d="M256 22 V44 M64 196 H86 M426 196 H448 M120 64 L136 80 M392 64 L376 80"/></g>'),
    # two Emkays and arrows: My Emkay (also ovos-PHAL-plugin-sync)
    "my-emkay": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#000"/><g fill="none" stroke="#fff" stroke-width="22" stroke-linejoin="round" stroke-linecap="round"><rect x="70" y="150" width="150" height="212" rx="30"/><rect x="292" y="150" width="150" height="212" rx="30"/><path d="M160 108Q256 52 352 108"/><path d="M314 74 352 108 306 124"/><path d="M352 404Q256 460 160 404"/><path d="M198 438 160 404 206 388"/></g><g fill="none" stroke-width="14" stroke-linecap="round"><circle cx="122" cy="236" r="16" stroke="#555"/><path d="M106 236a16 16 0 0 1 32 0" stroke="#fff"/><circle cx="168" cy="236" r="16" stroke="#555"/><path d="M152 236a16 16 0 0 1 32 0" stroke="#fff"/><path d="M124 290q21 14 42 0" stroke="#fff"/><circle cx="344" cy="236" r="16" stroke="#555"/><path d="M328 236a16 16 0 0 1 32 0" stroke="#fff"/><circle cx="390" cy="236" r="16" stroke="#555"/><path d="M374 236a16 16 0 0 1 32 0" stroke="#fff"/><path d="M346 290q21 14 42 0" stroke="#fff"/></g></svg>''' + "\n",
    # a note pair: music
    "music": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#000"/><g fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"><path d="M200 360V150l190-40v210"/><circle cx="160" cy="360" r="44"/><circle cx="350" cy="320" r="44"/></g></svg>''' + "\n",
    # waves around a dot: the browser's sensors
    "sensors": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#000"/><g fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"><circle cx="256" cy="256" r="40"/><path d="M176 176a113 113 0 0 0 0 160M336 176a113 113 0 0 1 0 160M120 120a192 192 0 0 0 0 272M392 120a192 192 0 0 1 0 272"/></g></svg>''' + "\n",

    # ---- tile family ----
    # a sentence, and the same one in its pieces: ovos-sentence (take a sentence apart)
    "sentence": tile("#A8551C",
        '<g fill="#fff"><rect x="96" y="120" width="320" height="76" rx="38"/><rect x="78" y="330" width="104" height="76" rx="38" transform="rotate(-9 130 368)"/>'
        '<rect x="208" y="322" width="76" height="76" rx="38"/><rect x="306" y="332" width="128" height="76" rx="38" transform="rotate(8 370 370)"/></g>',
        '<path d="M160 236 L140 286 M248 236 V278 M344 236 L364 288" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round" stroke-dasharray="1 26"/>'),
    # a radar: the rings, the sweep and the devices it found - the network
    # scanner (skill and plugin)
    "network-scanner": tile("#2F6F4F",
        f'<g {W.replace("26", "20")}><circle cx="256" cy="256" r="176"/><circle cx="256" cy="256" r="112"/></g>',
        f'<g {W}><path d="M256 256 L380 132"/></g>',
        '<path d="M256 256 L380 132 A176 176 0 0 1 432 256 Z" fill="#fff" opacity="0.28"/>',
        '<g fill="#fff"><circle cx="256" cy="256" r="22"/><circle cx="394" cy="208" r="20"/>'
        '<circle cx="130" cy="328" r="18"/><circle cx="282" cy="316" r="15"/><circle cx="173" cy="137" r="13"/></g>'),
    # a calendar page: the calendar plugins
    "calendar": tile("#5C6BC0",
        f'<g {W}><rect x="88" y="116" width="336" height="316" rx="40"/><path d="M88 200 H424 M176 80 V146 M336 80 V146"/></g>',
        '<g fill="#fff">' + "".join(f'<circle cx="{x}" cy="{y}" r="16"/>'
                                     for y in (264, 320, 376) for x in (168, 256, 344)) + '</g>'),
    # a loudspeaker, sound going out: the speakers of a house, room by room
    # (ovos-PHAL-plugin-media-output)
    "speakers": tile("#C2185B",
        f'<g {W}><rect x="112" y="72" width="216" height="368" rx="34"/><circle cx="220" cy="320" r="68"/>'
        '<circle cx="220" cy="160" r="26"/></g>',
        f'<g {W.replace("26", "22")}><path d="M380 196 q30 60 0 120 M424 156 q52 100 0 200"/></g>'),
    # a loudspeaker, sound coming in: this device as a speaker for others, Music Assistant
    # and later Snapcast and AirPlay (ovos-PHAL-plugin-media-receiver)
    "speaker-receiver": tile("#00A86B",
        f'<g {W}><rect x="184" y="72" width="216" height="368" rx="34"/><circle cx="292" cy="320" r="68"/>'
        '<circle cx="292" cy="160" r="26"/></g>',
        f'<g {W.replace("26", "22")}><path d="M132 196 q30 60 0 120 M88 156 q52 100 0 200"/></g>'),
    # a cooking pot, steam rising: recipes, read a step at a time (ovos-skill-recipe-helper)
    "recipe": tile("#D4483B",
        f'<g {W}><path d="M108 236 H404 V356 Q404 424 336 424 H176 Q108 424 108 356 Z"/>'
        '<path d="M108 270 H64 M404 270 H448 M96 236 H416"/></g>',
        f'<g {W.replace("26", "22")}><path d="M184 186 q-24 -30 0 -60 q24 -30 0 -60 M256 186 q-24 -30 0 -60 '
        'q24 -30 0 -60 M328 186 q-24 -30 0 -60 q24 -30 0 -60"/></g>'),
    # a list with ticks: shopping and other lists (ovos-skill-lists)
    "lists": tile("#7CB342",
        f'<g {W}><path d="M100 150 l28 28 l48 -52 M100 262 l28 28 l48 -52"/>'
        '<rect x="100" y="334" width="72" height="72" rx="14"/><path d="M230 154 H412 M230 266 H412 M230 370 H360"/></g>'),
    # a timetable: schedules (ovos-skill-schedule)
    "schedule": tile("#8D6E63",
        f'<g {W}><rect x="76" y="100" width="360" height="312" rx="34"/><path d="M76 180 H436 M196 180 V412 M316 180 V412 M76 296 H436"/></g>',
        '<g fill="#fff"><rect x="96" y="120" width="80" height="40" rx="10"/><rect x="216" y="120" width="80" height="40" rx="10"/>'
        '<rect x="336" y="120" width="80" height="40" rx="10"/></g>'),
    # steps down a line, the first one ticked off: the day's routines (ovos-skill-day-plan)
    "day-plan": tile("#E6B422",
        f'<g {W}><path d="M148 136 V376"/><path d="M236 136 H412 M236 256 H384 M236 376 H344"/></g>',
        '<circle cx="148" cy="136" r="44" fill="#fff"/>'
        '<path d="M127 137 l15 16 l28 -32" fill="none" stroke="#E6B422" stroke-width="18" '
        'stroke-linecap="round" stroke-linejoin="round"/>',
        f'<g {W.replace("26", "22")}><circle cx="148" cy="256" r="30" fill="#E6B422"/>'
        '<circle cx="148" cy="376" r="30" fill="#E6B422"/></g>'),
    # a clock, and a spark for "when something happens": anything said now, done later (ovos-skill-when)
    "when": tile("#355C7D",
        f'<g {W}><circle cx="220" cy="292" r="148"/><path d="M220 210 V292 L280 330"/></g>',
        '<path d="M376 36 L300 188 H362 L326 300 L456 140 H392 L436 36 Z" fill="#fff" stroke="#355C7D" '
        'stroke-width="20" stroke-linejoin="round"/>'),
    # a play button in a speech bubble: text read aloud as media
    "ocp-tts": tile("#26A69A",
        f'<g {W}><path d="M120 92 H392 Q440 92 440 140 V300 Q440 348 392 348 H232 L150 424 V348 H120 '
        'Q72 348 72 300 V140 Q72 92 120 92 Z"/></g>',
        '<path d="M214 150 L334 220 L214 290 Z" fill="#fff" stroke="#fff" stroke-width="20" stroke-linejoin="round"/>'),
    # an ear, the volume going up: auto volume (skill and plugin)
    "autovolume": tile("#0097A7",
        f'<g {W} transform="translate(-40 20)">{EAR}</g>',
        '<g fill="#fff"><rect x="356" y="300" width="28" height="60" rx="10"/>'
        '<rect x="398" y="240" width="28" height="120" rx="10"/><rect x="440" y="180" width="28" height="180" rx="10"/></g>'),
    # a noise meter with its needle low, and three marks for louder and louder:
    # inside voice (ovos-skill-inside-voice and the noise-level plugin)
    "inside-voice": tile("#3949AB",
        f'<g {W}><path d="M84 344 A172 172 0 0 1 428 344"/><path d="M256 344 L166 282"/>'
        '<path d="M256 172 V216 M378 222 L346 254"/></g>',
        '<circle cx="256" cy="344" r="34" fill="#fff"/>'),
    # two arrows, one each way: a bus message's old name and its ovos.* name (ovos-bus-names)
    "bus-names": tile("#A23B72",
        f'<g {W}><path d="M112 196 H384 M320 132 L384 196 L320 260"/>'
        '<path d="M400 316 H128 M192 252 L128 316 L192 380"/></g>'),
    # somebody big and somebody small: who is talking (ovos-people-plugin)
    "people": tile("#4A148C",
        f'<g {W}><circle cx="192" cy="176" r="62"/><path d="M84 400 V372 A108 108 0 0 1 300 372 V400"/>'
        '<circle cx="354" cy="236" r="44"/><path d="M356 324 A76 76 0 0 1 432 400"/></g>'),
    # an ear and a swearing speech bubble: overheard manners
    "overheard": tile("#E07B39",
        f'<g {W} transform="translate(60 70)">{EAR}</g>',
        f'<g {W.replace("26", "22")}><path d="M70 70 H250 Q282 70 282 102 V176 Q282 208 250 208 H140 L96 248 V208 H70 '
        'Q38 208 38 176 V102 Q38 70 70 70 Z" fill="#E07B39"/></g>',
        '<text x="160" y="164" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" font-size="76" '
        'fill="#fff" text-anchor="middle">#!@</text>'),
    # an open book under a rainbow: the fairy-tale providers (story-512.png)
    "storybook": tile("#2BB39A",
        f'<g {W}><path d="M120 236 A136 136 0 0 1 392 236 M172 236 A84 84 0 0 1 340 236"/></g>',
        open_book(240, 440, 26), star(104, 120, 34), star(414, 112, 26), star(432, 214, 16)),
    # an open book with lines of text: the other reading providers (book-512.png)
    "book": tile("#4F6D8F", open_book(118, 420, 30),
        f'<g {W.replace("26", "20")}><path d="M118 204 H214 M118 258 H214 M118 312 H190 '
        'M298 204 H394 M298 258 H394 M298 312 H370"/></g>'),
    # a mixing bowl and a whisk: the everyday dishes and what goes in them (ovos-skill-kitchen-basics)
    "kitchen-basics": tile("#C77700",
        f'<g {W}><path d="M76 250 H436 Q430 420 306 424 H206 Q82 420 76 250 Z"/></g>',
        f'<g {W.replace("26", "20")}><path d="M300 250 C236 206 262 128 330 122 C398 116 410 190 352 250 '
        'M322 250 C296 200 312 150 330 122 C356 146 356 200 336 250 M330 122 L346 66"/></g>'),
    # the same bowl, smaller, and a question mark (ovos-skill-cooking-practice)
    "cooking-practice": tile("#C77700",
        f'<g {W}><path d="M64 270 H316 Q312 400 226 404 H154 Q68 400 64 270 Z"/></g>',
        f'<g {W.replace("26", "18")}><path d="M206 270 C156 234 176 170 230 166 C284 162 294 222 248 270 '
        'M230 166 L242 104 M230 166 C214 200 214 236 226 270"/></g>', question(406, 316)),
    # a flask and a question mark
    "science-practice": tile("#27AE60",
        f'<g {W}><path d="M140 92 H260 M172 92 V200 L92 392 Q84 420 114 420 H286 Q316 420 308 392 L228 200 V92"/>'
        '<path d="M126 320 H274"/></g>', question(400)),
    # a light bulb and a question mark
    "trivia-quiz": tile("#F39C12",
        f'<g {W}><path d="M154 330 C154 290 96 266 96 200 A114 114 0 0 1 324 200 C324 266 266 290 266 330 Z"/>'
        '<path d="M164 380 H256 M180 428 H240"/></g>', question(402)),

    # a pencil drawing a squiggly line, and a question mark: draw and guess (ovos-skill-drawing)
    "drawing": tile("#D35400",
        f'<g {W}><path d="M70 430 C110 360 150 460 178 342"/></g>',
        '<g transform="rotate(45 300 220)"><path d="M262 60 H338 V320 L300 392 L262 320 Z" fill="#fff"/>'
        '<path d="M262 118 H338" stroke="#D35400" stroke-width="16"/>'
        '<path d="M287 367 L300 392 L313 367 Z" fill="#D35400"/></g>',
        question(150, 270).replace('font-size="200"', 'font-size="180"')),

    # a candle with its flame and a little warm light: hygge on the screen (ovos-skill-hygge)
    "hygge": tile("#7A3E48",
        f'<g {W}><path d="M206 214 H306 V420 H206 Z"/><path d="M150 420 H362"/></g>',
        '<path d="M256 84 C296 132 300 168 256 190 C212 168 216 132 256 84 Z" fill="#fff"/>',
        f'<g {W.replace("26", "18")} opacity="0.6"><path d="M150 150 A130 130 0 0 1 176 100 M362 150 A130 130 0 0 0 336 100"/></g>'),

    # a picture in a frame - hills and a sun behind a passe-partout: your own pictures (ovos-skill-photo-frame)
    "photo-frame": tile("#E05C8A",
        f'<g {W}><rect x="80" y="100" width="352" height="312" rx="22"/>'
        '<path d="M144 356 L222 268 L270 316 L314 270 L368 356"/></g>',
        f'<g {W.replace("26", "12")}><rect x="128" y="148" width="256" height="216" rx="6"/></g>',
        '<circle cx="320" cy="212" r="26" fill="#fff"/>'),

    # a door with its knocker, and the sound of a knock: knock knock and other jokes (ovos-skill-knockknock)
    "knockknock": tile("#F25C54",
        f'<g {W}><path d="M118 440 V128 Q118 84 162 84 H290 Q334 84 334 128 V440"/><path d="M84 440 H368"/>'
        '<path d="M386 186 Q412 216 386 246 M424 160 Q470 216 424 272"/></g>',
        '<circle cx="226" cy="214" r="34" fill="none" stroke="#fff" stroke-width="18"/>'
        '<circle cx="226" cy="182" r="12" fill="#fff"/><circle cx="296" cy="290" r="16" fill="#fff"/>'),

    # a face pulling a face: one eye winks, the tongue is out (ovos-skill-funny-faces)
    "funny-faces": tile("#FF7043",
        f'<g {W}><circle cx="180" cy="208" r="40"/><path d="M290 214 Q332 170 374 214"/>'
        '<path d="M138 300 Q256 400 374 300"/></g>',
        '<path d="M224 344 V384 A32 32 0 0 0 288 384 V344 Z" fill="#fff"/>'),

    # two notes, one of them a heart: "play some music" plays what you like (ovos-skill-my-music)
    "my-music": tile("#AD1457",
        f'<g {W}><path d="M200 364 V146 L396 104 V300"/><circle cx="158" cy="364" r="42"/></g>',
        '<path d="M352 402 C262 338 276 262 320 262 C338 262 352 276 352 292 C352 276 366 262 384 262 C428 262 442 338 352 402 Z" fill="#fff"/>'),

    # a building brick with four studs, seen from above at an angle – no maker's name on it (ovos-skill-bricks, ovos-build-buddy-plugin-lego)
    "bricks": tile("#FFB300",
        '<g transform="translate(0 34)">'
        f'<g {W}><path d="M256 96 L416 176 V306 L256 386 L96 306 V176 Z"/><path d="M96 176 L256 256 L416 176 M256 256 V386"/></g>'
        '<path d="M222 136 V114 A34 17 0 0 1 290 114 V136 A34 17 0 0 1 222 136 Z" fill="#fff"/>'
        '<ellipse cx="256" cy="114" rx="34" ry="17" fill="none" stroke="#FFB300" stroke-width="8"/>'
        '<path d="M142 176 V154 A34 17 0 0 1 210 154 V176 A34 17 0 0 1 142 176 Z" fill="#fff"/>'
        '<ellipse cx="176" cy="154" rx="34" ry="17" fill="none" stroke="#FFB300" stroke-width="8"/>'
        '<path d="M302 176 V154 A34 17 0 0 1 370 154 V176 A34 17 0 0 1 302 176 Z" fill="#fff"/>'
        '<ellipse cx="336" cy="154" rx="34" ry="17" fill="none" stroke="#FFB300" stroke-width="8"/>'
        '<path d="M222 216 V194 A34 17 0 0 1 290 194 V216 A34 17 0 0 1 222 216 Z" fill="#fff"/>'
        '<ellipse cx="256" cy="194" rx="34" ry="17" fill="none" stroke="#FFB300" stroke-width="8"/>'
        '</g>'),

    # a pair of scales: who should have had the sentence? (ovos-routing-judge)
    "routing-judge": tile("#7B5E2B",
        f'<g {W}><path d="M256 104V404M176 404H336M116 156H396"/><path d="M116 156L64 290H168zM396 156L344 290H448z"/>'
        '<path d="M64 290q52 56 104 0M344 290q52 56 104 0"/></g>'),

    # ---- data packages: the same drum, and a sign for what is in it ----
    # a brick with two studs (bricks-data)
    "data-bricks": data('<path d="M176 258h18v-30h44v30h36v-30h44v30h18v92H176z" fill="#fff"/>'),
    # an apple: what is in the food (ovos-teacher-data-food-<country>)
    "data-food": data(
        '<path d="M256 258C222 232 186 258 196 306C204 346 232 370 256 354C280 370 308 346 316 306C326 258 290 232 256 258z" fill="#fff"/>',
        '<path d="M256 250Q260 218 288 208" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/>'),
    # hills and a sun (ovos-teacher-data-pictures)
    "data-pictures": data('<path d="M170 356L228 262L268 318L292 286L342 356z" fill="#fff"/><circle cx="306" cy="240" r="20" fill="#fff"/>'),
    # a speech bubble with two lines: sentences (ovos-teacher-data-tatoeba)
    "data-sentences": data(
        '<path d="M176 224H336V322H250L212 364V322H176z" fill="#fff" stroke="#fff" stroke-width="10" stroke-linejoin="round"/>',
        f'<path d="M204 256H308M204 290H276" stroke="{DATA}" stroke-width="16" stroke-linecap="round"/>'),
    # A and a: words (ovos-teacher-data-wiktionary)
    "data-words": data(f'<g {W}><path d="M172 356L214 226L256 356M187 312H241"/><circle cx="310" cy="320" r="32"/><path d="M342 284V356"/></g>'),

    # a nut above an open instruction booklet: the build buddy that turns the pages (ovos-skill-build-buddy)
    "build-buddy": tile("#9E9D24",
        open_book(300, 446),
        f'<g {W}><path d="M348 168 302 248 210 248 164 168 210 88 302 88 Z"/><circle cx="256" cy="168" r="36"/></g>'),

    # a boat with a notch cut in its side, and the church bell sunk below it: the Molbo stories (ovos-skill-molbo)
    "molbo": tile("#B5651D",
        f'<g {W}><path d="M96 196 H416 L370 270 H142 Z"/><path d="M256 196 V92 L336 150 H256"/>'
        '<path d="M64 316 q32 -26 64 0 t64 0 t64 0 t64 0 t64 0 t64 0"/></g>',
        '<path d="M300 214 L322 248 L344 214" fill="none" stroke="#fff" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/>',
        '<path d="M256 352 C224 352 212 374 212 398 L198 444 H314 L300 398 C300 374 288 352 256 352 Z" fill="#fff"/>'
        '<circle cx="256" cy="456" r="13" fill="#fff"/>'),

    # an old television with its aerial and two knobs, a film playing: channels of old films (ovos-skill-archive-tv)
    "archive-tv": tile("#B71C1C",
        f'<rect x="84" y="176" width="344" height="236" rx="40" {W}/>',
        f'<path d="M176 84 L256 172 L336 84" {W}/>',
        f'<rect x="126" y="218" width="198" height="152" rx="26" {W.replace('26', '18', 1)}/>',
        '<path d="M202 256 L262 294 L202 332 Z" fill="#fff"/>',
        '<circle cx="376" cy="246" r="18" fill="#fff"/><circle cx="376" cy="308" r="18" fill="#fff"/>'),
    # the same television, with the listings on its screen: channels from providers, and what is on (ovos-skill-tv)
    "tv": tile("#1565C0",
        f'<rect x="84" y="176" width="344" height="236" rx="40" {W}/>',
        f'<path d="M176 84 L256 172 L336 84" {W}/>',
        '<path d="M138 240 H172 M210 240 H374 M138 294 H172 M210 294 H338 M138 348 H172 M210 348 H374" fill="none" stroke="#fff" '
        'stroke-width="24" stroke-linecap="round"/>'),
    # ... with a play mark on it: "play UN TV" (ovos-media-provider-tv)
    "tv-channels": tile("#01579B",
        f'<rect x="84" y="176" width="344" height="236" rx="40" {W}/>',
        f'<path d="M176 84 L256 172 L336 84" {W}/>',
        '<path d="M212 236 L312 294 L212 352 Z" fill="#fff" stroke="#fff" stroke-width="16" stroke-linejoin="round"/>'),
    # ... with the globe on it: the United Nations' and the European Union's own television (ovos-tv-provider-public)
    "tv-public": tile("#006978",
        f'<rect x="84" y="176" width="344" height="236" rx="40" {W}/>',
        f'<path d="M176 84 L256 172 L336 84" {W}/>',
        '<g fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"><circle cx="256" cy="294" r="78"/>'
        '<ellipse cx="256" cy="294" rx="32" ry="78"/><path d="M178 294 H334"/></g>'),
    # ... playing one video after the other: channels one follows on YouTube (ovos-tv-provider-youtube). Not YouTube's logo
    "tv-follow": tile("#5E35B1",
        f'<rect x="84" y="176" width="344" height="236" rx="40" {W}/>',
        f'<path d="M176 84 L256 172 L336 84" {W}/>',
        '<path d="M140 238 L236 294 L140 350 Z" fill="#fff"/>'
        '<path d="M274 246 H376 M274 294 H376 M274 342 H340" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'),
    # ... sending: the few channels of one broadcaster (ovos-tv-provider-dr). Not a broadcaster's logo
    "tv-provider": tile("#827717",
        f'<rect x="84" y="196" width="344" height="216" rx="40" {W}/>',
        f'<path d="M256 196 V150" {W}/>',
        '<path d="M196 138 A84 84 0 0 1 196 54 M316 54 A84 84 0 0 1 316 138" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'
        '<circle cx="256" cy="96" r="24" fill="#fff"/>'
        '<circle cx="166" cy="304" r="26" fill="#fff"/><circle cx="256" cy="304" r="26" fill="#fff"/><circle cx="346" cy="304" r="26" fill="#fff"/>'),
    # a radio with its aerial and a heart on the speaker: "play the radio" plays yours (ovos-media-provider-my-radio)
    "my-radio": tile("#5D8233",
        f'<g {W}><rect x="76" y="186" width="360" height="236" rx="40"/><path d="M150 186 L340 92"/>'
        '<path d="M318 270 H372 M318 330 H372"/></g>',
        '<circle cx="340" cy="92" r="16" fill="#fff"/>',
        '<path d="M196 368 C130 326 134 262 170 262 C184 262 196 274 196 286 C196 274 208 262 222 262 '
        'C258 262 262 326 196 368 Z" fill="#fff"/>'),

    # the radio with its programmes beside it, by the clock (ovos-skill-radio)
    "radio-guide": tile("#1B5E20",
        f'<g {W}><rect x="76" y="186" width="360" height="236" rx="40"/><path d="M150 186 L340 92"/>'
        '<circle cx="186" cy="304" r="58"/><path d="M186 270 V304 L208 320" stroke-width="18"/>'
        '<path d="M292 258 H376 M292 304 H376 M292 350 H346"/></g>',
        '<circle cx="340" cy="92" r="16" fill="#fff"/>'),
    # ... sending: the stations of one country or broadcaster (ovos-radio-provider-*). Not a broadcaster's logo
    "radio-provider": tile("#880E4F",
        f'<g {W}><rect x="76" y="206" width="360" height="216" rx="40"/><path d="M256 206 V150"/>'
        '<path d="M196 138 A84 84 0 0 1 196 54 M316 54 A84 84 0 0 1 316 138" stroke-width="22"/>'
        '<path d="M140 276 H252 M140 314 H252 M140 352 H252"/><circle cx="348" cy="314" r="44"/></g>',
        '<circle cx="256" cy="96" r="24" fill="#fff"/>'),

    # the same radio with a play mark on the speaker: "play P1" (ovos-media-provider-radio)
    "radio-stations": tile("#283593",
        f'<g {W}><rect x="76" y="186" width="360" height="236" rx="40"/><path d="M150 186 L340 92"/>'
        '<path d="M318 270 H372 M318 330 H372"/></g>',
        '<circle cx="340" cy="92" r="16" fill="#fff"/>',
        '<path d="M150 254 L252 304 L150 354 Z" fill="#fff" stroke="#fff" stroke-width="16" stroke-linejoin="round"/>'),

    # a question bubble and an answer bubble: teach the assistant answers (ovos-skill-fallback-learn)
    "learn": tile("#00695C",
        f'<g {W}><path d="M108 70 H300 Q340 70 340 110 V214 Q340 254 300 254 H186 L130 302 V254 H108 '
        'Q68 254 68 214 V110 Q68 70 108 70 Z"/></g>',
        question(204, 220).replace('font-size="200"', 'font-size="150"'),
        '<path d="M232 270 H404 Q444 270 444 310 V396 Q444 436 404 436 H390 V476 L344 436 H232 '
        'Q192 436 192 396 V310 Q192 270 232 270 Z" fill="#fff"/>',
        '<text x="318" y="410" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" '
        'font-size="140" fill="#00695C" text-anchor="middle">!</text>'),

    # a compass rose: voice adventures, explore and find the way (ovos-skill-adventure)
    "adventure": tile("#6D4C9F",
        '<circle cx="256" cy="256" r="176" fill="none" stroke="#fff" stroke-width="26"/>',
        '<path d="M256 112 L292 256 L256 400 L220 256 Z" fill="#fff"/>',
        '<path d="M112 256 L256 230 L400 256 L256 282 Z" fill="#fff" opacity="0.55"/>',
        '<circle cx="256" cy="256" r="18" fill="#6D4C9F"/>'),
    # a sunken ship on the sea floor, bubbles rising (ovos-adventure-plugin-sunken-ship)
    "sunken-ship": tile("#0E4D64",
        f'<g {W} transform="rotate(-12 256 330)"><path d="M86 300 H426 L380 400 H132 Z"/>'
        '<path d="M190 300 V210 H300 V300 M300 230 H350"/></g>',
        f'<g {W.replace("26", "16")}><circle cx="330" cy="150" r="18"/><circle cx="370" cy="96" r="12"/>'
        '<circle cx="306" cy="76" r="9"/></g>',
        '<path d="M60 440 Q160 420 256 440 T452 440" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round" opacity="0.6"/>'),

    # a velvet cloak on its hook (ovos-adventure-plugin-cloak-of-darkness)
    "cloak-of-darkness": tile("#5B1A3A",
        f'<g {W}><path d="M216 92 H296"/><path d="M256 92 V120"/></g>',
        '<path d="M256 128 C226 128 210 146 210 160 L132 424 Q256 456 380 424 L302 160 C302 146 286 128 256 128 Z" fill="#fff"/>',
        '<path d="M210 160 Q256 190 302 160" fill="none" stroke="#5B1A3A" stroke-width="14" stroke-linecap="round"/>'),
    # a lamp in a cave mouth (ovos-adventure-plugin-colossal-cave)
    "colossal-cave": tile("#4E5D3A",
        f'<g {W}><path d="M64 430 C96 250 170 120 256 120 C342 120 416 250 448 430"/></g>',
        '<path d="M232 250 H280 L296 290 V380 H216 V290 Z" fill="#fff"/>',
        '<circle cx="256" cy="330" r="22" fill="#4E5D3A"/><path d="M240 250 Q256 220 272 250" fill="none" stroke="#fff" stroke-width="14"/>'),
    # a round porthole with stars, and the ship's red eye (ovos-adventure-plugin-emkay-in-space)
    "emkay-in-space": tile("#14213D",
        '<circle cx="230" cy="250" r="150" fill="none" stroke="#fff" stroke-width="26"/>',
        star(190, 210, 26), star(276, 300, 16), star(250, 170, 10),
        '<circle cx="410" cy="400" r="58" fill="#fff"/><circle cx="410" cy="400" r="36" fill="#E53935"/>'),

    # an ear and a little clock: ovos-patient-listening, waiting for an answer without the wake word
    "patient-listening": tile("#546E7A",
        f'<g {W} transform="translate(-44 -8)">{EAR}</g>',
        '<circle cx="372" cy="364" r="76" fill="#546E7A" stroke="#fff" stroke-width="22"/>',
        '<path d="M372 318 V364 L404 384" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'),

    # ---- teacher family ----
    # a MIDI plug: five coloured pins, the notch at the bottom
    "midi": tile(NAVY,
        '<circle cx="256" cy="268" r="160" fill="none" stroke="#fff" stroke-width="26"/>'
        '<path d="M226 396 H286 V428 H226 Z" fill="#fff"/>'
        + "".join(f'<circle cx="{256 + 92 * c:.0f}" cy="{268 - 92 * s:.0f}" r="24" fill="{col}"/>'
                  for (c, s), col in zip(((-1, 0), (-0.707, 0.707), (0, 1), (0.707, 0.707), (1, 0)),
                                         (BLUE, "#f5c518", "#ef5b5b", "#4cd28a", "#b07cf0")))),
    # a mortarboard with a blue tassel: ovos-teacher-core, the library behind the teachers
    "teacher-core": tile(NAVY,
        '<path d="M256 120 L456 210 L256 300 L56 210 Z" fill="#fff"/>'
        '<path d="M146 252 V340 Q256 400 366 340 V252" fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round"/>'
        '<path d="M256 210 L400 266 V360" fill="none" stroke="' + BLUE + '" stroke-width="16" stroke-linecap="round"/>'
        '<circle cx="400" cy="376" r="22" fill="' + BLUE + '"/>'),
    # three letter blocks, a b c, stacked like a child's: the reading teacher
    "reading-teacher": tile(NAVY, *(
        f'<rect x="{x}" y="{y}" width="160" height="160" rx="28" fill="{c}"/>'
        f'<text x="{x + 80}" y="{y + 124}" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" '
        f'font-size="132" fill="' + NAVY + f'" text-anchor="middle">{t}</text>'
        for x, y, c, t in ((176, 92, "#f5c518", "b"), (88, 264, BLUE, "a"), (264, 264, "#4cd28a", "c")))),
    # plus, minus, times and divide in four colours: the maths teacher
    "math-teacher": tile(NAVY,
        '<g fill="none" stroke-width="30" stroke-linecap="round">'
        '<path d="M166 108 V224 M108 166 H224" stroke="' + BLUE + '"/>'
        '<path d="M288 166 H404" stroke="#f5c518"/>'
        '<path d="M124 304 L208 388 M208 304 L124 388" stroke="#ef5b5b"/>'
        '<path d="M288 346 H404" stroke="#4cd28a"/></g>'
        '<circle cx="346" cy="300" r="17" fill="#4cd28a"/><circle cx="346" cy="392" r="17" fill="#4cd28a"/>'),
    # two speech bubbles, one language each: the language teacher
    "language-teacher": tile(NAVY,
        '<rect x="76" y="100" width="236" height="156" rx="44" fill="' + BLUE + '"/>'
        '<path d="M124 248 L112 316 L184 252 Z" fill="' + BLUE + '"/>'
        '<path d="M128 156 H260 M128 204 H220" stroke="#fff" stroke-width="24" stroke-linecap="round"/>'
        '<rect x="200" y="236" width="236" height="156" rx="44" fill="#4cd28a"/>'
        '<path d="M388 384 L400 440 L336 388 Z" fill="#4cd28a"/>'
        '<path d="M252 292 H384 M252 340 H344" stroke="' + NAVY + '" stroke-width="24" stroke-linecap="round"/>'),
    # a magnifying glass looking into a small network of coloured nodes: the AI teacher
    # (how the assistant hears, guesses and answers – looked at from the inside)
    "ai-teacher": tile(NAVY,
        '<path d="M318 318 L424 424" stroke="#fff" stroke-width="44" stroke-linecap="round"/>'
        '<circle cx="222" cy="222" r="142" fill="' + NAVY + '" stroke="#fff" stroke-width="26"/>'
        '<path d="M164 186 L276 164 M164 186 L218 280 M276 164 L218 280 M164 186 L130 252 M218 280 L130 252" '
        'stroke="#8fa3bf" stroke-width="10" stroke-linecap="round"/>'
        '<circle cx="164" cy="186" r="26" fill="' + BLUE + '"/><circle cx="276" cy="164" r="26" fill="#f5c518"/>'
        '<circle cx="218" cy="280" r="26" fill="#4cd28a"/><circle cx="130" cy="252" r="20" fill="#ef5b5b"/>'),
    # a little program of blocks – a loop holding a line, indented as code is: the code teacher
    "code-teacher": tile(NAVY,
        '<path d="M96 104 H176 Q184 124 200 124 Q216 124 224 104 H416 V196 H224 Q216 216 200 216 Q184 216 176 196 '
        'H168 V300 H96 Z" fill="' + BLUE + '"/>'
        '<path d="M168 224 H208 Q216 244 232 244 Q248 244 256 224 H408 V292 H168 Z" fill="#f5c518"/>'
        '<path d="M96 308 H416 V408 H96 Z" fill="' + BLUE + '"/>'
        '<path d="M140 356 H300" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'
        '<path d="M216 160 H360" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'
        '<circle cx="372" cy="358" r="22" fill="#4cd28a"/>'),
    # an open hand, a coloured fingertip for each grown-up you feel safe with: the rights teacher
    "rights-teacher": tile(NAVY,
        '<path d="M372 352 L424 286" stroke="#fff" stroke-width="52" stroke-linecap="round"/>'
        + "".join(f'<rect x="{x}" y="{y}" width="50" height="{300 - y}" rx="25" fill="#fff"/>'
                  for x, y in ((146, 196), (202, 140), (258, 124), (314, 150)))
        + '<rect x="146" y="250" width="234" height="178" rx="76" fill="#fff"/>'
        + "".join(f'<circle cx="{cx}" cy="{cy}" r="17" fill="{col}"/>'
                  for cx, cy, col in ((171, 222, "#b07cf0"), (227, 166, "#4cd28a"), (283, 150, "#ef5b5b"),
                                      (339, 176, "#f5c518"), (424, 286, BLUE)))),
    # a grown-up and a child hand in hand, a small heart above: the body teacher
    # (the body, boundaries and families – plain figures, as in a school book)
    "body-teacher": tile(NAVY,
        '<circle cx="190" cy="140" r="46" fill="#fff"/>'
        '<path d="M122 420 Q122 214 190 214 Q258 214 258 420 Z" fill="' + BLUE + '"/>'
        '<circle cx="342" cy="230" r="34" fill="#fff"/>'
        '<path d="M294 420 Q294 284 342 284 Q390 284 390 420 Z" fill="#4cd28a"/>'
        '<path d="M244 318 Q272 336 304 330" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/>'
        '<path d="M342 124 C322 104 300 122 316 140 L342 164 L368 140 C384 122 362 104 342 124 Z" fill="#ef5b5b"/>'),
    # two circles that overlap, the overlap white: the religion teacher – religions and
    # worldviews side by side, what is in common and what is different (no religion's own sign)
    "religion-teacher": tile(NAVY,
        '<circle cx="196" cy="256" r="136" fill="' + BLUE + '"/>'
        '<circle cx="316" cy="256" r="136" fill="#4cd28a"/>'
        '<clipPath id="religion-left"><circle cx="196" cy="256" r="136"/></clipPath>'
        '<circle cx="316" cy="256" r="136" fill="#fff" clip-path="url(#religion-left)"/>'),
    # a white back tooth, a toothbrush beside it and a sparkle: the tooth teacher
    # (the same tooth as on the brushing buddy's screen)
    "tooth-teacher": tile(NAVY,
        '<path transform="translate(212 262) scale(2.35)" d="M-52,-10 Q-54,-46 -30,-50 Q-16,-36 0,-48 '
        'Q16,-36 30,-50 Q54,-46 52,-10 L40,28 Q34,70 18,74 L8,34 L-8,34 L-18,74 Q-34,70 -40,28 Z" fill="#fff"/>'
        '<g transform="rotate(28 390 300)">'
        '<rect x="374" y="230" width="32" height="200" rx="16" fill="' + BLUE + '"/>'
        '<rect x="366" y="120" width="48" height="104" rx="14" fill="#fff"/>'
        + "".join(f'<rect x="{x}" y="132" width="9" height="80" rx="4" fill="#4cd28a"/>' for x in (348, 360, 372))
        + '</g>'
        + star(120, 130, 44).replace('fill="#fff"', 'fill="#f5c518"')),
    # a plaster with soap bubbles around it: the health teacher – hygiene, the hand
    # washing buddy, and illness and medicine
    "health-teacher": tile(NAVY,
        '<g transform="rotate(-35 256 290)"><rect x="96" y="232" width="320" height="116" rx="58" fill="#fff"/><rect x="200" y="244" width="112" height="92" rx="18" fill="#1E2735"/><circle cx="232" cy="272" r="13" fill="#b07cf0"/><circle cx="280" cy="272" r="13" fill="#4cd28a"/><circle cx="232" cy="308" r="13" fill="#ef5b5b"/><circle cx="280" cy="308" r="13" fill="#f5c518"/></g><circle cx="372" cy="128" r="44" fill="none" stroke="#22a7f0" stroke-width="16"/><circle cx="430" cy="196" r="22" fill="none" stroke="#22a7f0" stroke-width="12"/><circle cx="318" cy="70" r="16" fill="none" stroke="#fff" stroke-width="10"/>'),
    # a flask with blue liquid and bubbles, and a yellow lightning bolt: the science teacher
    # (experiments at home, and electricity – Ohm's law was its first topic)
    "science-teacher": tile(NAVY,
        '<path d="M150 300 L118 382 Q108 416 142 416 H318 Q352 416 342 382 L310 300 Z" fill="' + BLUE + '"/>'
        '<path d="M196 96 H264 M206 96 V214 L118 382 Q108 416 142 416 H318 Q352 416 342 382 L254 214 V96" '
        'fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"/>'
        '<circle cx="204" cy="356" r="20" fill="#4cd28a"/><circle cx="262" cy="330" r="14" fill="#f5c518"/>'
        '<circle cx="236" cy="384" r="11" fill="#fff"/>'
        '<path d="M386 96 L332 212 H376 L344 320 L432 180 H384 L418 96 Z" fill="#f5c518"/>'),
    # a blue planet with a white ring, a yellow crescent moon and a star: the space
    # teacher – the sky where you are tonight, the planets and the universe
    "space-teacher": tile(NAVY,
        '<g transform="rotate(-20 232 290)">'
        '<ellipse cx="232" cy="290" rx="196" ry="56" fill="none" stroke="#fff" stroke-width="22"/>'
        '<circle cx="232" cy="290" r="112" fill="' + BLUE + '"/>'
        '<path d="M36 290 A196 56 0 0 0 428 290" fill="none" stroke="#fff" stroke-width="22"/></g>'
        '<circle cx="384" cy="116" r="54" fill="#f5c518"/><circle cx="408" cy="96" r="48" fill="' + NAVY + '"/>'
        '<circle cx="200" cy="262" r="18" fill="#4cd28a"/>'
        + star(104, 112, 34) + star(420, 410, 22)),
}


# ---- example family ----
# The example skills Emkay Dev and Blocks start from: Emkay Dev's blue tile, a
# dashed frame ("make it yours") and one white symbol. Meant to be replaced.

def example(*parts):
    return tile(BLUE, '<rect x="40" y="40" width="432" height="432" rx="64" fill="none" stroke="#fff" '
                'stroke-opacity="0.55" stroke-width="10" stroke-dasharray="28 22"/>', *parts)


def word(text, size=150, y=None):
    y = y if y is not None else 256 + size * 0.36
    return (f'<text x="256" y="{y:.0f}" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" '
            f'font-size="{size}" fill="#fff" text-anchor="middle">{text}</text>')


BUBBLE = ('M146 120 H366 Q406 120 406 160 V300 Q406 340 366 340 H236 L168 400 V340 H146 '
          'Q106 340 106 300 V160 Q106 120 146 120 Z')

EXAMPLES = {
    "hello-example": example(word("Hi", 190)),
    "answers-example": example(f'<path d="{BUBBLE}" {W}/>', word("A", 140, 284)),
    "own-answers-example": example(f'<path d="{BUBBLE}" {W}/>', word("!", 150, 288)),
    "nice-to-meet-you-example": example(
        f'<g {W}><path d="M98 132 H262 Q290 132 290 160 V246 Q290 274 262 274 H156 L120 306 V274 H98 Q70 274 70 246 V160 Q70 132 98 132 Z"/>'
        '<path d="M250 314 H414 Q442 314 442 342 V392 Q442 420 414 420 H250 Q222 420 222 392 V342 Q222 314 250 314 Z"/></g>',
        '<g fill="#fff"><circle cx="134" cy="203" r="13"/><circle cx="180" cy="203" r="13"/><circle cx="226" cy="203" r="13"/></g>'),
    "did-you-mean-example": example(f'<path d="{BUBBLE}" {W}/>', word("?", 150, 288)),
    "quiz-example": example(word("?", 260)),
    "number-quiz-example": example(word("1+2", 140)),
    "guess-the-number-example": example(word("7?", 180)),
    "counter-example": example(word("123", 150)),
    "dice-example": example(
        f'<rect x="126" y="126" width="260" height="260" rx="44" {W}/>',
        '<g fill="#fff">' + "".join(f'<circle cx="{x}" cy="{y}" r="22"/>'
                                     for x, y in ((186, 186), (256, 256), (326, 326), (326, 186), (186, 326))) + '</g>'),
    "egg-timer-example": example(
        f'<g {W}><path d="M156 96 H356 M156 416 H356 M176 96 C176 200 336 200 336 256 C336 312 176 312 176 416 '
        'M336 96 C336 200 176 200 176 256 C176 312 336 312 336 416"/></g>',
        '<path d="M206 392 Q256 340 306 392 Z" fill="#fff"/>'),
    "faces-example": example(
        f'<g {W}><circle cx="256" cy="256" r="160"/><path d="M190 300 q66 56 132 0"/></g>',
        '<g fill="#fff"><circle cx="200" cy="216" r="22"/><circle cx="312" cy="216" r="22"/></g>'),
    "pictures-example": example(
        f'<g {W}><rect x="86" y="116" width="340" height="280" rx="30"/><path d="M110 362 L210 248 L282 326 L330 280 L404 362"/></g>',
        '<circle cx="330" cy="190" r="30" fill="#fff"/>'),
    "good-morning-example": example(
        f'<g {W}><path d="M76 360 H436 M156 360 A100 100 0 0 1 356 360 M256 150 V196 M126 214 L158 246 M386 214 L354 246"/></g>'),
    "bedtime-stories-example": example(
        '<path d="M300 96 A168 168 0 1 0 420 316 A132 132 0 1 1 300 96 Z" fill="#fff"/>',
        star(404, 150, 30), star(352, 226, 18)),
    "christmas-countdown-example": example(
        f'<g {W}><path d="M256 80 L360 230 H310 L400 370 H112 L202 230 H152 Z"/><path d="M256 370 V430"/></g>'),
    "hints-example": example(
        f'<g {W}><path d="M196 330 C196 290 138 266 138 200 A118 118 0 0 1 374 200 C374 266 316 290 316 330 Z"/>'
        '<path d="M206 380 H306 M222 428 H290"/></g>'),
    "house-example": example(
        f'<g {W}><path d="M76 250 L256 96 L436 250"/><path d="M120 214 V420 H392 V214"/><path d="M220 420 V320 H292 V420"/></g>'),
    "home-example": example(
        f'<g {W}><path d="M76 250 L256 96 L436 250"/><path d="M120 214 V420 H392 V214"/></g>',
        '<rect x="200" y="262" width="112" height="100" rx="10" fill="#fff"/>',
        f'<g {W}><path d="M256 236 V196 M196 252 L172 228 M316 252 L340 228"/></g>'),
    "music-example": example(
        f'<g {W}><path d="M200 370 V140 L392 100 V330"/><circle cx="160" cy="370" r="44"/><circle cx="352" cy="330" r="44"/></g>'),
    "radio-example": example(
        f'<g {W}><rect x="80" y="180" width="352" height="232" rx="34"/><path d="M150 180 L330 96"/>'
        '<circle cx="186" cy="296" r="56"/><path d="M290 256 H372 M290 300 H372 M290 344 H372"/></g>'),
    "own-radio-example": example(
        f'<g {W}><rect x="80" y="180" width="352" height="232" rx="34"/><path d="M150 180 L330 96"/>'
        '<path d="M290 256 H372 M290 300 H372 M290 344 H372"/></g>',
        '<path d="M186 352 C130 312 136 256 168 256 C180 256 186 266 186 274 C186 266 192 256 204 256 '
        'C236 256 242 312 186 352 Z" fill="#fff"/>'),
    "water-break-example": example(
        f'<path d="M256 84 C256 84 140 230 140 306 A116 116 0 0 0 372 306 C372 230 256 84 256 84 Z" {W}/>',
        '<path d="M206 316 a50 50 0 0 0 50 50" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round"/>'),
    "air-quality-example": example(
        f'<g {W}><path d="M80 196 H316 A56 56 0 1 0 260 140 M80 270 H396 A56 56 0 1 1 340 326 M80 344 H236"/></g>'),
    "common-reading-example": example(open_book(132, 400, 30)),
    "quiet-hours-example": example(
        '<path d="M262 96 A160 160 0 1 0 420 300 A126 126 0 1 1 262 96 Z" fill="#fff"/>',
        word("z", 110, 214).replace('x="256"', 'x="392"'), word("z", 76, 132).replace('x="256"', 'x="440"')),
    # a compass needle: the adventure made of blocks (the elves' workshop)
    "adventure-example": example(
        '<circle cx="256" cy="256" r="150" fill="none" stroke="#fff" stroke-width="22"/>',
        '<path d="M256 136 L286 256 L256 376 L226 256 Z" fill="#fff"/>', '<circle cx="256" cy="256" r="16" fill="#22a7f0"/>'),
    # a cloak on its hook: Cloak of Darkness made of blocks
    "cloak-of-darkness-example": example(
        f'<path d="M216 112 H296 M256 112 V136" {W}/>',
        '<path d="M256 142 C230 142 216 158 216 170 L150 400 Q256 428 362 400 L296 170 C296 158 282 142 256 142 Z" fill="#fff"/>'),
}
ICONS.update(EXAMPLES)


def render(src, dst):
    """SVG -> 512 px PNG with whatever is installed (rsvg-convert, else ImageMagick)."""
    if shutil.which("rsvg-convert"):
        cmd = ["rsvg-convert", "-w", "512", "-h", "512", str(src), "-o", str(dst)]
    else:
        cmd = ["magick", "-background", "none", "-density", "300", str(src), "-resize", "512x512", str(dst)]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "icons"
    out.mkdir(exist_ok=True)
    for name, text in ICONS.items():
        (out / f"{name}.svg").write_text(text)
        render(out / f"{name}.svg", out / f"{name}.png")
        print(name)
