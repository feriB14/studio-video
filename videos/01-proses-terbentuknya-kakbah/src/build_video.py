#!/usr/bin/env python3
"""
Build video "Proses Terbentuknya Ka'bah"
- 720x1280 (9:16), 30fps, 55s, 5 scenes
- Visual: vector/abstract via PIL
- Audio: simple ambient drone generated with ffmpeg (no external assets)
- Output: proses-terbentuknya-kakbah.mp4
"""
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------- config ----------
W, H = 720, 1280
FPS = 30
OUT_NAME = "proses-terbentuknya-kakbah.mp4"
BASE = Path(__file__).resolve().parent.parent
OUT_PATH = BASE / OUT_NAME
TMP = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "build_kakbah"
FRAMES = TMP / "frames"
AUDIO = TMP / "audio"

# fonts
FONT_AR = "/system/fonts/NotoNaskhArabic-Regular.ttf"
FONT_BOLD = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
FONT_REG = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf"
FONT_SERIF = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSerif.ttf"
FONT_SERIF_B = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"

# palette
BG_TOP = (18, 38, 32)
BG_BOT = (10, 20, 18)
SAND = (226, 200, 150)
SAND2 = (196, 164, 110)
GOLD = (232, 200, 120)
GOLD2 = (255, 225, 150)
WHITE = (245, 245, 240)
CREAM = (245, 235, 215)
DARK = (25, 25, 25)
GREEN = (45, 90, 70)
STONE = (120, 120, 115)
STONE2 = (90, 90, 86)
ACCENT = (180, 140, 80)
BLACK = (0, 0, 0)
RED_BROWN = (130, 70, 60)


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(t):
    return max(0.0, min(1.0, t))


def ease_out(t):
    t = clamp01(t)
    return 1 - (1 - t) * (1 - t)


def ease_in_out(t):
    t = clamp01(t)
    if t < 0.5:
        return 2 * t * t
    return 1 - pow(-2 * t + 2, 2) / 2


def draw_vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(lerp(top[i], bot[i], t)) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)


def draw_text_center(draw, y, text, fnt, fill, stroke_width=0, stroke_fill=None):
    bbox = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke_width)
    w = bbox[2] - bbox[0]
    x = (W - w) // 2 - bbox[0]
    draw.text((x, y), text, font=fnt, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return w


def draw_text_center_wrap(draw, y, text, fnt, fill, max_width, line_gap=10, align="center"):
    # simple wrap by words
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=fnt)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    heights = []
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=fnt)
        heights.append(bb[3] - bb[1])
    total_h = sum(heights) + line_gap * (len(lines) - 1)
    yy = y
    for i, line in enumerate(lines):
        bb = draw.textbbox((0, 0), line, font=fnt)
        lw = bb[2] - bb[0]
        x = (W - lw) // 2 - bb[0]
        draw.text((x, yy), line, font=fnt, fill=fill)
        yy += heights[i] + line_gap
    return total_h


