# -*- coding: utf-8 -*-
"""Build five-element card data and a pixel sprite sheet for the playable game."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(r"D:\project\山海祠")
ART = ROOT / "art-wuxing"
ASSETS = Path(r"C:\Users\pto_test\.grok\agent-host-daemon\projects\D-project\assets")
IMG = ROOT / "miniprogram" / "images"
OUT = ROOT / "miniprogram" / "utils" / "cards.js"
FALLBACK = {
    "l1_西王母": ASSETS / "xiwangmu_3.jpg",
    "l3_相柳": ASSETS / "xiangliu_3.jpg",
    "l4_烛龙": ASSETS / "zhulong_3.jpg",
    "l5_帝江": ASSETS / "dijiang_3.jpg",
}

TILE_W, TILE_H = 64, 48
COLS = 10
COLORS = ["金", "木", "水", "火", "土"]

# family, color, source, stages[(name, feature, art)]
LINES = [
    ("cheap", "火", "《西山经》章莪之山", [
        ("雏鹤", "两足幼鹤，尚未生火纹", "01_雏鹤"),
        ("赤鹤", "仍是两足，青身初现赤斑", "01_赤鹤"),
        ("毕方", "一足，赤文青质，白喙", "01_毕方"),
    ]),
    ("mid", "火", "《西山经》太华之山", [
        ("华蛇", "赤蛇，无足无翼", "02_华蛇"),
        ("翼蛇", "初生双翼四足", "02_翼蛇"),
        ("肥遗", "六足四翼，见则大旱", "02_肥遗"),
    ]),
    ("high", "火", "《南山经》丹穴之山", [
        ("丹雏", "短尾幼鸟，未生五采", "03_丹雏"),
        ("五采凤", "冠与五采初成，尚未歌舞", "03_五采凤"),
        ("凤皇", "高冠长尾，五采，自歌自舞", "03_凤皇"),
    ]),
    ("cheap", "水", "《西山经》泰器之山", [
        ("文鱼", "普通鲤形，没有翅膀", "04_文鱼"),
        ("翼鱼", "鳍化成短翼，尚未能飞", "04_翼鱼"),
        ("文鳐", "鱼身鸟翼，白首赤喙，夜飞", "04_文鳐"),
    ]),
    ("mid", "水", "《海外东经》朝阳之谷", [
        ("幼吴", "虎身，仅一张人面", "05_幼吴"),
        ("四首吴", "虎身，四张人面", "05_四首吴"),
        ("天吴", "八首人面，虎身，水伯", "05_天吴"),
    ]),
    ("mid", "水", "《北次三经》发鸠之山", [
        ("女娃", "炎帝少女，人形立于海边", "06_女娃"),
        ("炎鸟", "初化小鸟，文首未成", "06_炎鸟"),
        ("精卫", "文首白喙赤足，衔木石", "06_精卫"),
    ]),
    ("cheap", "木", "《南山经》青丘之山", [
        ("幼狐", "狐形，仅一条尾巴", "07_幼狐"),
        ("九尾", "半大，五尾未齐", "07_九尾"),
        ("九尾狐", "九尾齐张，音如婴儿", "07_九尾狐"),
    ]),
    ("mid", "木", "《西山经》女床之山", [
        ("翟雏", "短尾幼翟", "08_翟雏"),
        ("长尾鸾", "尾已加长，羽色未全", "08_长尾鸾"),
        ("鸾鸟", "长尾五采，状如翟", "08_鸾鸟"),
    ]),
    ("mid", "木", "《西山经》翼望之山", [
        ("狸形", "狸形，两眼一尾", "09_狸形"),
        ("三尾讙", "一目初成，两尾", "09_三尾讙"),
        ("讙", "一目，三尾", "09_讙"),
    ]),
    ("cheap", "金", "《西山经》中曲之山", [
        ("白马", "白身黑尾，无角", "10_白马"),
        ("角马", "额上初生短角", "10_角马"),
        ("驳", "一角，虎牙虎爪，食虎豹", "10_驳"),
    ]),
    ("mid", "金", "《西山经》邽山", [
        ("牛犊", "普通牛犊，无猬毛", "11_牛犊"),
        ("猬牛", "背上初生短刺", "11_猬牛"),
        ("穷奇", "状如牛，猬毛，食人", "11_穷奇"),
    ]),
    ("mid", "金", "《海外西经》常羊之山", [
        ("持斧者", "有首，操斧持盾", "12_持斧者"),
        ("无首", "断首，仍持干戚", "12_无首"),
        ("刑天", "以乳为目，以脐为口，操干戚舞", "12_刑天"),
    ]),
    ("mid", "土", "《北山经》钩吾之山", [
        ("人面羊", "羊身人面，目在脸上", "13_人面羊"),
        ("腋目羊", "目移到腋下，齿初利", "13_腋目羊"),
        ("狍鸮", "目在腋下，虎齿人爪", "13_狍鸮"),
    ]),
    ("cheap", "土", "《东山经》钦山", [
        ("豚", "小猪，无牙", "14_豚"),
        ("牙豚", "短牙初生", "14_牙豚"),
        ("当康", "状如豚而有牙", "14_当康"),
    ]),
    ("mid", "土", "《西山经》昆仑之丘", [
        ("羔羊", "无角羔羊", "15_羔羊"),
        ("双角羊", "两角已具", "15_双角羊"),
        ("土蝼", "状如羊而四角", "15_土蝼"),
    ]),
]

SPECIALS = [
    ("rare", "金", "开明", "类虎而九首，皆人面", "《海内西经》", "r1_开明", ["金", "土"], {"金": 3, "土": 2}, 1),
    ("rare", "木", "英招", "马身人面，虎文鸟翼", "《西山经》槐江之山", "r2_英招", ["木", "水"], {"木": 4, "水": 2}, 2),
    ("rare", "水", "夔", "苍身无角，一足", "《大荒东经》流波山", "r3_夔", ["水", "火"], {"水": 3, "火": 2, "木": 1}, 1),
    ("rare", "火", "钦䲹", "黑文白首，赤喙虎爪", "《西山经》钟山", "r4_钦䲹", ["火", "金"], {"火": 3, "金": 3}, 2),
    ("rare", "土", "窫窳", "赤身、人面、马足", "《北山经》少咸之山", "r5_窫窳", ["土", "火"], {"土": 4, "火": 2}, 1),
    ("legend", "金", "西王母", "豹尾虎齿，蓬发戴胜", "《西山经》玉山", "l1_西王母", ["金", "土"], {"金": 4, "土": 3, "木": 2}, 3),
    ("legend", "木", "句芒", "鸟身人面，乘两龙", "《海外东经》", "l2_句芒", ["木", "水"], {"木": 5, "水": 3}, 3),
    ("legend", "水", "相柳", "九首蛇身", "《海外北经》", "l3_相柳", ["水", "土"], {"水": 4, "土": 4, "金": 1}, 4),
    ("legend", "火", "烛龙", "人面蛇身而赤，身长千里", "《大荒北经》", "l4_烛龙", ["火", "木"], {"火": 5, "木": 3, "水": 1}, 4),
    ("legend", "土", "帝江", "黄囊，六足四翼，无面目", "《西山经》天山", "l5_帝江", ["土", "金"], {"土": 3, "金": 3, "火": 2}, 3),
]


def nxt(color: str, step: int) -> str:
    return COLORS[(COLORS.index(color) + step) % len(COLORS)]


def stage_stats(family: str, color: str, stage: int, variant: int):
    a, b, c, d = nxt(color, 1), nxt(color, 2), nxt(color, 3), nxt(color, 4)
    if family == "cheap":
        if stage == 1:
            cost = {a: 2} if variant % 2 == 0 else {a: 1, b: 1}
            return cost, 0, {color: 2}, 3
        if stage == 2:
            return {color: 3, a: 2, b: 2}, 1, {color: 4}, 2
        return {color: 5, a: 2, b: 2}, 3, {}, 1
    if family == "mid":
        left, mid, right = (a, b, c) if variant % 2 == 0 else (b, c, d)
        if stage == 1:
            return {left: 2, mid: 1, right: 1}, 0, {left: 1, mid: 1, right: 1}, 2
        if stage == 2:
            return {color: 4, left: 2, mid: 1}, 2, {color: 1, left: 1, mid: 1}, 2
        return {color: 6, left: 4}, 4, {}, 1
    if stage == 1:
        return {a: 3, b: 2}, 1, {color: 1, a: 1, b: 1}, 2
    if stage == 2:
        return {color: 4, a: 4, b: 1}, 3, {color: 2, a: 1, c: 1}, 2
    return {color: 7, a: 3}, 5, {}, 1


def art_path(name: str) -> Path | None:
    fresh = ART / f"{name}.png"
    if fresh.exists():
        return fresh
    fallback = FALLBACK.get(name)
    if fallback and fallback.exists():
        return fallback
    return None


def pixelate(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGB")
    return image.resize((TILE_W, TILE_H), Image.Resampling.BOX).quantize(
        colors=24, method=Image.Quantize.MEDIANCUT
    ).convert("RGB")


def missing_tile(name: str) -> Image.Image:
    image = Image.new("RGB", (TILE_W, TILE_H), (232, 214, 184))
    return image


def build_cards():
    cards = []
    arts = []
    cheap_seen = 0
    mid_seen = {}
    for family, color, source, stages in LINES:
        if family == "cheap":
            variant = cheap_seen
            cheap_seen += 1
        elif family == "mid":
            variant = mid_seen.get(color, 0)
            mid_seen[color] = variant + 1
        else:
            variant = 0
        key = stages[2][2].split("_", 1)[0]
        for stage, (name, feature, art) in enumerate(stages, start=1):
            cost, points, evolve, copies = stage_stats(family, color, stage, variant)
            nxt_name = stages[stage][0] if stage < 3 else ""
            cards.append({
                "key": key,
                "name": name,
                "tier": str(stage),
                "stage": stage,
                "family": family,
                "color": color,
                "bonus": [color],
                "cost": cost,
                "evolve": evolve,
                "next": nxt_name,
                "points": points,
                "feature": feature,
                "source": source,
                "copies": copies,
                "xirang": False,
                "art": art,
            })
            arts.append(art)
    for tier, color, name, feature, source, art, bonus, cost, points in SPECIALS:
        cards.append({
            "key": art,
            "name": name,
            "tier": tier,
            "stage": 3,
            "family": tier,
            "color": color,
            "bonus": bonus,
            "cost": cost,
            "evolve": {},
            "next": "",
            "points": points,
            "feature": feature,
            "source": source,
            "copies": 1,
            "xirang": True,
            "art": art,
        })
        arts.append(art)
    return cards, arts


def main():
    cards, arts = build_cards()
    rows = (len(arts) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE_W, rows * TILE_H), (243, 234, 220))
    sprites = {}
    missing = []
    for index, name in enumerate(arts):
        path = art_path(name)
        if path is None:
            missing.append(name)
            tile = missing_tile(name)
        else:
            tile = pixelate(path)
        x = (index % COLS) * TILE_W
        y = (index // COLS) * TILE_H
        sheet.paste(tile, (x, y))
        sprites[name] = {"x": x, "y": y}

    IMG.mkdir(parents=True, exist_ok=True)
    sheet_path = IMG / "sprites.png"
    sheet.save(sheet_path, "PNG", optimize=True)

    slim = []
    for card in cards:
        item = dict(card)
        item["sprite"] = sprites[item.pop("art")]
        slim.append(item)

    copies = sum(card["copies"] for card in slim)
    payload = {
        "colors": COLORS,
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
    print("kinds", len(slim), "copies", copies, "sheet", sheet.size, "bytes", sheet_path.stat().st_size)
    if missing:
        print("missing art", ", ".join(missing))


if __name__ == "__main__":
    main()
