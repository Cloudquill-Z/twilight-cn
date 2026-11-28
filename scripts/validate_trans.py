"""校验译文批次：条数、缺失 ID、标签、占位符、漏译。

标记为问题的情况：
    * 译文条数与原文不一致，或缺少某个 id
    * 译文为空
    * <color=...> 之类的富文本标签与原文不一致
    * {0} / ${...} 占位符与原文不一致
    * 残留过多英文单词（漏译）

用法：
    python validate_trans.py
"""

import collections
import glob
import json
import os
import re

from _env import TRANS

TASKS = os.path.join(TRANS, "tasks")
OUT = os.path.join(TRANS, "out")

tag_re = re.compile(r"<[^>]+>")


def tags(s):
    return collections.Counter(tag_re.findall(s or ""))


def placeholders(s):
    return collections.Counter(re.findall(r"\{\d+\}|\$\{[^}]+\}", s or ""))


issues = []
total = 0
for tf in sorted(glob.glob(os.path.join(TASKS, "*.json"))):
    name = os.path.basename(tf)[:-5]
    of = os.path.join(OUT, name + ".zh.json")
    if not os.path.exists(of):
        issues.append((name, "缺少输出文件"))
        continue

    src = json.load(open(tf, encoding="utf-8"))
    out = json.load(open(of, encoding="utf-8"))
    total += len(out)

    if len(src) != len(out):
        issues.append((name, f"条数 {len(src)} vs {len(out)}"))

    om = {x["id"]: x for x in out}
    for x in src:
        i = x["id"]
        if i not in om:
            issues.append((name, f"缺少 id {i}"))
            continue
        zh = om[i].get("zh", "")
        if not zh.strip():
            issues.append((name, f"空译文 {i}"))
        if tags(x["en"]) != tags(zh):
            issues.append((name, f"标签不一致 {i}"))
        if placeholders(x["en"]) != placeholders(zh):
            issues.append((name, f"占位符不一致 {i}"))
        latin = re.findall(r"[A-Za-z]{3,}", zh)
        if len(latin) > 12:
            issues.append((name, f"英文残留过多 {i}: {' '.join(latin[:15])}"))

print("译文条数", total, "问题", len(issues))
for n, msg in issues[:80]:
    print(n, "|", msg)
