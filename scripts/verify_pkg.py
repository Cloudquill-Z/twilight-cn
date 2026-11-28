"""校验发布包：译文条数、ui_extra 关键项、字体体积、zip 哈希。

用法：
    python verify_pkg.py <解包后的补丁目录> [zip 路径]

例如：
    python verify_pkg.py work/ziptest/冷战热斗汉化补丁v1.0 dist/冷战热斗汉化补丁v1.0.zip
"""

import hashlib
import json
import os
import sys

PLUGIN_SUB = os.path.join("BepInEx", "plugins", "TwilightCN")


def main(argv):
    if not argv:
        print(__doc__)
        return 2

    pkg = argv[0]
    files_dir = os.path.join(pkg, PLUGIN_SUB)

    ui = json.load(open(os.path.join(files_dir, "ui_extra.json"), encoding="utf-8"))
    tr = json.load(open(os.path.join(files_dir, "translations.json"), encoding="utf-8"))

    print("ui_extra 词条", len(ui),
          "含 TUTORIAL:", "TUTORIAL" in ui,
          "含 CARD GALLERY:", "CARD GALLERY" in ui)
    print("translations rows", len(tr["rows"]), "by_key", len(tr["by_key"]))
    print("font 字节", os.path.getsize(os.path.join(files_dir, "font.otf")))

    if len(argv) > 1:
        z = argv[1]
        digest = hashlib.sha256(open(z, "rb").read()).hexdigest().upper()
        print("zip SHA-256", digest)
        print("zip 字节", os.path.getsize(z))

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
