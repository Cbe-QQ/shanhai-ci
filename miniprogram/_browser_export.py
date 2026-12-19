from pathlib import Path

path = Path(r"D:\project\山海祠\miniprogram\utils\cards.js")
text = path.read_text(encoding="utf-8")
if text.startswith("module.exports = "):
    text = "var SHANHAI_CARDS = " + text[len("module.exports = ") :]
suffix = (
    "\nif (typeof module !== 'undefined' && module.exports) module.exports = SHANHAI_CARDS;\n"
    "if (typeof window !== 'undefined') window.SHANHAI_CARDS = SHANHAI_CARDS;\n"
)
if "window.SHANHAI_CARDS" not in text:
    text += suffix
path.write_text(text, encoding="utf-8")
print("cards.js ready", path.stat().st_size)
