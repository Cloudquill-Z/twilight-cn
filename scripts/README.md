# 处理流程脚本

这些脚本记录了本项目从「读取游戏原文」到「产出汉化包」的完整流程。
它们不属于最终分发的补丁内容，只在制作汉化时使用。

## 环境要求

- Windows（需要读取 Steam 注册表定位游戏目录）
- Python 3.9+
- 依赖：`pip install -r requirements.txt`
- 游戏目录通过环境变量 `TS_GAME_DIR` 指定；未设置时脚本会按 Steam 注册表与默认路径自动探测：

```bat
set TS_GAME_DIR=C:\Program Files (x86)\Steam\steamapps\common\Twilight Struggle
```

## 流程

```
                 ┌─ dump_textassets.py ─┐
游戏安装目录 ────┤                      ├─ work/i18n/*.txt
                 └─（resources.assets）─┘
                             │
                             ▼
                     make_chunks.py ──► work/trans/entries.json  +  chunks/
                             │
                             ▼
                     make_small.py  ──► work/trans/small/*.json
                             │
                             ▼
                     make_tasks.py  ──► work/trans/tasks/*.json
                             │
                     （逐批翻译，译文写入 work/trans/out/<任务名>.zh.json）
                             │
                             ▼
                     merge_trans.py ──► work/trans/translations.json
                             │
                             ▼
                   validate_trans.py / progress.py（校验与进度）
                             │
                             ▼
                     make_charset.py ──► work/trans/subset_chars.txt
                             │
                             ▼
              pyftsubset（fontTools）──► plugin 用的 font.otf 子集
                             │
                             ▼
                   编译插件 → 组装发布包 → verify_pkg.py
```

## 脚本说明

| 脚本 | 作用 |
| --- | --- |
| `dump_textassets.py` | 从 `resources.assets` 导出所有 TextAsset（i18n 表）到 `work/i18n/` |
| `parse_i18n.py` | 探查 i18n 表的表头与列结构，游戏更新后先用它确认结构没变 |
| `make_chunks.py` | 把各张表展开成条目列表 `entries.json`，并按体积切块 |
| `make_small.py` | 按菜单 / 对局内 / 卡名 / 卡牌效果 / 教程分组细分 |
| `make_tasks.py` | 合并成按字符数均衡的翻译任务 |
| `merge_trans.py` | 汇总所有批次译文，生成 `translations.json`（`by_key` + `rows`） |
| `validate_trans.py` | 校验条数、缺失、富文本标签、占位符与漏译 |
| `progress.py` | 按表统计翻译进度 |
| `make_charset.py` | 生成字体子集所需的字符集 |
| `extract_tutorial_en.py` | 从教程资源包中扫出候选英文长句 |
| `verify_pkg.py` | 校验发布包的译文条数、字体体积与 zip 哈希 |

## 说明

- 地图国家名、HUD 标签等 `ui_extra.json` 里的词条，来自插件 debug 版本在运行时
  导出的一次 UI 文本快照，再逐条人工核对；该快照文件较大且依赖具体运行环境，
  因此没有随仓库提供。
- `work/` 目录（解包资源、译文批次、字体子集中间产物）不纳入版本控制：
  它含游戏原始文本，也不适合公开分发。
- 本项目不包含、也不需要分发任何游戏本体文件；脚本只读取你本机已购买安装的游戏。
