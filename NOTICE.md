# 许可与第三方组件说明

## 本项目的许可

| 范围 | 许可 | 说明 |
| --- | --- | --- |
| 程序代码 `plugin/`、`scripts/`、`installer/` | [MIT](LICENSE) | 可自由使用、修改、再分发，保留版权声明即可 |
| 翻译文本 `plugin/assets/*.json`、文档文案 | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh) | 署名 + 非商业性使用 + 相同方式共享 |

译文是对原作文本的中文再表达，因此单独采用更严格的知识共享许可：
你可以转载、改编，但需注明出处、不得用于商业目的，并以相同许可发布。

## 分发包中包含的第三方组件

发布包（Release 附件）为了让补丁能在游戏目录里直接运行，打包了以下组件。
它们不由本项目编写，版权归各自作者所有：

| 组件 | 许可 | 项目主页 |
| --- | --- | --- |
| BepInEx 6（IL2CPP 构建） | LGPL-2.1 | <https://github.com/BepInEx/BepInEx> |
| Unity Doorstop（`winhttp.dll`、`doorstop_config.ini`） | LGPL-2.1 | <https://github.com/NeighTools/UnityDoorstop> |
| .NET 6 运行时（`dotnet/` 目录） | MIT | <https://github.com/dotnet/runtime> |
| Harmony（`0Harmony.dll`） | MIT | <https://github.com/pardeike/Harmony> |
| Il2CppInterop / Cpp2IL | MIT | <https://github.com/BepInEx/Il2CppInterop> |
| Noto Sans SC 子集（`font.otf`） | SIL OFL 1.1 | <https://github.com/notofonts/noto-cjk> |

BepInEx 与 Unity Doorstop 采用 LGPL-2.1：本仓库不修改其源码，仅按原样随包分发，
对应源码可从上面链接获取。若你重新分发本补丁，请同样保留这些组件与其许可声明。

字体子集的许可见发布包内的 `字体许可-OFL.txt`（Noto Sans SC / SIL Open Font License 1.1）。

## 关于游戏本体

**本仓库和发布包都不包含任何《Twilight Struggle》游戏本体文件。**

- 仓库中不含游戏的 `resources.assets`、`sharedassets*.assets`、`level0..3`、
  `Assembly-CSharp.dll` 等任何资源或程序集；
- 补丁在运行时读取你本机已安装的游戏，仅替换显示文本、注入中文字体；
- 制作汉化时用于解析的中间产物（`work/` 目录）同样未纳入版本控制。

使用前请确认你已通过 Steam 等正规渠道合法拥有《Twilight Struggle》。
《Twilight Struggle》是 GMT Games 的商标，电子版由 Playdek 开发发行。

## 致谢

- 旧版「冷战热斗 GKChP 汉化测试版（20200429）」提供了术语与部分措辞参考。
- BepInEx 社区提供了 IL2CPP 运行时插件框架与互操作层。
- Noto Sans SC 提供了中文字形。
