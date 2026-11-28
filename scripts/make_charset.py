"""根据译文生成字体子集所需的字符集。

插件自带的 font.otf 是 Noto Sans SC 的子集，只保留实际用到的字形，
以控制体积（全量约 10 MB，子集约 460 KB）。

产物：work/trans/subset_chars.txt

随后用 fontTools 生成子集字体：
    pyftsubset NotoSansSC-Regular.otf \
        --text-file=work/trans/subset_chars.txt \
        --output-file=font.otf --flavor=woff2=false

用法：
    python make_charset.py
"""

import json
import os

from _env import TRANS

trans = json.load(open(os.path.join(TRANS, "translations.json"), encoding="utf-8"))

chars = {chr(i) for i in range(32, 127)}
chars.update("，。！？：；、（）“”‘’《》【】…—·「」『』￥％＃＠＆＊＋－＝／＼｜～０１２３４５６７８９")
for r in trans["rows"]:
    chars.update(r["zh"])

out = "".join(sorted(chars))
path = os.path.join(TRANS, "subset_chars.txt")
open(path, "w", encoding="utf-8").write(out)
print("唯一字符", len(chars), "->", path)
