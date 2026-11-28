"""探查 work/i18n 下各张 i18n 表的表头、列结构与样例行。

用于确认表结构是否随游戏版本变化（开发期工具，不参与最终打包）。

用法：
    python parse_i18n.py
"""

import json
import os

from _env import I18N

TABLES = [
    "TS_Strings",
    "TS_Cards",
    "TS_Ingame",
    "Common_Ingame",
    "Common_Strings",
    "TS_RulesTutorial",
]

for fn in TABLES:
    path = os.path.join(I18N, fn + ".txt")
    raw = open(path, "rb").read().decode("utf-8-sig")
    lines = raw.split("\r\n")
    print("=" * 20, fn, "首行:", lines[0])
    table = json.loads("\n".join(lines[1:]))
    print("顶层键:", list(table.keys())[:10])
    print("第 0 行:", table.get("0", {}))

    # 统计每个列号出现了多少次，确认列布局
    cols = {}
    for row in table.values():
        for cid in row:
            cols[cid] = cols.get(cid, 0) + 1
    print("列:", sorted(cols.items(), key=lambda x: int(x[0])))

    for rid in list(table.keys())[1:4]:
        print(rid, table[rid])
