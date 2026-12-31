# travel-route-optimizer

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

一个面向 AI Agent 的**多式联运高性价比出行路线规划 Skill**（含可运行的帕累托评估与反负优化脚本）。  
A methodology-first **multi-modal travel route optimization skill** for AI Agents, complete with a full-chain cost/time evaluator and anti-negative-optimization pruning script.

> **核心理念 / Core Philosophy**:  
> 本 Skill **只沉淀可复用的搜索方法、空间几何推理与风控规则**，绝不硬编码具体车次、航班号、单线票价或过期优惠日期——所有行程均须基于**实时数据**核验。  
> This skill teaches agents **how to find** optimal routes using general frameworks and live verification—never hardcoded itineraries, fares, or stale promo dates.

---

## ✨ 核心特性 / Key Features

- **空间几何先行（Corridor-First Geometry）**  
  先看地图方位、省界廊道、绕行大圈与定向长途汽车站，避免只按行政隶属查票导致的绕路和高换乘（支持识别**过路乡镇下客点**与**铁路绕大圈的弦长切角站 + 跨省站点巴士**）。
- **五档距离路由矩阵（Distance-Tier Routing Engine）**  
  按 `<200 km`、`200–500 km`、`500–1,000 km`、`1,000–1,600 km`、`>1,600 km` 动态设置换乘上限与主推交通层级，并内嵌**跳板机场盈利不等式**与**三大反转触发器**（同行人数、大件行李/冬装、淡旺季倒挂）。
- **6 层全模式覆盖（6-Tier Candidate Matrix）**  
  直达基准 · 定制/站点巴士小程序双档票价（促销档 vs 常规档） · 过路下客与弦长切角巴士 · 干支联运（机场群 + 非省会客运支线 + 经停低折航班 + 航司次卡/随心飞 + 高铁/普速双轨收尾 + 同站共站枢纽 + 日座夜卧） · 共享顺风车 / 异地调车 / 跨城轨交 / 公益慢火车 / 夜航客滚船（含线下窗口折扣与指定免费接驳站） · 末端接驳。
- **全链路隐性成本与风险审计（Full-Chain Accounting & Red Lines）**  
  - 实时机建燃油税费（含双段非联程双倍税费提醒）
  - 廉航手提行李与冬季厚衣超规风控
  - **早班（`<08:30`）/ 深夜（`>22:30`）首末班轨交可达性自动告警**（`off_hours_warnings`）
  - 过夜卧铺/夜航住宿抵扣（`lodging_saving_cny`）与多人共享成本分摊（`shared_cost`）
  - 高原目的地隐性高反风险成本、超长途硬座疲劳预警、封闭式景区内部必花接驳费
  - 短视频/社媒“裸价攻略”**7 点去水分核查单**
- **防过拟合维护准则（Anti-Overfitting Maintenance Rules）**  
  `SKILL.md` 内置维护红线，确保后续任何 Agent 迭代扩展时都只抽象方法论、不塞入具体路线答案。

---

## 📊 实测前后对比 / Real-World Benchmark Snapshots

> 以下为使用本 Skill（配合实时检索与 `evaluate_routes.py` 全链路核算）完成的 **历史实测对照快照**，仅用于展示不同距离、地形与中转策略下的真实省钱、减距与避坑效果。**所有具体车次与票价均未写入 `SKILL.md`，实际出行请务必实时核验。**

| 路线（距离/地形） | 常规直达 / 常见搜法（基准） | 本 Skill 优化方案（中转与模式差异） | 省钱 / 减距 / 换乘优化效果 |
| :--- | :--- | :--- | :--- |
| **深圳 → 万载黄茅镇**<br>`~800 km` 湘赣交界乡镇 | 按行政隶属走：高铁→宜春→万载→黄茅 **¥571**（若按普通算法拆长沙多段需 **4 次换乘**） | 空间廊道先行：过夜硬座→长沙站→定向汽车东站→万载过路大巴黄茅下 **约 ¥182** | **省 ¥389（-68%）**；换乘由 **4+ 次压至 2 次** |
| **青岛 → 大连**<br>直线 `~350–400 km` / 绕陆 `1,000+ km` | 绕陆高铁（经天津西）约 **¥550–637**、陆路 `1,000+ km`；稳妥直飞 **¥381** | 铁海夜航：城际→烟台→夜航客滚船卧铺（抵 1 晚住宿）**票面 ¥285–292 / 净 ¥185–192** | **比绕陆少走 600–1,000 km**；净价**比直飞省 ¥189–196**、比绕陆高铁省 **¥358+** |
| **上海 → 哈尔滨**<br>`~2,200 km` 冰雪季 | 旺季直飞 **¥1,327–1,475**；直达高铁 **¥1,188 / 11.82 h** | 一机到底经停低折 **¥617 / 9.83 h**；沈阳/长春跳板+普速硬座 **¥592–677.5**；`Z172` 硬座 **¥279.5**（硬卧净 **¥366**） | 经停**省 ¥710–858**；跳板**省 ¥650–883**；普速**省 ¥961–1,109** |

