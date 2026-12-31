# dream_game

> **《从武侠打到封神》**（工作暂定名，曾用名《十八岁的江湖》）—— 开源武侠 MMORPG 实验项目：从纯武侠的人间，一路打上天门，走进封神神话位面。

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Pre--production-orange.svg)](#roadmap)

## 这是什么

2026 年，36 岁的普通打工人林越，在雨夜打开十八年前没打完的旧端游《故梦》，穿进纯武侠位面「九野」。这里的武学顶点叫「陆地神仙」，可天门早被上界封死；他骑着白马「照夜」、马踏江湖、点亮心火，一路打上天门——门后，是正在等他的封神位面。

- **类型**：MMO 即时战斗 + 放置挂机（移动端 / 小游戏优先，Web 原型起步）
- **双位面**：人间·九野（纯武侠，上限陆地神仙）→ **天门** → 上界·三界（封神位面，续写《封神之启缘》）
- **移动**：人间骑马（经典名马：照夜玉狮子等），天上御剑 / 法宝飞行；飞升后不可自由下凡，商业版规划用限时道具「思凡令」下界
- **门派**：创角只选男女形象；主线拜师少林 / 武当 / 峨眉，后续开放丐帮 / 唐门 / 五毒；青崖剑宗等自创门派作为隐世支线
- **主题**：怀旧、少年气、马踏江湖——**凡人的终点，是神话的起点。**

完整世界观：[H5 手机阅读版](https://yangshengjie2027.github.io/dream_game/h5/worldview-v4.html) · [文档中心](https://yangshengjie2027.github.io/dream_game/) · [md 原稿](docs/design/worldview-v4.md)。

## 文档规范

- 所有策划案（世界观、系统、剧情、美术、数值、Demo 设计等）都保留 **md 原稿**（`docs/design/`），并同步生成 **H5 版本**（`docs/h5/`）——H5 为手机阅读版，内容以 md 为准。
- 每次修改 md 后运行：`python3 tools/build_h5.py docs/design/<文件名>.md`，把 md 与 H5 一起提交。
- 文档中心（手机可看）：<https://yangshengjie2027.github.io/dream_game/>（入口 `docs/index.html`）。

## 开源说明

项目现阶段开放开源，用于社区共同开发与早期验证；**未来商业化版本可能闭源**，已发布的开源版本继续遵循 [Apache-2.0](LICENSE) 许可。外部贡献的安排（如 CLA）将在开放贡献前明确并写入 CONTRIBUTING。

- 所有美术、文案、设定均为原创或使用公版元素；不使用第三方 IP 的素材与专有名词。
- 商业版中的付费设计（如「思凡令」）仅存在于设计文档，当前开源版本不包含支付与充值功能。

## Roadmap

- [x] 世界观 v4（双位面、开局天门、坐骑/飞行、创角与门派）
- [ ] 一页 GDD 与 Demo 范围定稿
- [ ] 技术选型与服务端架构设计（双位面、坐骑/飞行、思凡令、门派/流派）
- [ ] Demo 第一章《归云镇·白马》
- [ ] 美术风格样张与资产规范
- [ ] 社区协作规范（CONTRIBUTING / CLA）

## 仓库结构

```text
dream_game/
├── README.md
├── LICENSE
├── art/
│   ├── README.md
│   ├── maps/            # 地图场景
│   ├── ui/              # UI
│   ├── characters/      # 角色
│   └── animations/      # 动画
├── docs/
│   ├── index.html       # H5 文档中心
│   ├── design/          # 策划案 md 原稿（世界观、GDD、系统设计等）
│   └── h5/              # 策划案 H5 同步版（手机可看）
├── tools/
│   └── build_h5.py      # md → H5 生成脚本
└── ...
```

## 参与

项目处于立项阶段，欢迎关注与讨论；具体协作方式（Issue 模板、开发指南、贡献者协议）会随开发启动逐步补充。

## License

[Apache-2.0](LICENSE)
