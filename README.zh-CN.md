<div align="center">

# Lyu Bingrong · 吕炳荣

<picture>
  <source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="./assets/hero_tagline_mobile_dark.svg?v=3">
  <source media="(max-width: 480px)" srcset="./assets/hero_tagline_mobile_light.svg?v=3">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero_tagline_dark.svg?v=3">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero_tagline_light.svg?v=3">
  <img src="./assets/hero_tagline_light.svg?v=3" alt="AI Evaluation · Agent Infrastructure · Open Source" />
</picture>

<p><a href="./README.md">English</a> · <strong>简体中文</strong></p>

<p>
  中北大学软件工程专业毕业，聚焦 <strong>大模型评测</strong>、<strong>智能体基础设施</strong> 与 <strong>开源工程</strong>。<br />
  <strong>Clawd on Desk</strong> 维护者、<strong>relaypass</strong> 作者，曾任 <strong>北京智源人工智能研究院（BAAI）</strong> 智能评测实习生。
</p>

<p>
  <a href="https://yoimiya66.github.io/"><img src="./assets/badges/portfolio-yoimiya66-github-io.svg" alt="个人主页" /></a>
  <a href="mailto:lyubingrong@foxmail.com"><img src="./assets/badges/email-lyubingrong-foxmail-com.svg" alt="邮箱" /></a>
  <a href="https://www.linkedin.com/in/%E7%82%B3%E8%8D%A3-%E5%90%95-3a13ab3a2/"><img src="./assets/badges/linkedin-lyu-bingrong.svg" alt="LinkedIn" /></a>
  <a href="https://www.kaggle.com/lvbingrong"><img src="./assets/badges/kaggle-lvbingrong.svg" alt="Kaggle" /></a>
</p>

</div>

## 代表作品

### Clawd on Desk · 开源维护者 · [GitHub](https://github.com/rullerzhou-afk/clawd-on-desk)

<div align="center">

<a href="https://github.com/rullerzhou-afk/clawd-on-desk">
  <img src="https://raw.githubusercontent.com/rullerzhou-afk/clawd-on-desk/main/assets/hero.gif" alt="Clawd on Desk 实时响应 AI 编程智能体状态" width="78%" />
</a>

<p>
  跨平台 Electron 像素桌宠，实时感知 <strong>Claude Code、Codex、Cursor、Copilot、Gemini</strong> 等 20+ AI 编程智能体状态。
</p>

<p>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk"><img src="https://flat.badgen.net/github/stars/rullerzhou-afk/clawd-on-desk?label=Stars&color=F7C948&labelColor=4B5563&icon=github" alt="GitHub stars" /></a>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk/forks"><img src="https://flat.badgen.net/github/forks/rullerzhou-afk/clawd-on-desk?label=Forks&color=58A6FF&labelColor=4B5563&icon=github" alt="GitHub forks" /></a>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk/pulls?q=is%3Apr+author%3AYOIMIYA66+is%3Amerged"><img src="./assets/badges/role-maintainer.svg" alt="Maintainer · 74 个已合并 PR" /></a>
</p>

</div>

**精选工程实现**

