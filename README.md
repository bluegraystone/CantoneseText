# CantoneseText · 粤声

Windows 本地普通话与粤语双向翻译。输入文字或 WAV，可查看、修改译文，生成目标语言的语音，分别保存 TXT 和 WAV。

| 你要做什么 | 从这里开始 |
|---|---|
| 第一次使用，翻译或制作配音 | [用户操作指南](docs/USER.md) |
| 部署、调用接口、替换模型或排查环境 | [开发者指南](docs/DEVELOPER.md) |
| 由开发 Agent 接手、测试、打包 | [Agent 交接与验收](AGENTS.md) |
| 核对历史版本和验证范围 | [更新记录](CHANGELOG.md) |

## 先确定拿到的是什么

| 手上的文件 | 下一步 |
|---|---|
| 已装好引擎的整套目录 | 双击 `Dual/Start.cmd`，首次使用选“引擎默认声音” |
| 双向翻译交付 ZIP | 解压出的 `Dual` 文件夹与引擎根目录的 `env.cmd` 同级。含双向翻译模型，仍需要语音引擎 |
| GitHub 源码 | 先按开发者指南恢复运行环境、听写和翻译资源。仓库不含模型权重 |
| 原有 Bridge 0.1 集成 | 继续用 [Bridge 文档](bridge/README.md) 和 [原接口](bridge/API.md)，迁移前核对差异 |

推荐入口是 **Dual**。根目录的 `Start.cmd` 启动旧配音工具，`Train.cmd` 单独启动训练页面。Dual 和 Bridge 都使用本机 17861 端口，请先关掉其中一个再启动另一个。

基于 [a16eae2](https://github.com/bluegraystone/CantoneseText/commit/a16eae2) 整理。已验证开发机四条短句路径。长文质量、客户设备和全新系统部署仍需单独验收。
