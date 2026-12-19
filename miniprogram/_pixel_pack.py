# -*- coding: utf-8 -*-
"""把插图收成一张像素图集，并给每条进化线不同的费用。"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(r"D:\project\山海祠")
ASSETS = Path(r"C:\Users\pto_test\.grok\agent-host-daemon\projects\D-project\assets")
IMG = ROOT / "miniprogram" / "images"
OUT = ROOT / "miniprogram" / "utils" / "cards.js"

TILE_W, TILE_H = 48, 36
COLS = 10
PAIR = {
    "青": ("石", "金"),
    "丹": ("青", "玉"),
    "玉": ("丹", "青"),
    "金": ("石", "丹"),
    "石": ("金", "青"),
}

RARE = {
    "陆吾": ({"玉": 3, "石": 3}, 3),
    "英招": ({"金": 4, "青": 2}, 3),
    "开明": ({"石": 2, "金": 4}, 3),
    "夔": ({"丹": 3, "青": 2, "玉": 1}, 2),
    "窫窳": ({"石": 5, "丹": 1}, 4),
}
LEGEND = {
    "烛龙": ({"丹": 5, "玉": 3}, 5),
    "相柳": ({"青": 4, "石": 4}, 5),
    "帝江": ({"玉": 3, "丹": 3}, 4),
    "西王母": ({"金": 5, "石": 3}, 4),
    "应龙": ({"青": 3, "金": 5}, 5),
}


def pattern(color, stage, index):
    own = color
    left, right = PAIR[color]
    if stage == 1:
        return [
            ({left: 2, right: 1}, 0, {own: 3}),
            ({left: 1, right: 2}, 0, {own: 2, left: 1}),
            ({left: 3}, 1, {own: 4}),
        ][index]
    if stage == 2:
        return [
            ({own: 3, left: 2, right: 1}, 1, {own: 3, left: 1}),
            ({own: 5, right: 1}, 2, {own: 4}),
            ({own: 2, left: 2, right: 2}, 2, {own: 3, right: 2}),
        ][index]
    return [
        ({own: 5, left: 3, right: 1}, 3, {}),
        ({own: 6, left: 2, right: 2}, 4, {}),
        ({own: 7, right: 3}, 5, {}),
    ][index]


def pixelate(path):
    image = Image.open(path).convert("RGB")
    return image.resize((TILE_W, TILE_H), Image.Resampling.BOX).quantize(colors=16, method=Image.Quantize.MEDIANCUT).convert("RGB")


def main():
    cards = json.loads((ROOT / "cards.json").read_text(encoding="utf-8"))
    line_index = {}
    seen = []
    for card in cards:
        if card["level"] in (1, 2, 3) and card["key"] not in seen:
            seen.append(card["key"])
            line_index[card["key"]] = sum(1 for key in seen if cards_color(cards, key) == card["color"]) - 1

    order = []
    slim = []
    for card in cards:
        if card["level"] in (1, 2, 3):
            cost, points, evolve = pattern(card["color"], card["level"], line_index[card["key"]])
            next_name = card["next_name"]
        elif card["level_name"] == "稀有":
            cost, points = RARE[card["name"]]
            evolve, next_name = {}, ""
        else:
            cost, points = LEGEND[card["name"]]
            evolve, next_name = {}, ""
        filename = f"{card['key']}_{card['stage']}.jpg"
        if filename not in order:
            order.append(filename)
        tier = "rare" if card["level_name"] == "稀有" else "legend" if card["level_name"] == "大神" else str(card["level"])
        index = order.index(filename)
        slim.append({
            "key": card["key"],
            "name": card["name"],
            "tier": tier,
            "stage": card["stage"],
            "color": card["color"],
            "bonus": card["bonus"],
            "cost": cost,
            "evolve": evolve,
            "next": next_name,
            "points": points,
            "feature": card["feature"],
            "source": card["source"],
            "copies": card["copies"],
            "xirang": card["xirang"],
            "sprite": {"x": (index % COLS) * TILE_W, "y": (index // COLS) * TILE_H},
        })

    rows = (len(order) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE_W, rows * TILE_H), (243, 234, 220))
    for index, filename in enumerate(order):
        tile = pixelate(ASSETS / filename)
        sheet.paste(tile, ((index % COLS) * TILE_W, (index // COLS) * TILE_H))
    IMG.mkdir(parents=True, exist_ok=True)
    for old in IMG.glob("*.jpg"):
        old.unlink()
    sheet_path = IMG / "sprites.png"
    sheet.save(sheet_path, "PNG", optimize=True)

    payload = {
        "colors": ["金", "玉", "丹", "青", "石"],
        "sheet": {
            "src": "/images/sprites.png",
            "w": sheet.width,
            "h": sheet.height,
            "tw": TILE_W,
            "th": TILE_H,
        },
        "cards": slim,
    }
    text = "var SHANHAI_CARDS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    text += "if (typeof module !== 'undefined' && module.exports) module.exports = SHANHAI_CARDS;\n"
    text += "if (typeof window !== 'undefined') window.SHANHAI_CARDS = SHANHAI_CARDS;\n"
    OUT.write_text(text, encoding="utf-8")
    print("tiles", len(order), "sheet", sheet.size, "bytes", sheet_path.stat().st_size)


def cards_color(cards, key):
    for card in cards:
        if card["key"] == key:
            return card["color"]
    return ""


if __name__ == "__main__":
    main()
