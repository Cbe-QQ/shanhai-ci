# -*- coding: utf-8 -*-
"""Compose five-element character cards from generated illustrations."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
ART = ROOT / "art-wuxing"
CARD_DIR = ROOT / "cards-wuxing"
W, H = 744, 1039
ART_BOX = (52, 168, W - 40, 700)

INK = (36, 28, 24)
PAPER = (244, 236, 220)
LIGHT = (255, 250, 242)
COLORS = {
    "金": (186, 138, 52),
    "木": (62, 122, 78),
    "水": (36, 92, 132),
    "火": (176, 64, 48),
    "土": (150, 112, 62),
}
FONT_KAI = r"C:\Windows\Fonts\STKAITI.TTF"
FONT_HEI = r"C:\Windows\Fonts\msyh.ttc"

LINES = [
    ("火", "《西山经》章莪之山", [
        ("雏鹤", "两足幼鹤，尚未生火纹", "01_雏鹤"),
        ("赤鹤", "仍是两足，青身初现赤斑", "01_赤鹤"),
        ("毕方", "一足，赤文青质，白喙", "01_毕方"),
    ]),
    ("火", "《西山经》太华之山", [
        ("华蛇", "赤蛇，无足无翼", "02_华蛇"),
        ("翼蛇", "初生双翼四足", "02_翼蛇"),
        ("肥遗", "六足四翼，见则大旱", "02_肥遗"),
    ]),
    ("火", "《南山经》丹穴之山", [
        ("丹雏", "短尾幼鸟，未生五采", "03_丹雏"),
        ("五采凤", "冠与五采初成，尚未歌舞", "03_五采凤"),
        ("凤皇", "高冠长尾，五采，自歌自舞", "03_凤皇"),
    ]),
    ("水", "《西山经》泰器之山", [
        ("文鱼", "普通鲤形，没有翅膀", "04_文鱼"),
        ("翼鱼", "鳍化成短翼，尚未能飞", "04_翼鱼"),
        ("文鳐", "鱼身鸟翼，白首赤喙，夜飞", "04_文鳐"),
    ]),
    ("水", "《海外东经》朝阳之谷", [
        ("幼吴", "虎身，仅一张人面", "05_幼吴"),
        ("四首吴", "虎身，四张人面", "05_四首吴"),
        ("天吴", "八首人面，虎身，水伯", "05_天吴"),
    ]),
    ("水", "《北次三经》发鸠之山", [
        ("女娃", "炎帝少女，人形立于海边", "06_女娃"),
        ("炎鸟", "初化小鸟，文首未成", "06_炎鸟"),
        ("精卫", "文首白喙赤足，衔木石", "06_精卫"),
    ]),
    ("木", "《南山经》青丘之山", [
        ("幼狐", "狐形，仅一条尾巴", "07_幼狐"),
        ("九尾", "半大，五尾未齐", "07_九尾"),
        ("九尾狐", "九尾齐张，音如婴儿", "07_九尾狐"),
    ]),
    ("木", "《西山经》女床之山", [
        ("翟雏", "短尾幼翟", "08_翟雏"),
        ("长尾鸾", "尾已加长，羽色未全", "08_长尾鸾"),
        ("鸾鸟", "长尾五采，状如翟", "08_鸾鸟"),
    ]),
    ("木", "《西山经》翼望之山", [
        ("狸形", "狸形，两眼一尾", "09_狸形"),
        ("三尾讙", "一目初成，两尾", "09_三尾讙"),
        ("讙", "一目，三尾", "09_讙"),
    ]),
    ("金", "《西山经》中曲之山", [
        ("白马", "白身黑尾，无角", "10_白马"),
        ("角马", "额上初生短角", "10_角马"),
        ("驳", "一角，虎牙虎爪，食虎豹", "10_驳"),
    ]),
    ("金", "《西山经》邽山", [
        ("牛犊", "普通牛犊，无猬毛", "11_牛犊"),
        ("猬牛", "背上初生短刺", "11_猬牛"),
        ("穷奇", "状如牛，猬毛，食人", "11_穷奇"),
    ]),
    ("金", "《海外西经》常羊之山", [
        ("持斧者", "有首，操斧持盾", "12_持斧者"),
        ("无首", "断首，仍持干戚", "12_无首"),
        ("刑天", "以乳为目，以脐为口，操干戚舞", "12_刑天"),
    ]),
    ("土", "《北山经》钩吾之山", [
        ("人面羊", "羊身人面，目在脸上", "13_人面羊"),
        ("腋目羊", "目移到腋下，齿初利", "13_腋目羊"),
        ("狍鸮", "目在腋下，虎齿人爪", "13_狍鸮"),
    ]),
    ("土", "《东山经》钦山", [
        ("豚", "小猪，无牙", "14_豚"),
        ("牙豚", "短牙初生", "14_牙豚"),
        ("当康", "状如豚而有牙", "14_当康"),
    ]),
    ("土", "《西山经》昆仑之丘", [
        ("羔羊", "无角羔羊", "15_羔羊"),
        ("双角羊", "两角已具", "15_双角羊"),
        ("土蝼", "状如羊而四角", "15_土蝼"),
    ]),
]

SPECIALS = [
    ("稀有", "金", "开明", "类虎而九首，皆人面", "《海内西经》", "r1_开明"),
    ("稀有", "木", "英招", "马身人面，虎文鸟翼", "《西山经》槐江之山", "r2_英招"),
    ("稀有", "水", "夔", "苍身无角，一足", "《大荒东经》流波山", "r3_夔"),
    ("稀有", "火", "钦䲹", "黑文白首，赤喙虎爪", "《西山经》钟山", "r4_钦䲹"),
    ("稀有", "土", "窫窳", "赤身、人面、马足", "《北山经》少咸之山", "r5_窫窳"),
    ("大神", "金", "西王母", "豹尾虎齿，蓬发戴胜", "《西山经》玉山", "l1_西王母"),
    ("大神", "木", "句芒", "鸟身人面，乘两龙", "《海外东经》", "l2_句芒"),
    ("大神", "水", "相柳", "九首蛇身", "《海外北经》", "l3_相柳"),
    ("大神", "火", "烛龙", "人面蛇身而赤，身长千里", "《大荒北经》", "l4_烛龙"),
    ("大神", "土", "帝江", "黄囊，六足四翼，无面目", "《西山经》天山", "l5_帝江"),
]


def font(size, kai=False):
    return ImageFont.truetype(FONT_KAI if kai else FONT_HEI, size)


def text_size(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1], box


def draw_center(draw, text, cx, cy, fnt, fill):
    tw, th, box = text_size(draw, text, fnt)
    draw.text((cx - tw / 2 - box[0], cy - th / 2 - box[1]), text, font=fnt, fill=fill)


def shade(color, t):
    if t < 0:
        return tuple(max(0, int(v * (1 + t))) for v in color)
    return tuple(min(255, int(v + (255 - v) * t)) for v in color)


def cards():
    rows = []
    for color, source, stages in LINES:
        for index, (name, feature, art) in enumerate(stages, start=1):
            rows.append({
                "folder": {1: "一级", 2: "二级", 3: "三级"}[index],
                "stage": {1: "一级", 2: "二级", 3: "终阶"}[index],
                "color": color,
                "name": name,
                "feature": feature,
                "source": source,
                "next": stages[index][0] if index < 3 else "",
                "art": art,
            })
    for folder, color, name, feature, source, art in SPECIALS:
        rows.append({
            "folder": folder,
            "stage": folder,
            "color": color,
            "name": name,
            "feature": feature,
            "source": source,
            "next": "",
            "art": art,
        })
    return rows


def make_card(card):
    accent = COLORS[card["color"]]
    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, W - 18, H - 18), radius=28, outline=INK, width=4)
    draw.rectangle((18, 18, 34, H - 18), fill=accent)

    draw.rounded_rectangle((52, 42, 168, 92), radius=8, fill=accent)
    draw_center(draw, card["color"], 110, 67, font(28, True), LIGHT)
    draw.rounded_rectangle((W - 188, 42, W - 52, 92), radius=8, fill=(120, 42, 36))
    draw_center(draw, card["stage"], W - 120, 67, font(26, True), LIGHT)

    if card["next"]:
        draw_center(draw, f"下一形态　{card['next']}", W / 2, 128, font(24), shade(INK, 0.15))
    else:
        draw_center(draw, "不再现形", W / 2, 128, font(24), shade(INK, 0.15))

    art_path = ART / f"{card['art']}.png"
    art = Image.open(art_path).convert("RGB")
    fitted = ImageOps.fit(art, (ART_BOX[2] - ART_BOX[0], ART_BOX[3] - ART_BOX[1]), method=Image.Resampling.LANCZOS)
    image.paste(fitted, (ART_BOX[0], ART_BOX[1]))
    draw.rounded_rectangle(ART_BOX, radius=12, outline=shade(INK, 0.35), width=2)

    draw_center(draw, card["name"], W / 2, 760, font(48, True), INK)
    draw.line([(70, 760), (250, 760)], fill=accent, width=2)
    draw.line([(494, 760), (W - 70, 760)], fill=accent, width=2)
    draw_center(draw, card["feature"], W / 2, 830, font(24), shade(INK, 0.08))
    draw_center(draw, card["source"], W / 2, 878, font(20), shade(INK, 0.35))
    draw_center(draw, "山海祠", W / 2, 960, font(22, True), shade(accent, -0.1))
    return image


def write_index(rows):
    groups = []
    for folder in ("一级", "二级", "三级", "稀有", "大神"):
        items = [row for row in rows if row["folder"] == folder]
        figs = "\n".join(
            f'<figure><img src="cards-wuxing/{folder}/{i:02d}_{row["name"]}.png" alt="{row["name"]}"><figcaption>{row["name"]}</figcaption></figure>'
            for i, row in enumerate(items, start=1)
        )
        groups.append(f"<section><h2>{folder}</h2><div class='grid'>{figs}</div></section>")
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>山海祠·五行角色卡</title>
<style>
body {{ margin: 0; background: #1c1915; color: #f4eadc; font-family: "KaiTi", "STKaiti", serif; }}
h1 {{ padding: 28px 32px 0; font-weight: normal; }}
p {{ padding: 0 32px 8px; color: #cbbfa8; }}
h2 {{ padding: 12px 32px; font-weight: normal; border-top: 1px solid #3a3228; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 18px; padding: 0 32px 36px; }}
figure {{ margin: 0; }}
img {{ width: 100%; border-radius: 8px; background: #f4eadc; }}
figcaption {{ text-align: center; padding-top: 6px; }}
</style>
<h1>山海祠</h1>
<p>金木水火土。55 张角色卡。终阶、稀有、大神按霸气来画；同一条线的三个形态轮廓不同。</p>
{''.join(groups)}
</html>
"""
    (ROOT / "index-wuxing.html").write_text(html, encoding="utf-8")


def main():
    rows = cards()
    counters = {}
    manifest = []
    for row in rows:
        folder = CARD_DIR / row["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        counters[row["folder"]] = counters.get(row["folder"], 0) + 1
        filename = f"{counters[row['folder']]:02d}_{row['name']}.png"
        make_card(row).save(folder / filename, "PNG")
        item = dict(row)
        item["file"] = f"cards-wuxing/{row['folder']}/{filename}"
        manifest.append(item)
        print(item["file"])
    (ROOT / "cards-wuxing.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    write_index(manifest)
    print(f"kinds={len(manifest)}")


if __name__ == "__main__":
    main()
