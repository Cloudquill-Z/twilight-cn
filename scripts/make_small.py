"""把 entries.json 按表分组，再细分成小文件，便于分批翻译。

产物：work/trans/small/<组>_<序号>.json

分组依据（表结构与文案用途不同，翻译时需要的上下文也不同）：
    ui_common    菜单 / 设置 / 通用界面
    ui_ingame    对局内 HUD 与提示
    cards_titles 卡牌名称
    cards_text   卡牌效果文本
    tutorial     规则书与教程

用法：
    python make_small.py
"""

import json
import os
import re

from _env import TRANS

src = os.path.join(TRANS, "entries.json")
outdir = os.path.join(TRANS, "small")
os.makedirs(outdir, exist_ok=True)

data = json.load(open(src, encoding="utf-8"))

groups = {
    "ui_common": [e for e in data if e["table"] == "Common_Strings"],
    "ui_ingame": [e for e in data if e["table"] in ("TS_Ingame", "Common_Ingame", "TS_Strings")],
    # 卡牌表里键名以 Text 结尾的是效果文本，其余是卡牌名称
    "cards_titles": [e for e in data if e["table"] == "TS_Cards" and not re.search(r"Text\d*$", e["key"])],
    "cards_text": [e for e in data if e["table"] == "TS_Cards" and re.search(r"Text\d*$", e["key"])],
    "tutorial": [e for e in data if e["table"] == "TS_RulesTutorial"],
}

MAX_ENTRIES = 40
MAX_CHARS = 6000


def flush(items, part, group):
    if not items:
        return
    path = os.path.join(outdir, f"{group}_{part:02d}.json")
    json.dump(items, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path, len(items), sum(len(e["en"]) for e in items))


for group, arr in groups.items():
    cur = []
    chars = 0
    part = 1
    for e in arr:
        if cur and (len(cur) >= MAX_ENTRIES or chars + len(e["en"]) > MAX_CHARS):
            flush(cur, part, group)
            part += 1
            cur = []
            chars = 0
        cur.append(e)
        chars += len(e["en"])
    flush(cur, part, group)
