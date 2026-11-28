"""按表统计翻译进度。

用法：
    python progress.py
"""

import collections
import json
import os

from _env import TRANS

entries = json.load(open(os.path.join(TRANS, "entries.json"), encoding="utf-8"))
trans = json.load(open(os.path.join(TRANS, "translations.json"), encoding="utf-8"))

done = {r["id"] for r in trans["rows"]}
count = collections.Counter()
total = collections.Counter()
for e in entries:
    total[e["table"]] += 1
    if e["id"] in done:
        count[e["table"]] += 1

for k in total:
    print(f"{k:<20} {count[k]:>4} / {total[k]:<4}", f"{count[k] / total[k]:.1%}")
print(f"{'合计':<18} {sum(count.values()):>4} / {sum(total.values()):<4}",
      f"{sum(count.values()) / sum(total.values()):.1%}")
