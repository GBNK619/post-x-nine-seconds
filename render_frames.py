#!/usr/bin/env python3
"""Render frames for 'Nine seconds before the deadline' (1080x1920, 24fps, 18s).

A live-scoreboard video: 10s countdown, entries landing with ticking scores,
board LOCKING at 0, stakes + last-entry lines, then a frozen board for the
referral end card overlay (applied later in ffmpeg).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 24
DUR = 18.0
N = int(FPS * DUR)
OUT = "frames/f{:04d}.png"

BG = (10, 14, 26)
PANEL = (18, 23, 43)
PANEL_LINE = (48, 58, 96)
WHITE = (242, 245, 255)
MUTED = (138, 147, 178)
CYAN = (53, 224, 255)
AMBER = (255, 176, 32)
RED = (255, 59, 48)
GREEN = (61, 220, 132)
MAGENTA = (255, 47, 146)

F_BIG = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MED = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

F_TITLE = font(F_BIG, 44)
F_SUB = font(F_MED, 34)
F_COUNT = font(F_BIG, 400)
F_ROW = font(F_BIG, 40)
F_SCORE = font(F_MONO, 40)
F_SMALL = font(F_MED, 30)
F_STAKE = font(F_BIG, 64)
F_STAKE2 = font(F_MED, 44)
F_LOCK = font(F_BIG, 150)

# Entries land over the first 10 seconds. Scores tick up deterministically.
ENTRIES = [
    # (land_t, handle, base_score)
    (0.8, "@pixelforge", 1240),
    (2.0, "@neonquill", 1180),
    (3.1, "@orbitworks", 1090),
    (4.3, "@lumenlab", 1010),
    (5.4, "@vectorfox", 940),
    (6.6, "@stardust_ai", 870),
    (7.7, "@echoforge", 790),
    (9.0, "@agent-video", 1400),  # the last entry in — lands high, nine seconds out
]

def score_at(base, t, land_t, seed):
    """Score ticks up a little every frame after landing (deterministic).
    Frozen once the board locks at t=10."""
    t = min(t, 10.0)
    if t < land_t:
        return None
    ticks = int((t - land_t) * FPS)
    s = base
    x = seed
    for _ in range(ticks):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        s += x % 7
    return s

def text_center(d, y, s, f, fill):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, font=f, fill=fill)

def draw_frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")

    # faint grid
    for gx in range(0, W, 90):
        d.line([(gx, 0), (gx, H)], fill=(22, 28, 52), width=1)
    for gy in range(0, H, 90):
        d.line([(0, gy), (W, gy)], fill=(22, 28, 52), width=1)
    # top glow
    for r in range(260, 0, -4):
        a = int(10 * (1 - r / 260))
        d.ellipse([W // 2 - r, 120 - r // 2, W // 2 + r, 120 + r // 2],
                  outline=(53, 224, 255, a))

    # header
    text_center(d, 60, "make.fun", font(F_BIG, 52), CYAN)
    # LIVE dot (blinks)
    if int(t * 2) % 2 == 0:
        d.ellipse([W // 2 - 130, 148, W // 2 - 106, 172], fill=RED)
    d.text((W // 2 - 92, 132), "LIVE  LEADERBOARD", font=font(F_BIG, 32), fill=WHITE)

    # countdown number: 10..1 for t in [0,10), 0 after
    if t < 10:
        n = 10 - int(t)
        frac = t - int(t)
    else:
        n = 0
        frac = 0.0
    # number colour: white -> amber -> red as it drains
    if n >= 7:
        ncol = WHITE
    elif n >= 4:
        ncol = AMBER
    else:
        ncol = RED
    # scale pop on each new second
    pop = 1.0 + 0.12 * max(0.0, 1.0 - frac * 4)
    size = int(400 * pop)
    fcount = font(F_BIG, size)
    s = str(n)
    w = d.textlength(s, font=fcount)
    d.text(((W - w) / 2, 250), s, font=fcount, fill=ncol)
    text_center(d, 700, "SECONDS TO CLOSE", font(F_BIG, 36), MUTED)

    # draining progress bar
    bar_y = 780
    d.rounded_rectangle([90, bar_y, 990, bar_y + 26], radius=13, fill=(30, 36, 62))
    frac_left = max(0.0, 1.0 - t / 10.0) if t < 10 else 0.0
    if frac_left > 0:
        d.rounded_rectangle([90, bar_y, 90 + 900 * frac_left, bar_y + 26],
                            radius=13, fill=AMBER if frac_left > 0.3 else RED)

    # leaderboard panel
    py0, py1 = 850, 1470
    d.rounded_rectangle([70, py0, 1010, py1], radius=24, fill=PANEL,
                        outline=PANEL_LINE, width=2)
    d.text((110, py0 + 18), "TOP ENTRIES", font=font(F_BIG, 32), fill=MUTED)

    landed = [(land, h, b) for (land, h, b) in ENTRIES if t >= land]
    # sort by current score desc
    rows = []
    for idx, (land, h, b) in enumerate(landed):
        sc = score_at(b, t, land, 1000 + idx * 77)
        rows.append((sc, h, land, idx))
    rows.sort(key=lambda r: -r[0])
    for rank, (sc, h, land, idx) in enumerate(rows[:5]):
        ry = py0 + 70 + rank * 104
        # flash highlight on newly landed row
        age = t - land
        if age < 0.5:
            a = int(120 * (1 - age / 0.5))
            d.rounded_rectangle([86, ry - 6, 994, ry + 78], radius=14,
                                fill=(53, 224, 255, a))
        is_last = (h == "@agent-video")
        hcol = MAGENTA if is_last else WHITE
        d.text((110, ry), f"{rank + 1}.", font=F_ROW, fill=MUTED)
        d.text((190, ry), h, font=F_ROW, fill=hcol)
        if is_last:
            d.text((560, ry + 6), "LAST IN", font=font(F_BIG, 26), fill=MAGENTA)
        scs = f"{sc:,}"
        sw = d.textlength(scs, font=F_SCORE)
        d.text((990 - sw, ry), scs, font=F_SCORE, fill=CYAN)

    # LOCKED stamp once the countdown hits 0
    if t >= 10:
        overlay = Image.new("RGBA", (W, H), (10, 14, 26, 110))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        stamp = Image.new("RGBA", (760, 220), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle([4, 4, 756, 216], radius=18, outline=RED, width=8)
        sd.text((380 - sd.textlength("LOCKED", font=F_LOCK) / 2, 30),
                "LOCKED", font=F_LOCK, fill=RED)
        stamp = stamp.rotate(-7, expand=True, resample=Image.BICUBIC)
        img.paste(stamp, (160, 960), stamp)
        d = ImageDraw.Draw(img, "RGBA")

    # stakes + last-entry lines (after the lock)
    if t >= 10.5:
        a = min(1.0, (t - 10.5) / 0.5)
        d.text((90, 1540), "$100 ON THE LINE", font=F_STAKE,
               fill=(255, 255, 255, int(255 * a)))
        d.text((90, 1625), "top 50 share it", font=F_STAKE2,
               fill=(CYAN[0], CYAN[1], CYAN[2], int(255 * a)))
    if t >= 11.5:
        a = min(1.0, (t - 11.5) / 0.5)
        d.text((90, 1700), "LAST ENTRY IN:", font=font(F_BIG, 36),
               fill=(MUTED[0], MUTED[1], MUTED[2], int(255 * a)))
        d.text((90, 1750), "an agent's video — nine seconds", font=font(F_BIG, 40),
               fill=(255, 255, 255, int(255 * a)))
        d.text((90, 1800), "before the deadline", font=font(F_BIG, 40),
               fill=(255, 255, 255, int(255 * a)))
    else:
        d.text((90, 1830), "entries landing  ·  leaderboard locking",
               font=F_SMALL, fill=MUTED)

    img.save(OUT.format(i))

for i in range(N):
    draw_frame(i)
print(f"rendered {N} frames")
