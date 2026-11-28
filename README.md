# 冷战热斗（Twilight Struggle）简体中文汉化补丁

> Steam 版《Twilight Struggle》的运行时汉化补丁。
> 基于 BepInEx 6 + Harmony，在游戏运行时替换界面与卡牌文本、注入中文字体，
> **不修改游戏任何原始资源文件**。

- **补丁版本**：v1.0
- **适用游戏版本**：Steam 正式版 `1.4.11.167`（Unity 6000.0.58f2 / IL2CPP）
- **译文规模**：1208 条 i18n 词条 + 地图国家名 / HUD 等补充词条
- **中文字体**：Noto Sans SC 子集（SIL OFL 1.1，约 460 KB）

---

## 汉化范围

| 已汉化 | 说明 |
| --- | --- |
| 主菜单 / 设置 | 离线、在线、设置项全部中文化 |
| 离线与在线界面 | 对局大厅、房间、玩家资料 |
| 地图 | 国家名、地区名、影响力相关标注 |
| 对局 HUD | 回合、行动点、计分、提示条 |
| 卡牌 | 卡牌名称与卡牌效果文本 |
| 规则书 / 教程框架 | 规则文本与教程标题、提示 |
| 成就 / 个人资料 | 成就名称与描述 |

## 下载与安装

到 [Releases](../../releases/latest) 页面下载最新的 `twilight-cn-v1.0.0.zip`。

1. 关闭游戏和 Steam（至少先关闭游戏）。
2. 解压压缩包，双击 **`安装汉化.bat`**。
   - 出现用户账户控制（UAC）提示时选择「是」。
   - 安装程序会自动从 Steam 注册表和常见路径查找游戏目录；
     找不到时会提示你粘贴游戏安装目录（含 `TwilightStruggle.exe` 的文件夹）。
3. 启动游戏。**第一次启动会慢 1–2 分钟**——BepInEx 需要生成 IL2CPP
   中间程序集，请耐心等待，不要重复点击。
4. 进入游戏应为中文界面。

如果仍是英文，请查看游戏目录下的 `BepInEx\LogOutput.log`，搜索
`[TwilightCN] translations loaded`：

```
[TwilightCN] translations loaded: keys=1208 en=1208 rows=1208
[TwilightCN] Harmony localization patch applied
```

> 安装程序会向游戏目录写入 BepInEx 框架（`BepInEx`、`dotnet`、`winhttp.dll`、
> `doorstop_config.ini` 等）。若检测到你已安装其他 BepInEx 组件，会先把原文件
> 备份到游戏目录下的 `TwilightCN_backup_时间戳` 文件夹，卸载时还原。

## 卸载

1. 关闭游戏。
2. 双击 **`卸载汉化.bat`**（需要管理员权限）。

卸载程序只会删除本补丁添加的文件；若安装时备份过旧 BepInEx，会一并还原。

## 已知限制

- 教程中的部分动态提示、少量成就描述、卡牌图鉴顶部的
  `EARLY WAR / MID WAR / LATE WAR` 标签，以及地图上巨型的 `U.S.A. / U.S.S.R.`
  装饰字仍是英文——这些内容以图片或预烘焙形式存在，本补丁未做图片重绘。
- 游戏大版本更新后，若 BepInEx 或插件失效，需要等待补丁更新。
  遇到这种情况：先运行 `卸载汉化.bat`，再重新安装新版补丁。
- 中文文本由人工与语言模型协作翻译，术语参考了旧版汉化。发现漏译、错译或
  术语不统一，欢迎提 [Issue](../../issues)。

## 实现原理

插件在游戏运行时完成三件事，因此不需要改动任何游戏资源：

1. **按 key 替换**——Harmony 拦截游戏的 `LocalizationService.GetTextByKey`，
   命中 `translations.json` 的 `by_key` 表就返回中文。
2. **按原文替换**——拦截 `TMP_Text.set_text` 与 `UI.Text.set_text`，
   用英文原文去 `rows` 表里查对应中文；未命中的文本由一个每秒扫描活跃
   `TMP_Text` / `UI.Text` 组件的补丁兜底。
3. **字体注入**——用随包的 `font.otf` 创建 `TMP_FontAsset`，加入
   `TMP_Settings.fallbackFontAssets` 以及所有现存字体资产的 fallback 列表，
   使所有文本（包括未预置中文字形的）都能正常显示中文。

