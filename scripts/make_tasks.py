"""把小文件重新合并成按字符数均衡的翻译任务。

产物：work/trans/tasks/<任务名>.json
翻译时逐个任务处理，译好的结果写到 work/trans/out/<任务名>.zh.json。

用法：
    python make_tasks.py
"""

import glob
import json
import os

from _env import TRANS

small = os.path.join(TRANS, "small")
outdir = os.path.join(TRANS, "tasks")
os.makedirs(outdir, exist_ok=True)


def load(fn):
    return json.load(open(os.path.join(small, fn), encoding="utf-8"))


def save(name, arr):
    p = os.path.join(outdir, name + ".json")
    json.dump(arr, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(name, len(arr), sum(len(e["en"]) for e in arr))


def merge(prefix, nparts):
    """把 prefix_*.json 合并后按字符数均分成 nparts 个任务。"""
    items = []
    for f in sorted(glob.glob(os.path.join(small, prefix + "_*.json"))):
        items += json.load(open(f, encoding="utf-8"))

    total = sum(len(e["en"]) for e in items)
    target = total / nparts
    cur = []
    acc = 0
    part = 1
    for e in items:
        cur.append(e)
        acc += len(e["en"])
        if acc >= target and part < nparts:
            save(f"{prefix}_{part:02d}", cur)
            cur = []
            acc = 0
            part += 1
    save(f"{prefix}_{part:02d}", cur)


merge("ui_common", 3)
merge("ui_ingame", 2)
merge("cards_titles", 2)

# cards_text / tutorial 已经足够小，直接复制成任务
for prefix, n in (("cards_text", 4), ("tutorial", 12)):
    for i in range(1, n + 1):
        save(f"{prefix}_{i:02d}", load(f"{prefix}_{i:02d}.json"))
