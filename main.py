#!/usr/bin/env python3
"""News Image 29 November 2026 - one-day newspaper front page.

Draws a 1024x1024 front page summing up the world's news of Sunday
29 November 2026, using only the Python standard library. Text is
rendered from fontdata.bin, a bitmap font packed at build time from
the system DejaVu fonts. The program needs no network and writes a
byte-identical PNG on every run.

Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import sys
import zlib

# --- bootstrap: make the script's own folder importable even under
# `python3 -P -s`, which drops the script directory from sys.path. ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (168, 35, 42)
NAVY = (29, 78, 121)
GREY = (107, 98, 87)
LIGHT = (214, 205, 188)
GREEN = (46, 110, 72)


# ---------------------------------------------------------------- font
class Font:
    def __init__(self, data, px, bold):
        self.px = px
        self.bold = bold
        self.glyphs = {}
        magic = data[0:4]
        assert magic == b"F29A", "bad font magic"
        (n_sizes,) = struct.unpack_from(">H", data, 4)
        pos = 6
        self._recs = None
        for _ in range(n_sizes):
            spx, sbold, ng = struct.unpack_from(">HBH", data, pos)
            pos += 5
            recs = []
            for _ in range(ng):
                w, h, yoff, adv, off, ln = struct.unpack_from(">BBbBIH", data, pos)
                pos += 10
                recs.append((w, h, yoff, adv, off, ln))
            if spx == px and bool(sbold) == bold:
                self._recs = recs
        assert self._recs is not None, "font size not found"
        # blob starts after the whole directory
        blob_start = pos
        for i, (w, h, yoff, adv, off, ln) in enumerate(self._recs):
            bits = data[blob_start + off: blob_start + off + ln]
            self.glyphs[32 + i] = (w, h, yoff, adv, bits)

    def width(self, text):
        return sum(self.glyphs[ord(c)][3] for c in text if 32 <= ord(c) < 127)

    def draw(self, cv, x, y_baseline, text, color):
        cx = x
        for c in text:
            o = ord(c)
            if not (32 <= o < 127):
                continue
            w, h, yoff, adv, bits = self.glyphs[o]
            if w and h:
                top = y_baseline - yoff
                bit = 0
                for row in range(h):
                    for col in range(w):
                        byte = bits[bit >> 3]
                        if byte & (0x80 >> (bit & 7)):
                            cv.set(cx + col, top + row, color)
                        bit += 1
            cx += adv
        return cx


def load_fonts():
    with open(os.path.join(SCRIPT_DIR, "fontdata.bin"), "rb") as f:
        data = f.read()
    return {
        "mast": Font(data, 58, True),
        "head": Font(data, 40, True),
        "card": Font(data, 26, True),
        "deck": Font(data, 20, False),
        "body": Font(data, 18, False),
        "small": Font(data, 16, False),
        "kick": Font(data, 14, True),
        "foot": Font(data, 13, False),
    }


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            i = (yy * self.w + x) * 3
            self.px[i:i + w * 3] = bytes(color) * w

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)


def wrap(font, text, maxw):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if font.width(trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(cv, font, x, y, text, maxw, color, leading=None):
    if leading is None:
        leading = font.px + 6
    yy = y
    for line in wrap(font, text, maxw):
        font.draw(cv, x, yy, line, color)
        yy += leading
    return yy


# ---------------------------------------------------------------- page
def draw_page(cv, F):
    M = 30                      # side margin
    CW = W - 2 * M              # 964 content width

    # ---- masthead
    title = "THE WORLD IN ONE PAGE"
    tw = F["mast"].width(title)
    F["mast"].draw(cv, (W - tw) // 2, 78, title, INK)
    cv.hline(M, 92, CW, INK, 3)
    dateline = "SUNDAY, 29 NOVEMBER 2026  -  THE DAY IN ONE IMAGE"
    dw = F["deck"].width(dateline)
    F["deck"].draw(cv, (W - dw) // 2, 120, dateline, RED)
    cv.hline(M, 132, CW, INK, 1)

    # ---- lead story
    y = 156
    F["kick"].draw(cv, M, y, "LEAD STORY  -  SPAIN DECIDES", RED)
    y += 12
    y = para(cv, F["head"], M, y + 36, "SPAIN VOTES IN SNAP ELECTION AS RIGHT EYES RETURN TO POWER",
             CW, INK, leading=42)
    y += 4
    y = para(cv, F["deck"], M, y + 18,
             "38.6 million Spaniards choose all 350 Congress seats today. Final polls "
             "put the conservative People's Party on about 31.5%, ahead of PM Pedro "
             "Sanchez's Socialists on 29%, with far-right Vox near 18% - enough, the "
             "polls say, for a PP-Vox majority.",
             CW, INK, leading=24)
    y += 8
    # poll bars
    polls = [("PP", 31.5, NAVY), ("PSOE", 29.0, RED),
             ("VOX", 18.0, GREEN), ("OTHERS", 21.5, GREY)]
    bar_x = M + 78
    bar_w = 640
    for label, pct, col in polls:
        F["body"].draw(cv, M, y + 16, label, INK)
        cv.rect(bar_x, y, int(bar_w * pct / 35.0), 15, col)
        F["body"].draw(cv, bar_x + int(bar_w * pct / 35.0) + 10, y + 16,
                       "%.1f%%" % pct, INK)
        y += 21
    y += 4
    cv.hline(M, y, CW, INK, 2)

    # ---- six story cards, 2 columns x 3 rows
    y0 = y + 16
    card_w = (CW - 28) // 2
    card_h = 132
    cards = [
        ("MYANMAR", RED,
         "Junta jets kill about 60 in three days",
         "Airstrikes hit a wedding in Moe Bye (21 dead, five of them children) "
         "and a school in Magway (29 dead)."),
        ("EARTHQUAKES", NAVY,
         "Two shores shake, no major damage",
         "A 5.0 quake off Manhattan Beach rattles LA, its biggest since 2014; "
         "a 6.7 strikes deep under Kamchatka."),
        ("UKRAINE", NAVY,
         "Kyiv's war reaches far from home",
         "Zelensky: the sea-drone strike that sank a Russian corvette off "
         "Libya was done without EU coordination."),
        ("ISRAEL", RED,
         "Netanyahu offers rival the top job",
         "The PM is reported ready to let ex-army chief Gadi Eisenkot serve "
         "first as premier in a rotation deal."),
        ("BRITAIN", NAVY,
         "Hackers hit the pensions department",
         "The Department for Work and Pensions confirms a cyberattack "
         "caused an outage; payments continued."),
        ("WORLD IN BRIEF", GREY,
         "Envoy barred, oil bid fails, more",
         "Costa Rica holds UN rapporteur Albanese two nights at the airport; "
         "Argentina loses its Falklands oil bid."),
    ]
    for idx, (kick, col, head, body) in enumerate(cards):
        cx = M + (idx % 2) * (card_w + 28)
        cy = y0 + (idx // 2) * (card_h + 10)
        cv.vline(cx, cy + 4, card_h - 8, col, 4)
        tx = cx + 14
        F["kick"].draw(cv, tx, cy + 13, kick, col)
        hy = para(cv, F["card"], tx, cy + 34, head, card_w - 14, INK, leading=27)
        para(cv, F["small"], tx, hy + 12, body, card_w - 14, INK, leading=19)
    y = y0 + 3 * card_h + 2 * 10
    cv.hline(M, y, CW, INK, 2)

    # ---- also today
    y += 14
    F["kick"].draw(cv, M, y, "ALSO TODAY", RED)
    y += 4
    also = [
        "Davis Cup final: Italy v Spain in Bologna, 3pm CET - a rematch of last year's final.",
        "Chess: Gukesh and Sindarov draw Game 4, 2-2; Macy's 100th parade steps off a day late.",
    ]
    for item in also:
        y = para(cv, F["body"], M, y + 16, item, CW, INK, leading=20)
    y += 4
    cv.hline(M, y, CW, INK, 1)

    # ---- footer
    y += 4
    foot = ("Facts checked against AP, Reuters, BBC, NYT and USGS reporting of "
            "29 November 2026. Drawn by program; no photographs.")
    fw = F["foot"].width(foot)
    F["foot"].draw(cv, (W - fw) // 2, y + 11, foot, GREY)


# ---------------------------------------------------------------- png
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    F = load_fonts()
    cv = Canvas(W, H, PAPER)
    draw_page(cv, F)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    write_png(cv, path)
    print("wrote", path)


if __name__ == "__main__":
    main()