## 仓库结构

```
.
├── plugin/                      插件源码（C# / .NET 6）
│   ├── Plugin.cs                翻译替换与字体注入的主体逻辑
│   ├── TwilightCN.csproj        构建配置（引用游戏目录下的 BepInEx 程序集）
│   └── assets/
│       ├── translations.json    1208 条 i18n 译文（by_key + rows）
│       └── ui_extra.json        地图国家名 / HUD / 教程等补充词条
├── installer/                   随补丁分发的安装卸载脚本与说明
│   ├── 安装汉化.bat / 卸载汉化.bat
│   ├── install.ps1 / uninstall.ps1
│   ├── 汉化说明.txt
│   ├── 字体许可-OFL.txt
│   └── changelog.txt            BepInEx 6 的发行说明（随 BepInEx 一起分发，非本项目变更日志）
├── scripts/                     制作汉化用的处理流程脚本（Python）
│   └── README.md                流程说明与脚本清单
├── LICENSE                      程序代码的 MIT 许可
├── NOTICE.md                    译文许可、第三方组件与免责声明
└── .gitignore
```

> 仓库只有源码与译文，**不含任何游戏本体文件**。
> 解包的游戏资源、第三方工具链与打包中间产物都在 `.gitignore` 中排除。

## 从源码构建

需要 .NET 6 SDK。所有程序集引用都来自你本机已安装的游戏：

```
<游戏目录>\BepInEx\core\      BepInEx 6 运行时程序集
<游戏目录>\BepInEx\interop\   IL2CPP 互操作程序集（首次启动游戏时由 BepInEx 生成）
```

因此请先安装一次补丁（或任意 BepInEx 6 构建）并启动游戏，再编译：

```bat
git clone https://github.com/Cloudquill-Z/twilight-cn.git
cd twilight-cn

dotnet build plugin\TwilightCN.csproj -c Release
```

Steam 装在别处时，指定游戏目录：

```bat
dotnet build plugin\TwilightCN.csproj -c Release -p:GameDir="D:\Steam\steamapps\common\Twilight Struggle"
```

产物为 `plugin\bin\Release\net6.0\TwilightCN.dll`，连同 `assets\` 下的两个 JSON
一起放进 `<游戏目录>\BepInEx\plugins\TwilightCN\` 即可。

### 组装发布包

发布包 = 本仓库的 `installer/` 脚本 + 本插件 + 第三方运行时，按下列结构拼装：

```
twilight-cn-v1.0.0\
├── BepInEx\core\        BepInEx 6 IL2CPP 构建（未改动）
├── BepInEx\plugins\TwilightCN\
│   ├── TwilightCN.dll        由上面构建得到
│   ├── translations.json     来自 plugin/assets/
│   ├── ui_extra.json         来自 plugin/assets/
│   └── font.otf              Noto Sans SC 子集，字符集见 scripts/make_charset.py
├── dotnet\              .NET 6 运行时
├── winhttp.dll          Unity Doorstop
├── doorstop_config.ini
└── …安装脚本与说明，来自 installer/
```

打包后可用 `python scripts/verify_pkg.py <解包目录> <zip 路径>` 核对译文条数、
字体体积与 zip 哈希。

## 许可

- 程序代码：MIT，见 [LICENSE](LICENSE)
- 翻译文本：CC BY-NC-SA 4.0
- 第三方组件与免责声明：见 [NOTICE.md](NOTICE.md)

## 免责声明

本仓库与发布包**不包含《Twilight Struggle》游戏本体或其任何资源文件**。
使用前请确认你已通过 Steam 等正规渠道合法拥有该游戏。
《Twilight Struggle》为 GMT Games 的商标，电子版由 Playdek 开发发行。
本补丁为非官方民间汉化，与上述公司无关。如有侵权请联系删除。

## 致谢

- 旧版「冷战热斗 GKChP 汉化测试版（20200429）」提供了术语与部分措辞参考
- [BepInEx](https://github.com/BepInEx/BepInEx) 提供 IL2CPP 运行时插件框架
- [Noto Sans SC](https://github.com/notofonts/noto-cjk) 提供中文字形
