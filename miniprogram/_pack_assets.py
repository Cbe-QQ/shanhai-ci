# -*- coding: utf-8 -*-
import json
from pathlib import Path

from PIL import Image

root = Path(r"D:\project\山海祠")
cards = json.loads((root / "cards.json").read_text(encoding="utf-8"))
assets = Path(r"C:\Users\pto_test\.grok\agent-host-daemon\projects\D-project\assets")
img_dir = root / "miniprogram" / "images"
util = root / "miniprogram" / "utils"
img_dir.mkdir(parents=True, exist_ok=True)
util.mkdir(parents=True, exist_ok=True)

slim = []
seen = set()
for card in cards:
    if card["level_name"] == "稀有":
        tier = "rare"
    elif card["level_name"] == "大神":
        tier = "legend"
    else:
        tier = str(card["level"])
    filename = f"{card['key']}_{card['stage']}.jpg"
    if filename not in seen:
        image = Image.open(assets / filename).convert("RGB")
        image.thumbnail((420, 320))
        image.save(img_dir / filename, "JPEG", quality=46, optimize=True)
        seen.add(filename)
    slim.append({
        "key": card["key"],
        "name": card["name"],
        "tier": tier,
        "stage": card["stage"],
        "color": card["color"],
        "bonus": card["bonus"],
        "cost": card["cost"],
        "evolve": card["evolve"],
        "next": card["next_name"],
        "points": card["points"],
        "feature": card["feature"],
        "source": card["source"],
        "copies": card["copies"],
        "xirang": card["xirang"],
        "img": f"/images/{filename}",
    })

payload = {"colors": ["金", "玉", "丹", "青", "石"], "cards": slim}
text = "module.exports = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
(util / "cards.js").write_text(text, encoding="utf-8")
total = sum(path.stat().st_size for path in img_dir.glob("*.jpg"))
print("images", len(seen), "MB", round(total / 1024 / 1024, 2), "js", (util / "cards.js").stat().st_size)
