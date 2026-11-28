"""公共路径解析：仓库根目录、中间目录、游戏安装目录。

所有脚本都从这里取路径，源码里不写死本机绝对路径。

游戏目录的确定顺序：
    1. 环境变量 ``TS_GAME_DIR``（指向包含 TwilightStruggle.exe 的文件夹）
    2. 注册表 HKCU\\Software\\Valve\\Steam 中的 SteamPath 及 libraryfolders.vdf
    3. 两个常见的默认安装路径

只有真正需要读取游戏资源的脚本才会调用 :func:`game_dir` / :func:`game_data`，
所以没装游戏时其余脚本仍可正常导入。
"""

import os

# 仓库根目录（scripts/ 的上一级）
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 中间目录：解包结果与译文批次，均在 .gitignore 中排除
WORK = os.path.join(ROOT, "work")
I18N = os.path.join(WORK, "i18n")
TRANS = os.path.join(WORK, "trans")

# 插件随包资源
PLUGIN_DIR = os.path.join(ROOT, "plugin")
PLUGIN_ASSETS = os.path.join(PLUGIN_DIR, "assets")

GAME_NAME = "Twilight Struggle"
GAME_EXE = "TwilightStruggle.exe"
GAME_DATA_DIR = "TwilightStruggle_Data"

DEFAULT_GAME_PATHS = (
    r"C:\Program Files (x86)\Steam\steamapps\common\\" + GAME_NAME,
    r"C:\Program Files\Steam\steamapps\common\\" + GAME_NAME,
)


def _steam_libraries():
    """从注册表与 libraryfolders.vdf 推测 Steam 库目录列表。"""
    try:
        import winreg
    except ImportError:  # 非 Windows 平台
        return []

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            steam = winreg.QueryValueEx(key, "SteamPath")[0]
    except OSError:
        return []

    libs = [steam]
    vdf = os.path.join(steam, "steamapps", "libraryfolders.vdf")
    if os.path.exists(vdf):
        with open(vdf, encoding="utf-8", errors="ignore") as f:
            for line in f:
                if '"path"' not in line:
                    continue
                parts = line.split('"')
                if len(parts) >= 4:
                    libs.append(parts[3].replace("\\\\", "\\"))
    return libs


def game_dir():
    """返回游戏安装目录；找不到时给出明确提示后退出。"""
    env = os.environ.get("TS_GAME_DIR")
    candidates = ([env] if env else []) + [
        os.path.join(lib, "steamapps", "common", GAME_NAME)
        for lib in _steam_libraries()
    ] + list(DEFAULT_GAME_PATHS)

    for cand in candidates:
        if os.path.exists(os.path.join(cand, GAME_EXE)):
            return cand

    raise SystemExit(
        "未找到游戏目录。请设置环境变量 TS_GAME_DIR 指向包含 "
        f"{GAME_EXE} 的文件夹，例如：\n"
        r'    set TS_GAME_DIR=C:\Program Files (x86)\Steam\steamapps\common\Twilight Struggle'
    )


def game_data():
    """返回游戏的 *\\TwilightStruggle_Data 目录（存放 resources.assets）。"""
    return os.path.join(game_dir(), GAME_DATA_DIR)
