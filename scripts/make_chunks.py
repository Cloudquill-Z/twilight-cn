"""把 i18n 表展开成条目列表，并按体积切块。

产物：
    work/trans/entries.json     全部待译条目（translation workflow 的唯一数据源）
    work/trans/chunks/*.json    按 70 条 / 11000 字符切分的块

每条目形如：
    {"id": "TS_Cards|0|42", "table": "TS_Cards", "sheet": "0",
     "row": 42, "key": "CardName...", "en": "..."}

用法：
    python make_chunks.py
"""

import collections
import json
import os

from _env import I18N, TRANS

TABLES = [
    "Common_Strings",
    "TS_Ingame",
    "TS_Strings",
    "Common_Ingame",
    "TS_Cards",
    "TS_RulesTutorial",
]


def load(fn):
    raw = open(os.path.join(I18N, fn + ".txt"), "rb").read().decode("utf-8-sig", "replace")
    body = raw.split("\r\n", 1)[1] if "\r\n" in raw else raw
    return json.loads(body)


entries = []
for fn in TABLES:
    table = load(fn)
    for sk, sheet in table.items():
        # 原表以 "行:列" 为键，先还原成二维表
        rows = collections.defaultdict(dict)
        for k, v in sheet.items():
            r, c = map(int, k.split(":"))
            rows[r][c] = v
        if not rows or max(rows) < 2:
            continue

        header = rows[1]
        en_col = None
        for c, v in header.items():
            if v == "EN":
                en_col = c
                break
        if en_col is None:
            for c, v in header.items():
                if v == "US":
                    en_col = c
                    break
        if en_col is None:
            continue

        for r in sorted(rows):
            if r == 1:
                continue
            key = rows[r].get(1)
            text = rows[r].get(en_col)
            if not key or key == "null" or not text or text == "null":
                continue
            entries.append({
                "id": f"{fn}|{sk}|{r}",
                "table": fn,
                "sheet": sk,
                "row": r,
                "key": key,
                "en": text,
            })

print("条目", len(entries), "字符", sum(len(e["en"]) for e in entries))

os.makedirs(TRANS, exist_ok=True)
json.dump(entries, open(os.path.join(TRANS, "entries.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# 切块：每块最多 70 条或 11000 字符
chunks = []
cur = []
chars = 0
for e in entries:
    if cur and (len(cur) >= 70 or chars + len(e["en"]) > 11000):
        chunks.append(cur)
        cur = []
        chars = 0
    cur.append(e)
    chars += len(e["en"])
if cur:
    chunks.append(cur)

os.makedirs(os.path.join(TRANS, "chunks"), exist_ok=True)
for i, ch in enumerate(chunks, 1):
    p = os.path.join(TRANS, "chunks", f"chunk_{i:02d}.json")
    json.dump(ch, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(p, "条目", len(ch), "字符", sum(len(e["en"]) for e in ch))

# 标记含有特殊标记的条目，翻译时要原样保留
print("含 ${", sum(1 for e in entries if "${" in e["en"]))
print("含 <", sum(1 for e in entries if "<" in e["en"]))
print("含 {0}", sum(1 for e in entries if "{0}" in e["en"]))
print("含换行", sum(1 for e in entries if "\n" in e["en"]))
