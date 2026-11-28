"""从游戏的 resources.assets 导出全部 TextAsset 文本。

i18n 表（TS_Strings、TS_Cards 等）在 Unity 里以 TextAsset 形式存在，
导出到 work/i18n/<资源名>.txt 后再由 make_chunks.py 解析。

用法：
    python dump_textassets.py
"""

import os

import UnityPy

from _env import I18N, game_data

out = I18N
os.makedirs(out, exist_ok=True)

env = UnityPy.load(os.path.join(game_data(), "resources.assets"))
for obj in env.objects:
    if obj.type.name != "TextAsset":
        continue
    data = obj.read()
    name = data.m_Name
    script = data.m_Script
    if isinstance(script, str):
        script = script.encode("utf-8", "surrogateescape")
    path = os.path.join(out, name + ".txt")
    with open(path, "wb") as f:
        f.write(script)
    print(name, len(script), "->", path)
