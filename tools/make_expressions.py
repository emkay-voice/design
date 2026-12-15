#!/usr/bin/env python3
"""Draw the emkay face in every expression, as one sheet.

    python tools/make_expressions.py

writes faces/emkay-expressions.svg and .png. Each face should read without
its name: look at it and know what it is. The faces are drawn as Emkay's icon
is: grey rings with a white arc, white strokes, Emkay's blue for small extras.
A face that a client doesn't have falls back to one it does (the names under
the tiles). Crazy and evil are Jaxie's ideas, drawn in Emkay's style.
Needs cairosvg for the PNG.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

WHITE = "#ffffff"
DIM = "#555555"
ACC = "#22a7f0"
SW = 11.7     # icon: 30/512*200
R = 21.9      # icon: 56/512*200
LX, RX, EY = 64.8, 135.2, 82
MX, MY = 100, 137.5
MS = 11.7     # icon mouth stroke


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def eye(cx, cy, r=R, sw=SW, open_=1.0, s=1.0, rot=0, dx=0, dy=0):
    """visage lens eye: grey ring + white top-half arc, squashed like visage does."""
    return (
        f'<g transform="translate({f(cx+dx)} {f(cy+dy)}) scale({f(s)} {f(s*open_)})">'
        f'<circle r="{r}" fill="none" stroke="{DIM}" stroke-width="{sw}"/>'
        f'<path d="M{-r} 0A{r} {r} 0 0 1 {r} 0" fill="none" stroke="{WHITE}" stroke-width="{sw}" '
        f'stroke-linecap="round" transform="rotate({rot})"/></g>'
    )


def line(d, color=WHITE, sw=SW):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def happy_eye(cx, cy):          # closed, smiling ^
    return line(f"M{cx-22} {cy+8}Q{cx} {cy-26} {cx+22} {cy+8}")


def closed_eye(cx, cy):         # blink: flat lid
    return line(f"M{cx-24} {cy+2}L{cx+24} {cy+2}")


def sleepy_eye(cx, cy):         # closed, drooping u
    return line(f"M{cx-22} {cy}Q{cx} {cy+18} {cx+22} {cy}")


def chevron(cx, cy, left=True):  # > <
    if left:
        return line(f"M{cx-14} {cy-15}L{cx+12} {cy}L{cx-14} {cy+15}")
    return line(f"M{cx+14} {cy-15}L{cx-12} {cy}L{cx+14} {cy+15}")


def spiral(cx, cy):
    pts = []
    for i in range(0, 60):
        t = i / 59 * 1.9 * 2 * math.pi
        rr = 2 + 22 * i / 59
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return line(d, sw=8)


# mouths --------------------------------------------------------------
def smile(w=54.7, depth=39, y=MY, x=MX):
    return line(f"M{x-w/2} {y}Q{x} {y+depth} {x+w/2} {y}", sw=MS)


def frown(w=34, depth=18, y=MY + 8):
    return line(f"M{MX-w/2} {y}Q{MX} {y-depth} {MX+w/2} {y}", sw=MS)


def flat(w=30, tilt=0, y=MY + 4, x=MX):
    return line(f"M{x-w/2} {y+tilt}L{x+w/2} {y-tilt}", sw=MS)


def omouth(r=9, y=MY + 6, color=WHITE):
    return f'<circle cx="{MX}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="{MS-1}"/>'


def ellipse_mouth(rx=10, ry=15, y=MY + 8):
    return f'<ellipse cx="{MX}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="{WHITE}" stroke-width="{MS-1}"/>'


def open_smile(w=46, depth=36, y=MY - 4):
    return line(f"M{MX-w/2} {y}Q{MX} {y+depth} {MX+w/2} {y}Z", sw=MS - 1)


def wavy(w=40, y=MY + 6, amp=4):
    n = 4
    d = f"M{MX-w/2} {y}"
    seg = w / n
    for i in range(n):
        x0 = MX - w / 2 + i * seg
        d += f"Q{f(x0+seg/2)} {y + (amp if i % 2 else -amp)} {f(x0+seg)} {y}"
    return line(d, sw=MS - 2)


def zigzag(w=40, y=MY + 6):
    pts = [(MX - w / 2 + i * w / 5, y + (5 if i % 2 else -5)) for i in range(6)]
    return line("M" + " L".join(f"{f(x)} {f(yy)}" for x, yy in pts), sw=MS - 2)


def bars():
    out = []
    hs = [10, 18, 26, 18, 26, 14, 8]
    for i, h in enumerate(hs):
        x = MX - 27 + i * 9
        out.append(f'<rect x="{x-2.5}" y="{MY+4-h/2}" width="5" height="{h}" rx="2.5" fill="{ACC}"/>')
    return "".join(out)


def dots(y=MY + 6, color=ACC):
    return "".join(f'<circle cx="{MX-14+i*14}" cy="{y}" r="4.5" fill="{color}"/>' for i in range(3))


# accent props --------------------------------------------------------
def zz():
    return (f'<text x="166" y="46" font-family="DejaVu Sans, Arial, sans-serif" font-weight="700" font-size="22" fill="{ACC}">z</text>'
            f'<text x="180" y="30" font-family="DejaVu Sans, Arial, sans-serif" font-weight="700" font-size="15" fill="{ACC}">z</text>')


def note(x=150, y=150):
    return (f'<path d="M{x} {y}V{y-32}l16 6" fill="none" stroke="{ACC}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<ellipse cx="{x-6}" cy="{y}" rx="7" ry="5.5" fill="{ACC}"/>')


def drop(x=178, y=52):
    return f'<path d="M{x} {y-14}Q{x+9} {y} {x+7} {y+4}A7.5 7.5 0 0 1 {x-7} {y+4}Q{x-9} {y} {x} {y-14}Z" fill="{ACC}"/>'


def progress():
    return (f'<rect x="76" y="166" width="48" height="6" rx="3" fill="#24303d"/>'
            f'<rect x="76" y="166" width="30" height="6" rx="3" fill="{ACC}"/>')


def heart(x=178, y=44):
    return f'<path d="M{x} {y+10}C{x-14} {y} {x-10} {y-10} {x} {y-3}C{x+10} {y-10} {x+14} {y} {x} {y+10}Z" fill="{ACC}"/>'


# faces ---------------------------------------------------------------
E = lambda **k: eye(LX, EY, **k) + eye(RX, EY, **k)

FACES = {
    # from visage today
    "neutral": E() + smile(),
    "blink": closed_eye(LX, EY) + closed_eye(RX, EY) + smile(),
    "surprised": E(s=1.14) + omouth(8, MY + 8),
    "sleepy": eye(LX, EY + 8, open_=0.4) + eye(RX, EY + 8, open_=0.4) + flat(22, 0, MY + 6) + zz(),
    "listening": E(s=1.06) + bars(),
    # a wide, open mouth: talking, not the small round "o" of surprised
    "speaking": E() + ellipse_mouth(24, 13, MY + 6),
    # GUI-1 proposal
    "happy": E() + smile(64, 54, MY - 6),
    "sad": eye(LX, EY + 8, rot=-22, open_=0.82) + eye(RX, EY + 8, rot=22, open_=0.82) + frown(30, 16),
    "look-left": E(dx=-10, rot=-22) + smile(46, 30, x=MX - 8),
    "look-right": E(dx=10, rot=22) + smile(46, 30, x=MX + 8),
    "look-up": E(dy=-10) + smile(44, 28),
    "look-down": E(dy=10, open_=0.85) + smile(44, 28, MY + 6),
    "skeptical": eye(LX, EY, open_=0.45) + eye(RX, EY - 2, s=1.06) + flat(32, 4),
    "pondering": E(dx=-8, dy=-8, rot=-30) + flat(18, 0, MY + 6, MX + 12),
    "thinking": E(dy=-8, open_=0.7) + flat(24, 0, MY + 4) + f'<circle cx="174" cy="40" r="5" fill="{ACC}"/><circle cx="185" cy="26" r="3.5" fill="{ACC}"/>',
    "waiting": E() + flat(26, 0, MY + 2) + dots(MY + 28),
    "working": E(dy=6, open_=0.6) + flat(26, 0, MY + 2) + progress(),
    "eye-roll": E(dy=-12, rot=-35, open_=0.9) + flat(28, 3, MY + 4),
    "cross-eyed": eye(LX + 6, EY, rot=40) + eye(RX - 6, EY, rot=-40) + wavy(),
    "wink": eye(LX, EY) + happy_eye(RX, EY + 6) + smile(56, 44, MY - 2),
    # Emkay extensions
    "proud": happy_eye(LX, EY + 6) + happy_eye(RX, EY + 6) + open_smile(),
    "almost": E(dx=6, rot=18) + wavy(32, MY + 4, 3),
    "laughing": chevron(LX, EY + 2, True) + chevron(RX, EY + 2, False) + open_smile(52, 42, MY - 6),
    "yawning": sleepy_eye(LX, EY + 2) + sleepy_eye(RX, EY + 2) + ellipse_mouth(11, 18, MY + 10),
    "singing": happy_eye(LX, EY + 6) + happy_eye(RX, EY + 6) + omouth(9, MY + 6) + note(),
    "panting": eye(LX, EY + 4, open_=0.55) + eye(RX, EY + 4, open_=0.55) + ellipse_mouth(14, 10, MY + 6) + drop(),
    "dizzy": spiral(LX, EY) + spiral(RX, EY) + wavy(40, MY + 8, 5),
    "shy": E(dy=10, dx=-4, open_=0.8, s=0.94) + wavy(20, MY + 10, 2),
    "confused": eye(LX, EY, s=0.86) + eye(RX, EY - 3, s=1.12) + zigzag(),
    "loving": E() + smile(56, 44, MY - 2) + heart(),
}



# Jaxie's moods for stories and games: crazy and evil, in Emkay's style ---
RED = "#ff4b4b"


def pupil_eye(cx, cy, r, color=WHITE, pupil=3.6):
    """A lens eye that stares: the ring, its arc, and a pupil."""
    return (eye(cx, cy, r=r) + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{pupil}" fill="{color}"/>')


def grin(w=104, depth=44, y=MY - 10, teeth=3, x=MX, tilt=0, jagged=False):
    """A wide grin, open: a straight top, a deep curve below, and teeth."""
    x0, x1 = x - w / 2, x + w / 2
    y0, y1 = y + tilt, y - tilt
    out = line(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}Q{f(x)} {f(y + depth * 2)} {f(x0)} {f(y0)}Z", sw=MS - 1)
    if jagged:
        n = 6
        pts = []
        for i in range(n + 1):
            px = x0 + 14 + i * (w - 28) / n
            top = y0 + (y1 - y0) * (px - x0) / w
            t = (px - x) / (w / 2)
            room = depth * (1 - t * t)
            pts.append((px, top + (room * 0.7 if i % 2 else 0)))
        out += line("M" + " L".join(f"{f(a)} {f(b)}" for a, b in pts), sw=MS - 4)
    else:
        for i in range(1, teeth + 1):
            px = x0 + i * w / (teeth + 1)
            top = y0 + (y1 - y0) * (px - x0) / w
            t = (px - x) / (w / 2)
            bottom = y + depth * (1 - t * t)
            out += line(f"M{f(px)} {f(top)}L{f(px)} {f(bottom - 4)}", sw=MS - 4)
    return out


def red_eye(cx, cy):
    """An evil eye: the ring with a red arc on top, and a red slit."""
    return (f'<g transform="translate({f(cx)} {f(cy)})"><circle r="{R}" fill="none" stroke="{DIM}" stroke-width="{SW}"/>'
            f'<path d="M{-R} 0A{R} {R} 0 0 1 {R} 0" fill="none" stroke="{RED}" stroke-width="{SW}" stroke-linecap="round"/>'
            f'<path d="M0 -9L0 9" stroke="{RED}" stroke-width="6" stroke-linecap="round"/></g>')


FACES["crazy"] = (pupil_eye(LX + 2, EY + 6, 15) + pupil_eye(RX - 2, EY - 4, 25)
                  + grin(96, 30, MY - 2, teeth=3, tilt=5))
FACES["evil"] = red_eye(LX, EY - 4) + red_eye(RX, EY - 4) + grin(96, 30, MY - 2, jagged=True)


GROUPS = [
    ("Today", None, [
        ("neutral", "rest", None), ("blink", "blink", None), ("surprised", "surprised", None),
        ("sleepy", "sleepy", None), ("listening", "listening", None), ("speaking", "speaking", None),
    ]),
    ("From the GUI-1 proposal (OpenVoiceOS/architecture #302, #303)", None, [
        ("happy", "happy", None), ("sad", "sad", None), ("look-left", "look-left", None),
        ("look-right", "look-right", None), ("look-up", "look-up", None), ("look-down", "look-down", None),
        ("skeptical", "skeptical", None), ("pondering", "pondering", None), ("thinking", "thinking", None),
        ("waiting", "waiting", None), ("working", "working", None), ("eye-roll", "eye-roll", None),
        ("cross-eyed", "cross-eyed", None), ("wink", "wink", None),
    ]),
    ("Emkay extensions (proposal), each with a fallback", None, [
        ("proud", "proud", "happy"), ("almost", "almost", "thinking"), ("laughing", "laughing", "happy"),
        ("yawning", "yawning", "sleepy"), ("singing", "singing", "happy"), ("panting", "panting", "working"),
        ("dizzy", "dizzy", "cross-eyed"), ("shy", "shy", "look-down"), ("confused", "confused", "skeptical"),
        ("loving", "loving", "happy"),
    ]),
    ("For stories and games (Jaxie's ideas)", None, [
        ("crazy", "crazy", "dizzy"), ("evil", "evil", "skeptical"),
    ]),
]

FONT = "DejaVu Sans, Arial, sans-serif"
TILE, GAP, PAD, COLS = 170, 16, 48, 7


def sheet():
    out, y = [], 0
    y = 82
    out.append(f'<text x="{PAD}" y="{y}" font-family="{FONT}" font-size="34" font-weight="bold" fill="#fff">emkay – expressions</text>')
    y += 36
    out.append(f'<text x="{PAD}" y="{y}" font-family="{FONT}" font-size="18" fill="#c7d0dc">The emkay face (the Emkay app icon) in every expression. '
               "Each should read without its name.</text>")
    y += 28
    for title, _, items in GROUPS:
        y += 36
        out.append(f'<text x="{PAD}" y="{y}" font-family="{FONT}" font-size="22" font-weight="bold" fill="#fff">{title}</text>')
        y += 16
        for i, (key, name, fallback) in enumerate(items):
            col, row = i % COLS, i // COLS
            tx, ty = PAD + col * (TILE + GAP), y + row * (TILE + 58 + GAP)
            out.append(f'<rect x="{tx}" y="{ty}" width="{TILE}" height="{TILE + 58}" rx="16" fill="#141b24" stroke="#2c3846"/>')
            out.append(f'<svg x="{tx + 12}" y="{ty + 12}" width="{TILE - 24}" height="{TILE - 24}" viewBox="0 0 200 200">'
                       f'<rect width="200" height="200" rx="37.5" fill="#000"/>{FACES[key]}</svg>')
            out.append(f'<text x="{tx + TILE / 2}" y="{ty + TILE + 8}" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="bold" fill="#fff">{name}</text>')
            if fallback:
                out.append(f'<text x="{tx + TILE / 2}" y="{ty + TILE + 32}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#9fb0c3">falls back to {fallback}</text>')
        rows = (len(items) + COLS - 1) // COLS
        y += rows * (TILE + 58 + GAP) + 8
    w = PAD * 2 + COLS * TILE + (COLS - 1) * GAP
    h = y + 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="#05070a"/>' + "".join(out) + "</svg>")


def main():
    svg = sheet()
    (ROOT / "faces" / "emkay-expressions.svg").write_text(svg, encoding="utf-8")
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(ROOT / "faces" / "emkay-expressions.png"))
    print("faces/emkay-expressions.svg and .png")


if __name__ == "__main__":
    main()
