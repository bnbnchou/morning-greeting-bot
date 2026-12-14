import json
import os
import random
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

STYLES = {
    "flowers": {
        "top_rgb": (255, 196, 214),
        "bottom_rgb": (176, 156, 232),
        "accent_rgb": (255, 240, 246),
        "text_color": (255, 253, 248),
        "stroke_color": (92, 48, 86),
        "quotes": [
            "早安！願你今天如花綻放，美好順心。",
            "晨光微露，花開有聲，祝你今日平安喜樂。",
            "帶著微笑迎向朝陽，今天也會有好事發生。",
        ],
    },
    "coffee": {
        "top_rgb": (198, 148, 106),
        "bottom_rgb": (86, 56, 38),
        "accent_rgb": (255, 224, 188),
        "text_color": (255, 250, 242),
        "stroke_color": (45, 25, 12),
        "quotes": [
            "早安，來杯香醇咖啡，開啟專注又從容的一天。",
            "慢下腳步品一口暖意，願你今天順利順心。",
            "香氣伴隨晨光，祝你今日工作與心情都圓滿。",
        ],
    },
    "scenery": {
        "top_rgb": (108, 188, 235),
        "bottom_rgb": (38, 92, 148),
        "accent_rgb": (255, 236, 179),
        "text_color": (255, 255, 255),
        "stroke_color": (20, 46, 78),
        "quotes": [
            "早安！迎著晨光出發，今天也有好事發生。",
            "山川明朗，日出有盼，祝福你元氣滿滿。",
            "海闊天空心自寬，願你今天順風順水。",
        ],
    },
}

FONT_CANDIDATES = [
    "fonts/NotoSansTC-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
]


def load_font(size: int):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    # 若預設路徑找不到，掃描整個 /usr/share/fonts 尋找 CJK 或 Noto 字體
    for root, _, files in os.walk("/usr/share/fonts"):
        for fname in files:
            low = fname.lower()
            if ("cjk" in low or "noto" in low or "tc" in low) and low.endswith((".ttf", ".ttc", ".otf")):
                full_path = os.path.join(root, fname)
                try:
                    return ImageFont.truetype(full_path, size)
                except OSError:
                    continue
    return ImageFont.load_default()


def create_styled_background(style_cfg: dict, size: int = 1080) -> Image.Image:
    img = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(img)

    r1, g1, b1 = style_cfg["top_rgb"]
    r2, g2, b2 = style_cfg["bottom_rgb"]

    for y in range(size):
        ratio = y / max(size - 1, 1)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (size, y)], fill=(r, g, b, 255))

    # 加上柔和光暈與裝飾圓圈，提升視覺層次
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    ar, ag, ab = style_cfg["accent_rgb"]

    odraw.ellipse(
        [int(size * 0.55), int(-size * 0.15), int(size * 1.15), int(size * 0.45)],
        fill=(ar, ag, ab, 65),
    )
    odraw.ellipse(
        [int(-size * 0.2), int(size * 0.65), int(size * 0.45), int(size * 1.25)],
        fill=(ar, ag, ab, 45),
    )
    odraw.rounded_rectangle(
        [70, 70, size - 70, size - 70],
        radius=48,
        outline=(255, 255, 255, 110),
        width=4,
    )

    return Image.alpha_composite(img, overlay)


def wrap_text_by_width(draw, text: str, font, stroke_width: int, max_width: int = 860):
    lines = []
    current = ""
    for ch in text:
        candidate = current + ch
        bbox = draw.textbbox((0, 0), candidate, font=font, stroke_width=stroke_width)
        if (bbox[2] - bbox[0]) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def draw_centered_text(draw, text: str, y: int, font, fill, stroke_color, stroke_width: int, canvas_w: int = 1080):
    lines = wrap_text_by_width(draw, text, font, stroke_width, max_width=860)
    cur_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_width)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (canvas_w - text_w) / 2
        draw.text(
            (x, cur_y),
            line,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=stroke_color,
        )
        cur_y += text_h + 16


def main():
    tz_tw = timezone(timedelta(hours=8))
    now_tw = datetime.now(tz_tw)
    date_str = now_tw.strftime("%Y%m%d")
    time_tag = now_tw.strftime("%H%M%S")

    catalog_path = "catalog.json"
    if os.path.exists(catalog_path):
        with open(catalog_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    else:
        catalog = {k: [] for k in STYLES}

    repo = os.environ.get("GITHUB_REPOSITORY", "bnbnchou/morning-greeting-bot")
    branch = os.environ.get("GITHUB_REF_NAME", "main")

    title_font = load_font(120)
    quote_font = load_font(44)
    date_font = load_font(34)

    for style_key, cfg in STYLES.items():
        img = create_styled_background(cfg, 1080)
        draw = ImageDraw.Draw(img)

        quote = random.choice(cfg["quotes"])
        date_label = now_tw.strftime("%Y / %m / %d")

        draw_centered_text(
            draw,
            date_label,
            y=170,
            font=date_font,
            fill=cfg["text_color"],
            stroke_color=cfg["stroke_color"],
            stroke_width=3,
        )
        draw_centered_text(
            draw,
            "早安",
            y=340,
            font=title_font,
            fill=cfg["text_color"],
            stroke_color=cfg["stroke_color"],
            stroke_width=6,
        )
        draw_centered_text(
            draw,
            quote,
            y=700,
            font=quote_font,
            fill=cfg["text_color"],
            stroke_color=cfg["stroke_color"],
            stroke_width=4,
        )

        out_dir = os.path.join("images", style_key)
        os.makedirs(out_dir, exist_ok=True)
        filename = f"{date_str}_{time_tag}_{style_key}.jpg"
        filepath = os.path.join(out_dir, filename)

        img.convert("RGB").save(filepath, "JPEG", quality=90)

        raw_url = f"https://raw.githubusercontent.com/{repo}/{branch}/images/{style_key}/{filename}"
        if raw_url not in catalog[style_key]:
            catalog[style_key].append(raw_url)
            catalog[style_key] = catalog[style_key][-30:]

    with open(catalog_path, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
