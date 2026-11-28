"""从教程资源里抽取候选英文长句，供人工判断是否需要补充到 ui_extra.json。

教程文本一部分嵌在 level0..level3 资源包里，无法通过 i18n 表取到，
因此在译文之外再扫一遍可打印字符串。

产物：work/trans/tutorial_extra_en.json

用法：
    python extract_tutorial_en.py
"""

import json
import os
import re

from _env import PLUGIN_ASSETS, TRANS, game_data

base = game_data()
existing = json.load(open(os.path.join(PLUGIN_ASSETS, "ui_extra.json"), encoding="utf-8"))
entries = json.load(open(os.path.join(TRANS, "entries.json"), encoding="utf-8"))
for e in entries:
    existing.setdefault(e["en"], "")

# 明显是技术噪音的字符串，直接跳过
SKIP = ("UnityEngine", "System.", "Exception", "Assembly", "Version=",
        "http", "SELECT", "null", "<i>")

seen = {}
for fn in ("level0", "level1", "level2", "level3"):
    data = open(os.path.join(base, fn), "rb").read()
    for m in re.finditer(rb"[\x20-\x7e]{20,}", data):
        s = m.group().decode("ascii", "ignore")
        if not re.search(r"[A-Za-z]", s):
            continue
        if s.count(" ") < 4:
            continue
        if s in seen or s in existing:
            continue
        if any(k in s for k in SKIP):
            continue
        seen[s] = fn

print("候选", len(seen))
out = [{"en": s, "src": fn} for s, fn in seen.items()]
path = os.path.join(TRANS, "tutorial_extra_en.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("->", path)
for x in out[:40]:
    print(x["src"], repr(x["en"][:200]))
