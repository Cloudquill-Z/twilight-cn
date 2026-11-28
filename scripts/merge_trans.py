"""合并所有译好的批次，生成插件用的 translations.json。

输入：work/trans/entries.json      原始条目
      work/trans/out/*.zh.json     各任务的译文（[{"id":..,"zh":..}, ...]）
输出：work/trans/translations.json  {"by_key": {...}, "rows": [...]}

by_key 供按 key 取词（游戏内 LocalizationService），rows 供按英文原文模糊替换。

用法：
    python merge_trans.py
"""

import collections
import json
import os

from _env import TRANS

entries = json.load(open(os.path.join(TRANS, "entries.json"), encoding="utf-8"))
outdir = os.path.join(TRANS, "out")

zh = {}
for fn in os.listdir(outdir):
    if not fn.endswith(".zh.json"):
        continue
    try:
        arr = json.load(open(os.path.join(outdir, fn), encoding="utf-8"))
    except Exception as e:
        print("坏文件", fn, e)
        continue
    for x in arr:
        if x.get("id") and x.get("zh"):
            zh[x["id"]] = x["zh"]

rows = []
seen_key = {}
for e in entries:
    z = zh.get(e["id"])
    if z is None:
        continue
    rows.append({"id": e["id"], "key": e["key"], "en": e["en"], "zh": z})
    # 同一个 key 可能出现多行，取第一次出现的译法
    if e["key"] not in seen_key:
        seen_key[e["key"]] = z

target = os.path.join(TRANS, "translations.json")
json.dump({"by_key": seen_key, "rows": rows},
          open(target, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("条目", len(entries), "已译", len(rows), "唯一 key", len(seen_key), "->", target)

# 同一 key 出现不同译法时提示，便于统一术语
dd = collections.defaultdict(set)
for r in rows:
    dd[r["key"]].add(r["zh"])
dups = {k: v for k, v in dd.items() if len(v) > 1}
print("同 key 不同译文", len(dups))
for k, v in list(dups.items())[:5]:
    print(k, list(v)[:3])