def alpha_composite_over(base, overlay):
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def draw_star(draw, cx, cy, r, fill):
    # 8-point star
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def draw_kaaba(draw, cx, cy, size, angle=0, color=DARK, outline=GOLD, kiswah_detail=True):
    # simple isometric-ish cube to represent Kaaba (abstract)
    s = size
    # front face
    front = [
        (cx - s, cy - s * 0.3),
        (cx + s, cy - s * 0.3),
        (cx + s, cy + s * 1.1),
        (cx - s, cy + s * 1.1),
    ]
    # top face
    top = [
        (cx - s, cy - s * 0.3),
        (cx, cy - s * 0.9),
        (cx + s * 2 * 0.5, cy - s * 0.3 - s * 0.6 + s * 0.3),
        (cx + s, cy - s * 0.3),
    ]
    # better top
    top = [
        (cx - s, cy - s * 0.3),
        (cx, cy - s * 0.85),
        (cx + s, cy - s * 0.3),
    ]
    # right side
    right = [
        (cx + s, cy - s * 0.3),
        (cx + s + s * 0.55, cy - s * 0.65),
        (cx + s + s * 0.55, cy + s * 0.75),
        (cx + s, cy + s * 1.1),
    ]
    # fix top as proper
    top = [
        (cx - s, cy - s * 0.3),
        (cx - s + s * 0.55, cy - s * 0.65),
        (cx + s + s * 0.55, cy - s * 0.65),
        (cx + s, cy - s * 0.3),
    ]
    draw.polygon(right, fill=(35, 35, 35), outline=outline)
    draw.polygon(top, fill=(55, 55, 55), outline=outline)
    draw.polygon(front, fill=color, outline=outline)
    # kiswah gold band
    if kiswah_detail:
        band_y = cy - s * 0.05
        band_h = max(4, int(s * 0.18))
        draw.rectangle([cx - s + 4, band_y, cx + s - 4, band_y + band_h], fill=(60, 50, 25))
        # gold line detail
        draw.line([(cx - s + 8, band_y + band_h // 2), (cx + s - 8, band_y + band_h // 2)], fill=GOLD, width=2)
        # door
        door_w = s * 0.28
        door_h = s * 0.55
        door_x = cx + s * 0.25
        door_y = cy + s * 1.1 - door_h
        draw.rectangle([door_x, door_y, door_x + door_w, cy + s * 1.1 - 4], outline=GOLD, width=2)
        draw.arc([door_x, door_y - door_w / 2, door_x + door_w, door_y + door_w / 2], 180, 0, fill=GOLD, width=2)
    # outline reinforce
    draw.polygon(front, outline=outline, width=2)
    draw.polygon(top, outline=outline, width=2)
    draw.polygon(right, outline=outline, width=2)
    return front, top, right


def draw_kaaba_flat(draw, cx, cy, size, color=DARK, outline=GOLD):
    # simple 2D front view for early scenes
    s = size
    rect = [cx - s, cy - s, cx + s, cy + s]
    draw.rectangle(rect, fill=color, outline=outline, width=3)
    # gold band
    band_y = cy - s * 0.35
    band_h = max(5, int(s * 0.2))
    draw.rectangle([cx - s + 4, band_y, cx + s - 4, band_y + band_h], fill=(55, 45, 20))
    draw.line([(cx - s + 10, band_y + band_h // 2), (cx + s - 10, band_y + band_h // 2)], fill=GOLD, width=2)
    # door
    dw, dh = s * 0.32, s * 0.6
    dx = cx + s * 0.2
    dy = cy + s - dh
    draw.rectangle([dx, dy, dx + dw, cy + s - 4], outline=GOLD, width=2)
    return rect


def draw_glow_circle(img, cx, cy, r, color, alpha_max=90):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    steps = 20
    for i in range(steps, 0, -1):
        t = i / steps
        rr = int(r * t)
        a = int(alpha_max * (1 - t) * (1 - t))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(color[0], color[1], color[2], a))
    return alpha_composite_over(img, overlay)


def draw_particles(draw, seed, count, y_min, y_max, rmin, rmax, color, alpha=255):
    # deterministic pseudo particles
    rnd = seed * 9301 + 49297
    for i in range(count):
        rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
        x = rnd % W
        rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
        y = y_min + (rnd % max(1, (y_max - y_min)))
        rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
        r = rmin + (rnd % max(1, (rmax - rmin + 1)))
        c = color if len(color) == 3 else color
        draw.ellipse([x - r, y - r, x + r, y + r], fill=c)


def draw_silhouette_crowd(draw, cx, cy, radius, count, color=(70, 90, 80)):
    # abstract pilgrims as small circles around Kaaba
    for i in range(count):
        ang = (i / count) * math.pi * 2
        # ring with some variation
        ring = radius + (i % 5) * 14
        x = cx + math.cos(ang) * ring
        y = cy + math.sin(ang) * ring * 0.55
        r = 6 + (i % 3) * 2
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def draw_timeline(draw, y, labels, active_idx, progress_in_scene):
    # horizontal timeline
    margin = 70
    x0, x1 = margin, W - margin
    draw.line([(x0, y), (x1, y)], fill=(120, 120, 110), width=3)
    n = len(labels)
    for i, lab in enumerate(labels):
        t = i / (n - 1) if n > 1 else 0.5
        x = int(lerp(x0, x1, t))
        # node
        active = i <= active_idx
        r = 10 if i == active_idx else 7
        col = GOLD if active else (120, 120, 110)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=CREAM)
        # label
        f = font(FONT_REG, 20 if i != active_idx else 22)
        bb = draw.textbbox((0, 0), lab, font=f)
        lw = bb[2] - bb[0]
        # stagger labels up/down
        ly = y + (28 if i % 2 == 0 else -52)
        draw.text((x - lw // 2, ly), lab, font=f, fill=GOLD if active else (180, 180, 170))


def draw_progress_bar(draw, scene_idx, scene_count, scene_progress):
    # bottom progress segments
    margin = 60
    total_w = W - margin * 2
    seg_w = total_w / scene_count
    y = H - 70
    for i in range(scene_count):
        x0 = margin + i * seg_w + 4
        x1 = margin + (i + 1) * seg_w - 4
        draw.rounded_rectangle([x0, y, x1, y + 10], radius=5, fill=(70, 80, 75))
        if i < scene_idx:
            draw.rounded_rectangle([x0, y, x1, y + 10], radius=5, fill=GOLD)
        elif i == scene_idx:
            fill_w = x0 + (x1 - x0) * clamp01(scene_progress)
            draw.rounded_rectangle([x0, y, fill_w, y + 10], radius=5, fill=GOLD)


# ---------- scene renderers ----------

def render_scene1(t, duration):
    # 0-8s: Siluet Masjidil Haram from above, Kaaba in center, abstract pilgrims, title
    img = Image.new("RGB", (W, H), BG_BOT)
    draw_vgrad(img, (14, 45, 38), (8, 20, 18))
    d = ImageDraw.Draw(img)

    # subtle radial ground
    img = draw_glow_circle(img, W // 2, 620, 340, (60, 120, 90), alpha_max=70)
    d = ImageDraw.Draw(img)

    # mosque courtyard rings (aerial abstract)
    cx, cy = W // 2, 620
    for i, rad in enumerate([300, 250, 200, 150]):
        col = (50 + i * 10, 80 + i * 8, 65 + i * 6)
        d.ellipse([cx - rad, cy - int(rad * 0.55), cx + rad, cy + int(rad * 0.55)], outline=col, width=2)
    # courtyard fill
    d.ellipse([cx - 320, cy - 180, cx + 320, cy + 180], fill=(35, 60, 50), outline=(80, 120, 95), width=2)

    # abstract pilgrims (dots) appear gradually
    p = clamp01(t / 3.0)
    count = int(120 * p)
    draw_silhouette_crowd(d, cx, cy, 110, count, color=(90, 130, 105))
    draw_silhouette_crowd(d, cx, cy, 160, int(count * 0.7), color=(70, 105, 85))

    # Kaaba at center
    ksize = 52
    # zoom-in effect
    zoom = 1.0 + 0.06 * ease_out(t / duration)
    ksize = int(ksize * zoom)
    draw_kaaba(d, cx, cy - 10, ksize, color=(20, 20, 20), outline=GOLD)

    # small light glow around Kaaba
    img = draw_glow_circle(img, cx, cy - 10, int(120 * zoom), GOLD, alpha_max=45)
    d = ImageDraw.Draw(img)

    # Title fade in
    title_alpha = ease_out((t - 0.8) / 1.2)
    if title_alpha > 0:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        # Arabic calligraphy
        ar_font = font(FONT_AR, 78)
        ar_text = "الكعبة"
        bb = od.textbbox((0, 0), ar_text, font=ar_font)
        aw = bb[2] - bb[0]
        a = int(255 * title_alpha)
        od.text(((W - aw) // 2 - bb[0], 140), ar_text, font=ar_font, fill=(255, 230, 150, a))
        # main title
        tf = font(FONT_SERIF_B, 52)
        title = "Proses Terbentuknya"
        title2 = "Ka'bah"
        bb1 = od.textbbox((0, 0), title, font=tf)
        bb2 = od.textbbox((0, 0), title2, font=tf)
        od.text(((W - (bb1[2] - bb1[0])) // 2 - bb1[0], 260), title, font=tf, fill=(245, 240, 225, a))
        tf2 = font(FONT_SERIF_B, 60)
        bb2 = od.textbbox((0, 0), title2, font=tf2)
        od.text(((W - (bb2[2] - bb2[0])) // 2 - bb2[0], 325), title2, font=tf2, fill=(255, 225, 140, a))
        # decorative line
        lw = int(260 * title_alpha)
        od.line([(W // 2 - lw // 2, 410), (W // 2 + lw // 2, 410)], fill=(232, 200, 120, a), width=3)
        # subtitle
        sf = font(FONT_REG, 26)
        sub = "Rumah Allah di tengah Makkah"
        bb = od.textbbox((0, 0), sub, font=sf)
        od.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 430), sub, font=sf, fill=(220, 215, 200, int(220 * title_alpha)))
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    # VO text bottom (kinetic)
    vo = "Bagaimana Ka'bah dibangun?"
    vo_alpha = ease_out((t - 4.0) / 1.0)
    if vo_alpha > 0:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        vf = font(FONT_REG, 30)
        # pill bg
        bb = od.textbbox((0, 0), vo, font=vf)
        vw = bb[2] - bb[0]
        pad = 28
        bx0 = (W - vw) // 2 - pad
        bx1 = (W + vw) // 2 + pad
        a = int(210 * vo_alpha)
        od.rounded_rectangle([bx0, 1010, bx1, 1075], radius=18, fill=(0, 0, 0, int(120 * vo_alpha)))
        od.text(((W - vw) // 2 - bb[0], 1025), vo, font=vf, fill=(245, 240, 225, a))
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    draw_progress_bar(d, 0, 5, t / duration)

    # fade in from black at start
    if t < 0.8:
        alpha = int(255 * (1 - t / 0.8))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, alpha))
        img = alpha_composite_over(img, overlay)

    return img


def render_scene2(t, duration):
    # 8-21s (13s): Ibrahim & Ismail build Kaaba, stones placed, Hajar Aswad
    img = Image.new("RGB", (W, H), BG_BOT)
    draw_vgrad(img, (30, 52, 40), (12, 24, 20))
    d = ImageDraw.Draw(img)

    # desert/ground
    d.rectangle([0, 820, W, H], fill=(60, 52, 40))
    d.polygon([(0, 820), (W, 820), (W, 760), (0, 790)], fill=(75, 65, 48))
    # sun glow
    img = draw_glow_circle(img, 560, 260, 180, (255, 210, 120), alpha_max=60)
    d = ImageDraw.Draw(img)
    d.ellipse([520, 220, 600, 300], fill=(255, 230, 160))

    # header
    hf = font(FONT_SERIF_B, 44)
    draw_text_center(d, 90, "Pembangunan Pertama", hf, CREAM)
    sf = font(FONT_BOLD, 34)
    draw_text_center(d, 155, "Nabi Ibrahim & Nabi Ismail a.s.", sf, GOLD)
    # decorative
    d.line([(W // 2 - 180, 210), (W // 2 + 180, 210)], fill=GOLD, width=2)

    # stones building up animation
    base_y = 760
    stone_w, stone_h = 80, 42
    rows = 4
    cols = 5
    total_stones = rows * cols
    stones_visible = int(ease_out(clamp01(t / 7.0)) * total_stones)
    # foundation platform
    d.rectangle([W // 2 - 230, base_y + 5, W // 2 + 230, base_y + 35], fill=(90, 80, 65), outline=(120, 105, 85))

    for i in range(stones_visible):
        row = i // cols
        col = i % cols
        # offset every other row
        ox = (stone_w // 2) if (row % 2 == 1) else 0
        x = W // 2 - (cols * stone_w) // 2 + col * stone_w + ox
        y = base_y - row * stone_h
        # drop animation for the last few stones
        drop = 0
        if i >= stones_visible - 2 and t < 8.5:
            local = clamp01((t - (i / total_stones) * 7.0) / 0.4)
            drop = int((1 - ease_out(local)) * -60)
        color = (150 + (i % 3) * 15, 140 + (i % 2) * 10, 120)
        d.rectangle([x + 2, y + drop, x + stone_w - 2, y + stone_h - 3 + drop], fill=color, outline=(100, 90, 75))
        # small crack line
        d.line([(x + 15, y + stone_h // 2 + drop), (x + 40, y + stone_h // 2 - 3 + drop)], fill=(120, 110, 95), width=1)

    # Kaaba silhouette emerging on top once enough stones
    if stones_visible > 10:
        k_alpha = clamp01((stones_visible - 10) / 10)
        ksize = 70
        # outline ghost to solid
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        a = int(200 * k_alpha)
        # simple kaaba shape above stones
        kcx, kcy = W // 2, base_y - rows * stone_h - 75
        od.rectangle([kcx - ksize, kcy - ksize, kcx + ksize, kcy + ksize], fill=(25, 25, 25, a), outline=(232, 200, 120, a), width=3)
        # band
        od.rectangle([kcx - ksize + 4, kcy - ksize * 0.35, kcx + ksize - 4, kcy - ksize * 0.15], fill=(60, 50, 25, a))
        od.line([(kcx - ksize + 10, kcy - ksize * 0.25), (kcx + ksize - 10, kcy - ksize * 0.25)], fill=(232, 200, 120, a), width=2)
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    # Hajar Aswad placement (corner stone) - appears later
    if t > 7.5:
        ha = ease_out((t - 7.5) / 1.2)
        hx = W // 2 + 160
        hy = base_y - 80
        # target corner marker
        d.ellipse([hx - 18, hy - 18, hx + 18, hy + 18], outline=GOLD, width=2)
        # moving stone
        sx = lerp(W // 2 + 260, hx, ha)
        sy = lerp(300, hy, ease_out(ha))
        # abstract hand/silhouette holding stone (no human figure - just a geometric holder)
        d.rectangle([sx + 20, sy - 12, sx + 70, sy + 12], fill=(110, 95, 75), outline=(140, 125, 100))
        d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(60, 50, 45), outline=(180, 140, 90), width=3)
        # label
        if ha > 0.8:
            lf = font(FONT_REG, 22)
            label = "Hajar Aswad"
            bb = d.textbbox((0, 0), label, font=lf)
            d.text((hx - (bb[2] - bb[0]) // 2, hy - 55), label, font=lf, fill=GOLD)

    # timeline
    draw_timeline(d, 980, ["Ibrahim a.s.", "Pembangunan", "Hajar Aswad"], 1 if t < 7.5 else 2, t / duration)

    # VO text
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    vf = font(FONT_REG, 24)
    vo_lines = ["Nabi Ibrahim & Ismail a.s. mendirikan Ka'bah", "atas perintah Allah."]
    yy = 1085
    for line in vo_lines:
        bb = od.textbbox((0, 0), line, font=vf)
        lw = bb[2] - bb[0]
        od.text(((W - lw) // 2, yy), line, font=vf, fill=(240, 235, 220, 230))
        yy += 34
    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    draw_progress_bar(d, 1, 5, t / duration)
    return img


def render_scene3(t, duration):
    # 21-35s (14s): Quraysh renovation, Hijr Aswad placement with cloth
    img = Image.new("RGB", (W, H), BG_BOT)
    draw_vgrad(img, (45, 35, 28), (18, 16, 14))
    d = ImageDraw.Draw(img)

    # warm glow
    img = draw_glow_circle(img, W // 2, 500, 260, (200, 140, 80), alpha_max=50)
    d = ImageDraw.Draw(img)

    # header
    hf = font(FONT_SERIF_B, 42)
    draw_text_center(d, 90, "Renovasi Quraisy", hf, CREAM)
    sf = font(FONT_REG, 28)
    draw_text_center(d, 150, "dan Pemasangan Hijr Aswad", sf, GOLD)
    d.line([(W // 2 - 200, 200), (W // 2 + 200, 200)], fill=GOLD, width=2)

    # left side: Kaaba shape being "renovated" (bricks rearranged)
    kcx, kcy = W // 2, 470
    ksize = 110
    # show Kaaba base
    draw_kaaba_flat(d, kcx, kcy, ksize, color=(28, 28, 28), outline=GOLD)

    # renovation animation: scaffolding/extra stones appearing
    p = ease_out(clamp01(t / 4.0))
    # scaffolding lines
    if p > 0.1:
        sc_alpha = int(180 * min(1, p * 2))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        # simple scaffold
        for sx in [kcx - ksize - 30, kcx + ksize + 30]:
            od.line([(sx, kcy - ksize - 40), (sx, kcy + ksize + 20)], fill=(180, 150, 100, sc_alpha), width=4)
        for sy_off in [-ksize - 20, -ksize // 2, 0, ksize // 2]:
            od.line([(kcx - ksize - 40, kcy + sy_off), (kcx + ksize + 40, kcy + sy_off)], fill=(180, 150, 100, sc_alpha), width=2)
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    # falling/placing stones (renovation effect)
    for i in range(6):
        st = (t * 1.5 + i * 0.7) % 3.0
        if st < 1.0:
            yy = lerp(280, 470 - ksize + 20 + (i % 3) * 30, ease_in_out(st))
            xx = kcx - ksize + 30 + (i * 37) % (ksize * 2 - 60)
            alpha = int(200 * (1 - abs(st - 0.5) * 2))
            overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(overlay)
            od.rectangle([xx, yy, xx + 40, yy + 20], fill=(140, 130, 115, alpha), outline=(100, 90, 75, alpha))
            img = alpha_composite_over(img, overlay)
            d = ImageDraw.Draw(img)

    # Cloth scene (Hijr Aswad placement) - bottom half
    # shows cloth held by 4 corners (abstract hands/markers) lifting stone
    cloth_y = 860
    cloth_progress = ease_in_out(clamp01((t - 5.0) / 4.0))
    # cloth
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cloth_w = 220
    cloth_h = 50
    lift = int(40 * cloth_progress)
    # cloth shape (trapezoid sagging)
    cpts = [
        (W // 2 - cloth_w, cloth_y - lift),
        (W // 2 + cloth_w, cloth_y - lift),
        (W // 2 + cloth_w - 30, cloth_y + cloth_h - lift + 20),
        (W // 2, cloth_y + cloth_h - lift + 35),
        (W // 2 - cloth_w + 30, cloth_y + cloth_h - lift + 20),
    ]
    od.polygon(cpts, fill=(180, 170, 140, 200), outline=(230, 220, 180, 230))
    # cloth corner markers (abstract "hands" = small circles)
    corners = [cpts[0], cpts[1], cpts[2], cpts[4]]
    for i, (px, py) in enumerate(corners):
        od.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(210, 190, 150, 230), outline=(255, 230, 160, 255))
        # small line up (arm abstract)
        od.line([(px, py - 14), (px + (-20 if i % 2 == 0 else 20), py - 60)], fill=(180, 160, 130, 180), width=5)
    # Hajar Aswad stone on cloth
    stone_cx = W // 2
    stone_cy = cloth_y - lift + 10
    od.ellipse([stone_cx - 22, stone_cy - 22, stone_cx + 22, stone_cy + 22], fill=(50, 40, 40, 240), outline=(180, 140, 90, 255), width=3)
    # sparkle
    if t > 7:
        sp = abs(math.sin(t * 3))
        od.ellipse([stone_cx - 6, stone_cy - 6, stone_cx + 6, stone_cy + 6], fill=(255, 230, 180, int(150 * sp)))
    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    # labels
    lf = font(FONT_REG, 22)
    draw_text_center(d, 780, "Hijr Aswad diletakkan di atas kain", lf, (230, 220, 190))
    draw_text_center(d, 810, "diangkat bersama para pemuka Quraisy", lf, (200, 190, 165))

    # small note
    nf = font(FONT_REG, 20)
    draw_text_center(d, 980, "Nabi Muhammad SAW memberi solusi damai", nf, GOLD)

    # VO text bottom
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    vf = font(FONT_REG, 23)
    vo_lines = ["Kaum Quraisy merenovasi Ka'bah.", "Hijr Aswad diangkat bersama di atas kain," , "agar tidak ada pertengkaran."]
    yy = 1060
    for line in vo_lines:
        bb = od.textbbox((0, 0), line, font=vf)
        lw = bb[2] - bb[0]
        od.text(((W - lw) // 2, yy), line, font=vf, fill=(240, 235, 220, 225))
        yy += 30
    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    draw_progress_bar(d, 2, 5, t / duration)
    return img


def render_scene4(t, duration):
    # 35-47s (12s): timeline of renovations through Islamic eras to modern day
    img = Image.new("RGB", (W, H), BG_BOT)
    draw_vgrad(img, (20, 45, 50), (8, 20, 24))
    d = ImageDraw.Draw(img)

    # header
    hf = font(FONT_SERIF_B, 40)
    draw_text_center(d, 90, "Dijaga Sepanjang Sejarah", hf, CREAM)
    sf = font(FONT_REG, 28)
    draw_text_center(d, 145, "Direnovasi dari masa ke masa", sf, GOLD)
    d.line([(W // 2 - 200, 195), (W // 2 + 200, 195)], fill=GOLD, width=2)

    # central Kaaba
    kcx, kcy = W // 2, 480
    img = draw_glow_circle(img, kcx, kcy, 200, (80, 160, 130), alpha_max=50)
    d = ImageDraw.Draw(img)
    draw_kaaba(d, kcx, kcy, 85, color=(20, 20, 20), outline=GOLD)

    # expanding rings / map-like circles around Kaaba
    for i in range(4):
        rad = 150 + i * 55
        alpha = 80 - i * 15
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.ellipse([kcx - rad, kcy - int(rad * 0.55), kcx + rad, kcy + int(rad * 0.55)], outline=(100, 160, 140, alpha), width=2)
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    # era cards appearing one by one
    eras = [
        ("Masa Sahabat", "Perluasan area"),
        ("Bani Umayyah", "Renovasi struktur"),
        ("Abbasiyah", "Perawatan berkala"),
        ("Kesultanan Utsmani", "Perbaikan besar"),
        ("Arab Saudi", "Perluasan masjid"),
    ]
    card_w = 560
    card_h = 58
    start_y = 700
    visible = int(ease_out(clamp01(t / 8.0)) * len(eras)) + 1
    visible = min(len(eras), visible)
    # also show progressively by time
    visible = min(len(eras), int(clamp01(t / (duration - 1)) * len(eras)) + 1)

    for i in range(visible):
        name, desc = eras[i]
        yy = start_y + i * (card_h + 12)
        # highlight current
        is_last = (i == visible - 1)
        bg = (40, 75, 65) if is_last else (30, 55, 48)
        border = GOLD if is_last else (90, 120, 105)
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        x0 = (W - card_w) // 2
        od.rounded_rectangle([x0, yy, x0 + card_w, yy + card_h], radius=10, fill=(*bg, 220), outline=(*border, 255))
        # dot
        od.ellipse([x0 + 18, yy + card_h // 2 - 7, x0 + 32, yy + card_h // 2 + 7], fill=(*GOLD, 255))
        # text
        nf = font(FONT_BOLD, 24)
        df = font(FONT_REG, 20)
        od.text((x0 + 48, yy + 8), name, font=nf, fill=(245, 240, 225, 255))
        # desc right aligned
        bb = od.textbbox((0, 0), desc, font=df)
        dw = bb[2] - bb[0]
        od.text((x0 + card_w - dw - 18, yy + 18), desc, font=df, fill=(200, 210, 200, 230))
        img = alpha_composite_over(img, overlay)
        d = ImageDraw.Draw(img)

    # VO text bottom
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    vf = font(FONT_REG, 24)
    vo_lines = ["Ka'bah dijaga dan direnovasi", "oleh umat Islam hingga kini."]
    yy = 1105
    for line in vo_lines:
        bb = od.textbbox((0, 0), line, font=vf)
        lw = bb[2] - bb[0]
        od.text(((W - lw) // 2, yy), line, font=vf, fill=(240, 235, 220, 230))
        yy += 34
    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    draw_progress_bar(d, 3, 5, t / duration)
    return img


def render_scene5(t, duration):
    # 47-55s (8s): final Kaaba, glow, CTA
    img = Image.new("RGB", (W, H), BG_BOT)
    draw_vgrad(img, (12, 40, 35), (5, 15, 12))
    d = ImageDraw.Draw(img)

    # big glow
    pulse = 1.0 + 0.04 * math.sin(t * 2.0)
    img = draw_glow_circle(img, W // 2, 560, int(280 * pulse), (255, 220, 130), alpha_max=85)
    img = draw_glow_circle(img, W // 2, 560, int(160 * pulse), (255, 235, 170), alpha_max=60)
    d = ImageDraw.Draw(img)

    # rays
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = W // 2, 560
    for i in range(12):
        ang = math.radians(i * 30 + t * 8)
        r1, r2 = 150, 340
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang) * 0.7
        x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang) * 0.7
        od.line([(x1, y1), (x2, y2)], fill=(255, 230, 150, 35), width=3)
    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    # Kaaba hero
    draw_kaaba(d, W // 2, 570, 100, color=(18, 18, 18), outline=GOLD)

    # "Subhanallah" + CTA
    a = ease_out(clamp01((t - 0.5) / 1.0))
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    alpha = int(255 * a)

    # arabic bismillah-like decorative text (generic praise)
    ar_font = font(FONT_AR, 64)
    ar = "سبحان الله"
    bb = od.textbbox((0, 0), ar, font=ar_font)
    od.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 140), ar, font=ar_font, fill=(255, 230, 150, alpha))

    tf = font(FONT_SERIF_B, 48)
    msg = "Subhanallah"
    bb = od.textbbox((0, 0), msg, font=tf)
    od.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 240), msg, font=tf, fill=(245, 240, 225, alpha))

    # CTA box
    cta_y = 940
    box_a = int(220 * a)
    od.rounded_rectangle([80, cta_y, W - 80, cta_y + 150], radius=20, fill=(30, 60, 50, box_a), outline=(232, 200, 120, alpha))
    cf = font(FONT_BOLD, 34)
    cta1 = "Simpan & Bagikan"
    bb = od.textbbox((0, 0), cta1, font=cf)
    od.text(((W - (bb[2] - bb[0])) // 2 - bb[0], cta_y + 25), cta1, font=cf, fill=(255, 230, 150, alpha))
    cf2 = font(FONT_REG, 26)
    cta2 = "agar manfaatnya menyebar"
    bb = od.textbbox((0, 0), cta2, font=cf2)
    od.text(((W - (bb[2] - bb[0])) // 2 - bb[0], cta_y + 80), cta2, font=cf2, fill=(235, 230, 215, alpha))

    img = alpha_composite_over(img, overlay)
    d = ImageDraw.Draw(img)

    # footer small
    ff = font(FONT_REG, 20)
    draw_text_center(d, 1135, "Konten sejarah Islam edukatif", ff, (180, 190, 180))

    draw_progress_bar(d, 4, 5, t / duration)

    # fade out at end
    if t > duration - 1.0:
        alpha = int(255 * clamp01((t - (duration - 1.0)) / 1.0))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, alpha))
        img = alpha_composite_over(img, overlay)

    return img


SCENES = [
    (8.0, render_scene1),
    (13.0, render_scene2),
    (14.0, render_scene3),
    (12.0, render_scene4),
    (8.0, render_scene5),
]


def build_audio(path, duration_s):
    """Generate a simple ambient nasheed-like bed (drone + gentle pulse) using ffmpeg."""
    # Two soft sine drones (A2-ish 110Hz and E3 165Hz) + low volume noise shimmer, with fade in/out.
    # No external assets, fully generated.
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=110:sample_rate=44100:duration={duration_s}",
        "-f", "lavfi", "-i", f"sine=frequency=165:sample_rate=44100:duration={duration_s}",
        "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=44100:duration={duration_s}",
        "-f", "lavfi", "-i", f"anoisesrc=color=brown:sample_rate=44100:amplitude=0.02:duration={duration_s}",
        "-filter_complex",
        (
            "[0:a]volume=0.18,alimiter=limit=0.3[a0];"
            "[1:a]volume=0.10,alimiter=limit=0.3[a1];"
            "[2:a]volume=0.05,alimiter=limit=0.2[a2];"
            "[3:a]lowpass=f=600,highpass=f=80,volume=0.15[a3];"
            "[a0][a1][a2][a3]amix=inputs=4:normalize=0,"
            "afade=t=in:st=0:d=2,afade=t=out:st={fade_out}:d=2,"
            "alimiter=limit=0.5[aout]"
        ).format(fade_out=max(0, duration_s - 2)),
        "-map", "[aout]",
        "-c:a", "aac", "-b:a", "128k",
        str(path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def main():
    FRAMES.mkdir(parents=True, exist_ok=True)
    AUDIO.mkdir(parents=True, exist_ok=True)

    total = sum(d for d, _ in SCENES)
    total_frames = int(total * FPS)
    print(f"Total duration: {total}s, frames: {total_frames}, size: {W}x{H}@{FPS}")

    frame_idx = 0
    for si, (dur, renderer) in enumerate(SCENES):
        nframes = int(dur * FPS)
        print(f"Rendering scene {si+1}/{len(SCENES)} ({dur}s, {nframes} frames)...")
        for i in range(nframes):
            t = i / FPS
            out = FRAMES / f"frame_{frame_idx:05d}.png"
            if not out.exists():
                img = renderer(t, dur)
                img.save(out)
            frame_idx += 1
    print(f"Rendered {frame_idx} frames.")

    # guard: ensure every expected frame exists (no gaps from concurrent runs)
    expected = total_frames
    present = sorted(p.name for p in FRAMES.glob('frame_*.png'))
    if len(present) != expected:
        raise RuntimeError(f'Frame count mismatch: found {len(present)}, expected {expected}. Aborting instead of encoding a partial video.')
    print(f'Frame guard passed: {len(present)} frames.')

    # build audio
    audio_path = AUDIO / "bed.m4a"
    print("Generating ambient audio...")
    try:
        build_audio(audio_path, total)
        has_audio = True
        print("Audio generated.")
    except subprocess.CalledProcessError as e:
        print("Audio generation failed, will render silent video.")
        print(e.stderr.decode("utf-8", errors="ignore")[-500:])
        has_audio = False

    # combine
    print("Encoding video...")
    out_tmp = TMP / OUT_NAME
    if has_audio:
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(FPS),
            "-i", str(FRAMES / "frame_%05d.png"),
            "-i", str(audio_path),
            "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-t", str(total),
            str(out_tmp),
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(FPS),
            "-i", str(FRAMES / "frame_%05d.png"),
            "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-movflags", "+faststart",
            "-t", str(total),
            str(out_tmp),
        ]
    subprocess.run(cmd, check=True)
    shutil.move(str(out_tmp), str(OUT_PATH))
    print(f"Output: {OUT_PATH}")

    # cleanup frames/audio temp
    shutil.rmtree(TMP, ignore_errors=True)
    print("Temp cleaned.")


if __name__ == "__main__":
    main()