### 顺带纠偏了多少“网红省钱攻略”水分？
- **机场→火车站虚假打车价**：某爆款推“飞湛江吴川+火车 432 元”（写打车 40 元），实际公路距 **55–60 km、打车需 ¥140–160** + 漏算机建燃油 ¥200，补齐后约 **¥730–760** 且 2h 换乘风险高。
- **跨站拼票伪省钱**：某高赞推“西安→南京普速 + 南京南高铁 227 元”（需跨城转站、耗时 16h+），实际比直达 `K468` 硬座（**¥179.5**）更贵更折腾。
- **漏税费 / 旧车次 / 偷换席别**：自动识别并重算社媒裸票（漏算机建燃油与托运行李）、剔除已停运/升级旧车次、区分夜动车“二等座低价”与“卧铺价”。

*Note for English readers*: Highlighted across 3 strongest benchmark corridors (border township, strait crossing, and peak-season long-haul), the skill cuts door-to-door net costs by **50%–75%** (saving **¥189 to ¥1,109** per single trip), slashes transfers from **4+ to 2**, and avoids **600–1,000 km** overland detours—while catching hidden taxes, early-morning metro gaps, and LCC winter baggage traps.

---

## 📁 目录结构 / Repository Structure

```text
travel-route-optimizer/
├── SKILL.md                        # 核心工作流、6 层搜索矩阵、防过拟合维护准则
├── references/
│   ├── alternative-modes.md        # 多模式进阶机制、跳板不等式与 7 点避坑核查
│   └── data-sources.md             # 实时数据源入口、回退搜索模板与默认时间缓冲
├── scripts/
│   └── evaluate_routes.py          # 全链路算账、过夜抵扣、多人分摊、首末班告警与帕累托剪枝脚本
├── examples/
│   └── sample_routes.json          # 完全虚构的 City A → City B 演示输入（一键跑通体验）
├── LICENSE                         # MIT License
└── README.md
```

---

## 🚀 安装与使用 / Installation & Usage

### 1. 作为 Agent Skill 安装

将本仓库克隆到你的 Agent 技能目录即可（兼容 Antigravity、Claude Code、Codex、OpenCode 等支持 `SKILL.md` 规范的工具）：

```bash
# 通用方式：克隆到你的 skills 目录
git clone https://github.com/yyyyyyaaa/travel-route-optimizer.git
```

常见目录参考：
- **工作区本地 Skill**：`<project>/SKILLS/travel-route-optimizer` 或 `<project>/.claude/skills/travel-route-optimizer`
- **全局 Skill**（按你的客户端文档放置，例如 `~/.agents/skills/`、`~/.claude/skills/` 或对应插件目录）

安装后，直接向你的 Agent 提问即可触发：
- *“帮我规划从 A 市到 B 县最划算的路线，1 个人预算优先，能接受过夜卧铺。”*
- *“4 个人周末去 X 地玩，对比高铁、特价机票和异地顺风租车。”*
- *“这条网红省钱攻略宣称只要 XX 元，帮我核算真实门到门总价有没有漏算隐性费用。”*

### 2. 独立运行评估脚本

无需任何第三方依赖（仅需 Python 3.8+），可用虚构示例直接测试：

```bash
python scripts/evaluate_routes.py examples/sample_routes.json
```

脚本自动输出 JSON 结果，包含：
- `recommendations`：`cheapest`（最省钱）、`fastest`（最省时）、`best_value`（综合性价比最高）
- `pareto_frontier`：全部非支配候选方案及广义成本分（`C = effective_price + alpha * T + transfer_penalty`）
- `pruned_routes`：被剪枝的负优化方案及原因
- `off_hours_warnings`：早班 `<08:30` 航班或 `22:30–05:30` 到站仍配日间低价地铁/公交的自动告警
- `transfer_warning`：超出距离推荐换乘上限时的反查提示

#### 输入 JSON 可选高级字段
- 顶层：`distance_km`（自动决定推荐换乘上限）、`alpha`（时间价值元/小时，默认 `30`）、`passengers`（同行人数，默认 `1`）、`stopover_mode`（是否允许顺路停留多玩一城，默认 `false`）
- 路线级：`is_direct_baseline`、`lodging_saving_cny`（过夜省住宿抵扣）、`allow_stopover`
- 航段/车次级：`depart_time` / `arrive_time`（`HH:MM`，用于首末班校验）、`shared_cost`（按 `passengers` 均摊）、`cross_station_transfer`、`verified_open_transit`（已核实通宵营业时跳过告警）

---

## ⚠️ 重要声明 / Disclaimer

- **实时核验**：本 Skill 不提供实时票务 API 或余票担保；所有车次、航班、燃油附加费、门票与优惠政策均须在官方平台（如铁路 12306、航司官网、正规客运小程序及地图软件）实时核实。
- **合规安全**：仅支持持证运营交通工具与正规平台，**严禁**推荐无资质“黑车”或旺季高风险“买短补长”。
- **输出格式**：默认输出精简 **3 节决策报告**（廊道与模式覆盖摘要 / TOP 推荐方案表 / 核验渠道与风险红线），把复杂的剪枝与敏感性测算留在后台。

---

## 🤝 贡献与维护 / Contributing

欢迎提交 PR 或 Issue 补充**通用的**交通发现思路、平台类型或避坑模式。  
提交前请阅读 `SKILL.md` 中的 **`Maintenance Rules (Prevent Overfitting)`**：**不要**在文档中硬编码具体车次、航班号、单线票价或有时效性的促销日期。

## 📄 License

[MIT License](LICENSE) © 2026 yyyyyyaaa