- **渲染与性能工程**（[PR #1256](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1256) · [PR #968](https://github.com/rullerzhou-afk/clawd-on-desk/pull/968) · [PR #1036](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1036)）— 通过事件委托、原位增量 DOM 更新、格式化器缓存与滚动感知渲染消除 372 格年度活跃网格的整表重建（配套 Electron 离屏布局回归测试）；同时统一表单、标签页与分段选择控件。
- **设置子页生命周期与过期响应防护**（[PR #1043](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1043) · [`a86f96e`](https://github.com/rullerzhou-afk/clawd-on-desk/commit/a86f96e6f4c44beb3c47b219aaee1c1b2ac6cd0c)）— 设计统一的设置子页生命周期，在局部渲染时保持键盘焦点与滚动位置，拦截过期异步响应覆盖最新周期选择，并补齐浏览器回归测试；入选 [XERJ Corpus Hub](https://hub.xerj.org/contributors/YOIMIYA66) 智能体参考语料。
- **Windows 原生进程祖先遍历与退避加固**（[PR #1440](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1440) · [PR #1438](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1438) · [PR #1442](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1442)）— 以有界的原生 Win32/NT 进程祖先链查询替代全机 WMI 枚举，并为 Windows Hook 快照路径引入按预算键隔离的失败退避机制。

### relaypass · 作者 · [GitHub](https://github.com/YOIMIYA66/relaypass)

中立的多 CLI 智能体委派、双向会话交接与机械安全门禁框架，统一调度 **11 款官方编程 CLI**（`claude`、`codex`、`copilot`、`cursor`、`gemini`、`qoder` 等），纯 Python 3.11+ 标准库、零第三方依赖（[PyPI](https://pypi.org/project/relaypass/) · [验收基准报告](https://github.com/YOIMIYA66/relaypass/blob/main/ACCEPTANCE.md) · [安全回滚](https://github.com/YOIMIYA66/relaypass/blob/main/ROLLBACK.md)）。

<p align="center">
  <a href="https://github.com/YOIMIYA66/relaypass/blob/main/docs/assets/workflow-zh-light.svg" title="查看完整技术架构图">
    <picture>
      <source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="./assets/relaypass_flow_mobile_zh_dark.svg">
      <source media="(max-width: 480px) and (prefers-color-scheme: light)" srcset="./assets/relaypass_flow_mobile_zh_light.svg">
      <source media="(max-width: 480px)" srcset="./assets/relaypass_flow_mobile_zh_light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="./assets/relaypass_flow_zh_dark.svg?v=2">
      <source media="(prefers-color-scheme: light)" srcset="./assets/relaypass_flow_zh_light.svg?v=2">
      <img src="./assets/relaypass_flow_zh_light.svg?v=2" alt="relaypass 简化协作闭环示意图" width="92%" />
    </picture>
  </a>
</p>

- **原生多轮会话恢复** — Agent 在需要澄清时通过 `NEED_INPUT` 暂停，收到回复后直接恢复原后端会话，无反代、无抓包、不丢上下文。
- **机械安全门禁与精准回滚** — 强制执行 `--allow`/`--deny` 编辑白名单、默认禁止改动 `HEAD`、审计日志 SHA-256 校验、独立 `--worktree` 隔离，以及保留无关工作区改动的按任务粒度 `revert`。
- **可组合工作流与完整 MCP** — 声明式 TOML DAG 编排、有界并发、15 工具 stdio MCP Server 与工作流检查点，以及带真实会话恢复验证的端到端验收测试。

## 开源影响力

> **GitHub Maintainer Advisory Network** · *受邀成员（一年任期）* — 由 GitHub 开源团队基于 Clawd on Desk 社区活跃度遴选进入私有邀请制维护者顾问网络，提前体验新工具并直接向产品团队反馈需求。

外部开源仓库累计 **79 个已合并 PR**：

| 仓库 | 角色 | 个人实际贡献 |
| :--- | :--- | :--- |
| [**rullerzhou-afk/clawd-on-desk**](https://github.com/rullerzhou-afk/clawd-on-desk) | 维&#8288;护&#8288;者 | [**74 个已合并 PR**](https://github.com/rullerzhou-afk/clawd-on-desk/pulls?q=is%3Apr+author%3AYOIMIYA66+is%3Amerged) — 设置架构、多 Agent Hook、Windows 原生稳定性与发版工程 |
| [**liuyunlin/cli-trainer**](https://github.com/liuyunlin/cli-trainer) | 核&#8288;心&#8288;贡&#8288;献&#8288;者 | [**13 次提交**](https://github.com/liuyunlin/cli-trainer/commits?author=YOIMIYA66) · [**3 个 PR**](https://github.com/liuyunlin/cli-trainer/pulls?q=is%3Apr+author%3AYOIMIYA66+is%3Amerged) — 百度飞桨 AI Studio 官方无代码微调 Skill（上传校验、实时日志、安全护栏） |
| [**XTLS/Xray-core**](https://github.com/XTLS/Xray-core) | 贡&#8288;献&#8288;者 | [**PR #7325**](https://github.com/XTLS/Xray-core/pull/7325) — 修复 Windows 下无 IPv6 网关或路由时 TUN 入站 IPv6 DNS 初始化报错 |
| [**2dust/v2rayN**](https://github.com/2dust/v2rayN) | 贡&#8288;献&#8288;者 | [**PR #10519**](https://github.com/2dust/v2rayN/pull/10519) — 为 `BindInterface` 新增 `AUTO` 选项并过滤非 IP NDIS 网络接口 |

## 评测与经历

### 北京智源人工智能研究院（BAAI）
**智能评测实习生** &nbsp;·&nbsp; `2024.11 – 2025.03` &nbsp;·&nbsp; *智能评测组*

- **匿名评测标注质量建模** — 参与设计大模型匿名对战评测的用户标注质量算法，识别低质与异常标注，保障人类偏好排名公正性。
- **大模型安全评测与对抗研究** — 系统开展大语言模型安全评测与对抗攻击测试，探索模型漏洞与鲁棒性边界。
- **主观评测基准设计** — 参与大模型主观评测方法论研讨、多维度打分标准、评测流程与标准测试用例建设。

### 百度飞桨领航团 · 中北大学
**领航团团长**（`2023.09 – 2026.06`）& **开发者生态贡献者** &nbsp;·&nbsp; [AI Studio 主页](https://aistudio.baidu.com/personalcenter/thirdview/4207625)

- 主导高校 CV 与大模型实操 Workshop（覆盖数百名开发者）；深度参与百度 AI Studio 官方无代码微调 Skill [`cli-trainer`](https://github.com/liuyunlin/cli-trainer) 研发（适配 `Cursor`、`Claude Code`、`Windsurf`）。

## 原创项目

| 项目 | 简介 | 技术栈 |
| :--- | :--- | :--- |
| [**aistudio-dataset-guard**](https://github.com/YOIMIYA66/aistudio-dataset-guard)（[PyPI](https://pypi.org/project/aistudio-dataset-guard/)） | 百度 AI Studio 数据集安全上传守卫 CLI、SDK 与 Skill：上传预检、Git LFS 防护、锁文件与 SHA-256 清理。 | `Python` · `CLI / SDK` |
| [**kaggle-solutions**](https://github.com/YOIMIYA66/kaggle-solutions) | 个人 Kaggle 铜牌方案仓库：可复现推理与 QR-SVD LoRA 压缩模块、单元测试、Notebook 与金牌思路复盘。 | `Python` · `PyTorch` |
| [**AI-Net-Guard**](https://github.com/YOIMIYA66/AI-Net-Guard) | 零常驻 Windows 11 内核级 WFP 静态防火墙与 DNS/IPv6/WebRTC 防泄漏护盾，服务 AI 工具与 TUN 代理。 | `PowerShell` · `C# WPF` |
| [**herdr-kanban**](https://github.com/YOIMIYA66/herdr-kanban) | Herdr Desktop 纯原生 GPUI 持久化任务看板与堆叠终端停靠栏（零网络请求、零 `exec`、中英双语）。 | `JavaScript` · `GPUI` |

<details>
<summary>更多工具与二开项目（4）</summary>

| 项目 | 简介 | 技术栈 |
| :--- | :--- | :--- |
| [**codex-browser-use-fix**](https://github.com/YOIMIYA66/codex-browser-use-fix) | Windows 平台 Codex Desktop 内置 `Browser` / `Chrome` / `CUA` 插件排障手册与自动化修复脚本。 | `PowerShell` · `Runbook` |
| [**qingmo-fanqie-workbench**](https://github.com/YOIMIYA66/qingmo-fanqie-workbench) | 青墨写作工作台：选题、大纲、创作、精修替换与回读核验的本地 AI 创作平台（MuMuAINovel 二开，GPL v3）。 | `Python` · `FastAPI` · `React` |
| [**github-copilot-zh**](https://github.com/YOIMIYA66/github-copilot-zh) | GitHub Copilot 桌面端非侵入式内存中文汉化层（白名单与人工词典、零依赖）。 | `Node.js` · `CDP` · `WebView2` |
| [**kiro-windows-autonomy**](https://github.com/YOIMIYA66/kiro-windows-autonomy) | 面向 Kiro IDE 的规则驱动 `permissions.yaml` 权限护栏与 Windows/PowerShell 工程规范套件（含 CI 回归测试）。 | `YAML` · `Python` · `PS` |

</details>

## 竞赛与荣誉

| 成绩 | 赛事与可验证产出 | 日期 |
| :--- | :--- | :---: |
| 🥉 **Kaggle 铜牌**（`256 / 4,185` · Top 6.1%） | **NVIDIA Nemotron 模型推理挑战赛** · [技术方案与 QR-SVD 代码](https://github.com/YOIMIYA66/kaggle-solutions/tree/main/nvidia-nemotron-reasoning) | `2026.06` |
| 🥉 **Kaggle 铜牌**（`141 / 2,674` · Top 5.3%） | **Deep Past 挑战赛 · 阿卡德语英译** · [技术方案与 MBR 代码](https://github.com/YOIMIYA66/kaggle-solutions/tree/main/deep-past-akkadian) | `2026.03` |
| 🚀 **Top 8.5%**（`160 / 1,873`） | **TAAC × KDD Cup 2026 · 腾讯 Uni-Rec 挑战赛** | `2026.05` |
| 🥇 **国家级一等奖** | **第十九届“挑战杯”全国大学生课外学术科技作品竞赛“人工智能+”专项赛** | `2025` |
| 🥈 **国家级二等奖** | **2026 睿抗机器人开发者大赛（RAICOM）全国总决赛** | `2026.08` |

<details>
<summary>更多国家级与全球赛事奖项（3）</summary>

| 成绩 | 赛事 | 日期 |
| :--- | :--- | :---: |
| 🥉 **国家级三等奖** | 第十六届中国大学生服务外包创新创业大赛 | `2025` |
| 🥉 **国家级铜奖** | 中国国际大学生创新大赛 | `2024` |
| 🥉 **全球总决赛季军** | 第六届中关村人才创客大赛 | `2024` |

</details>

## 技术能力矩阵

| 领域 | 核心能力 |
| :--- | :--- |
| **编程语言** | Python · JavaScript · C++ · PowerShell · Bash |
| **AI 与评测** | PyTorch · PaddlePaddle · Hugging Face · scikit-learn · Jupyter · 大模型安全与匿名评测 |
| **智能体工程** | 多 CLI 编排 · Agent Hooks / Skills · MCP · Git Worktree 与机械安全门禁 |
| **应用与系统** | Electron · Node.js · FastAPI · React · Windows 原生开发（Win32 / WFP） |
| **工程基础设施** | Docker · GitHub Actions · 自动化回归测试 · PyPI 与跨平台发布 |

## 个人准则与贡献轨迹

<div align="center">

<picture>
  <source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="./assets/quote_card_mobile.svg">
  <source media="(max-width: 480px) and (prefers-color-scheme: light)" srcset="./assets/quote_card_mobile_light.svg">
  <source media="(max-width: 480px)" srcset="./assets/quote_card_mobile_light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/quote_card.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/quote_card_light.svg">
  <img src="./assets/quote_card_light.svg" alt="知行合一 · Knowledge and action are one" width="80%" />
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake.svg">
  <img alt="GitHub 贡献轨迹动画" src="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake.svg" width="90%" />
</picture>

<p><sub>打磨可度量、可信赖的 AI 软件——一步一个脚印。</sub></p>

</div>
