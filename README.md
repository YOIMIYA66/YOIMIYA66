<div align="center">

# Lyu Bingrong · 吕炳荣

<picture>
  <source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="./assets/hero_tagline_mobile_dark.svg">
  <source media="(max-width: 480px)" srcset="./assets/hero_tagline_mobile_light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero_tagline_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero_tagline_light.svg">
  <img src="./assets/hero_tagline_light.svg" alt="AI Evaluation · Agent Infrastructure · Open Source" />
</picture>

<p><strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a></p>

<p>
  Software Engineering graduate from <strong>North University of China</strong>, building infrastructure for AI coding agents and studying reliable LLM evaluation.<br />
  Maintainer of <a href="https://github.com/rullerzhou-afk/clawd-on-desk">Clawd on Desk</a>, creator of <a href="https://github.com/YOIMIYA66/relaypass">relaypass</a>, and former LLM evaluation intern at <strong>BAAI</strong>.
</p>

<p>
  <a href="https://yoimiya66.github.io/"><img src="./assets/badges/portfolio-yoimiya66-github-io.svg" alt="Portfolio" /></a>
  <a href="mailto:lyubingrong@foxmail.com"><img src="./assets/badges/email-lyubingrong-foxmail-com.svg" alt="Email" /></a>
  <a href="https://www.linkedin.com/in/%E7%82%B3%E8%8D%A3-%E5%90%95-3a13ab3a2/"><img src="./assets/badges/linkedin-lyu-bingrong.svg" alt="LinkedIn" /></a>
  <a href="https://www.kaggle.com/lvbingrong"><img src="./assets/badges/kaggle-lvbingrong.svg" alt="Kaggle" /></a>
</p>

</div>

## Featured Work

### [Clawd on Desk](https://github.com/rullerzhou-afk/clawd-on-desk) · Maintainer

<div align="center">

<a href="https://github.com/rullerzhou-afk/clawd-on-desk">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/clawd_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/clawd_banner_light.svg">
    <img src="./assets/clawd_banner_light.svg" alt="Clawd on Desk" width="92%" />
  </picture>
</a>

<a href="https://github.com/rullerzhou-afk/clawd-on-desk">
  <img src="https://raw.githubusercontent.com/rullerzhou-afk/clawd-on-desk/main/assets/hero.gif" alt="Clawd on Desk reacting to AI coding agent states" width="82%" />
</a>

<p>
  Cross-platform Electron desktop companion reacting in real time to <strong>Claude Code, Codex, Cursor, Copilot, Gemini</strong>, and 20+ AI coding agents.
</p>

<p>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk"><img src="https://flat.badgen.net/github/stars/rullerzhou-afk/clawd-on-desk?label=Stars&color=F7C948&labelColor=4B5563&icon=github" alt="GitHub stars" /></a>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk/forks"><img src="https://flat.badgen.net/github/forks/rullerzhou-afk/clawd-on-desk?label=Forks&color=58A6FF&labelColor=4B5563&icon=github" alt="GitHub forks" /></a>
  <a href="https://github.com/rullerzhou-afk/clawd-on-desk/pulls?q=is%3Apr+author%3AYOIMIYA66+is%3Amerged"><img src="./assets/badges/role-maintainer.svg" alt="Maintainer · 74 merged PRs" /></a>
</p>

</div>

**Selected Engineering Highlights**

- **Settings Subpage Lifecycle & Stale-Response Guard** ([PR #1043](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1043) · [`a86f96e`](https://github.com/rullerzhou-afk/clawd-on-desk/commit/a86f96e6f4c44beb3c47b219aaee1c1b2ac6cd0c)) — Designed a shared subpage lifecycle preserving keyboard focus and scroll position across partial renders, prevented stale async responses from overwriting newer recap selections, and added browser regression tests. Selected by [XERJ Corpus Hub](https://hub.xerj.org/contributors/YOIMIYA66) as a reference implementation for AI coding agents.
- **Native Windows Process Ancestry & Backoff Hardening** ([PR #1440](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1440) · [PR #1438](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1438) · [PR #1442](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1442)) — Replaced full-machine WMI process enumeration with a bounded native Win32/NT ancestry walk and budget-keyed failure backoff in the Windows hook snapshot path.
- **Unified Settings System & Recap Performance** ([PR #968](https://github.com/rullerzhou-afk/clawd-on-desk/pull/968) · [PR #1036](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1036) · [PR #1256](https://github.com/rullerzhou-afk/clawd-on-desk/pull/1256)) — Unified form, tab, and segmented controls across settings views and landed a 5-layer lossless optimization for the annual Recap subpage.

### [relaypass](https://github.com/YOIMIYA66/relaypass) · Creator

Vendor-neutral multi-CLI delegation, bidirectional session handoff, and mechanical safety gates for **11 official coding CLIs** (`claude`, `codex`, `copilot`, `cursor`, `gemini`, `qoder`, and more) — pure Python 3.11+ standard library with zero external dependencies ([PyPI](https://pypi.org/project/relaypass/) · [Acceptance Benchmarks](https://github.com/YOIMIYA66/relaypass/blob/main/ACCEPTANCE.md) · [Rollback Guide](https://github.com/YOIMIYA66/relaypass/blob/main/ROLLBACK.md)).

<p align="center">
  <a href="https://github.com/YOIMIYA66/relaypass">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOIMIYA66/relaypass/main/docs/assets/workflow-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/YOIMIYA66/relaypass/main/docs/assets/workflow-light.svg">
      <img src="https://raw.githubusercontent.com/YOIMIYA66/relaypass/main/docs/assets/workflow-light.svg" alt="relaypass multi-agent collaboration and safety gate workflow" width="82%" />
    </picture>
  </a>
</p>

- **True Multi-Turn Session Resume** — Agents pause with `NEED_INPUT` and resume the exact native backend session without reverse proxies or token scraping.
- **Mechanical Safety Gates & Safe Rollback** — Enforces `--allow`/`--deny` scopes, `HEAD` immutability, SHA-256 audit-log invariance, detached `--worktree` isolation, and job-scoped `revert` that preserves unrelated WIP.
- **Composable Flows & Full-Spec MCP** — Declarative TOML DAGs, bounded concurrency, a 14-tool stdio MCP server, and reproducible live-session E2E conformance tests.

## Open Source Impact

> **GitHub Maintainer Advisory Network** · *Invited Member (1-year term)*  
> Selected by GitHub's open-source team into its private, invitation-only maintainer advisory group based on Clawd on Desk's community activity and impact, previewing upcoming GitHub tooling and sharing maintainer feedback directly with product teams.

**79 merged pull requests** across external open-source repositories:

| Repository | Role | My Contributions |
| :--- | :--- | :--- |
| [**rullerzhou-afk/clawd-on-desk**](https://github.com/rullerzhou-afk/clawd-on-desk) | Maintainer | [**74 merged PRs**](https://github.com/rullerzhou-afk/clawd-on-desk/pulls?q=is%3Apr+author%3AYOIMIYA66+is%3Amerged) — settings architecture, multi-agent hooks, Windows native reliability, CI & release engineering |
| [**liuyunlin/cli-trainer**](https://github.com/liuyunlin/cli-trainer) | Core Contributor | [**13 commits · 3 PRs**](https://github.com/liuyunlin/cli-trainer/commits?author=YOIMIYA66) — official Baidu AI Studio no-code LLM fine-tuning Skill (upload checks, live log streaming, token guardrails) |
| [**XTLS/Xray-core**](https://github.com/XTLS/Xray-core) | Contributor | [**PR #7325**](https://github.com/XTLS/Xray-core/pull/7325) — ignored Windows TUN IPv6 DNS setup error when neither gateway nor auto-route has an IPv6 entry |
| [**2dust/v2rayN**](https://github.com/2dust/v2rayN) | Contributor | [**PR #10519**](https://github.com/2dust/v2rayN/pull/10519) — added `AUTO` option and non-IP NDIS interface filtering for `BindInterface` |

## Evaluation & Experience

### Beijing Academy of Artificial Intelligence (BAAI)
**Intelligent Evaluation Intern** &nbsp;·&nbsp; `2024.11 – 2025.03` &nbsp;·&nbsp; *Intelligent Evaluation Group*

- **Annotation Quality Modeling** — Co-designed user annotation quality scoring algorithms for anonymous arena-style LLM evaluations to flag noisy judgments and safeguard human-preference ranking reliability.
- **LLM Safety & Red Teaming** — Conducted systematic LLM safety evaluations and adversarial attack probes to uncover vulnerabilities and map robustness boundaries.
- **Subjective Benchmark Design** — Contributed multidimensional scoring rubrics, protocols, and test cases for subjective LLM evaluation benchmarks.

### Baidu PaddlePaddle Pilot Group · North University of China
**Campus Leader & Ecosystem Contributor** &nbsp;·&nbsp; `2023.09 – Present` &nbsp;·&nbsp; [AI Studio Profile](https://aistudio.baidu.com/personalcenter/thirdview/4207625)

- Led the campus deep learning community and ran hands-on CV and LLM workshops for hundreds of student developers.
- Core contributor to Baidu AI Studio's official [`cli-trainer`](https://github.com/liuyunlin/cli-trainer) fine-tuning Skill for local AI IDEs (`Cursor`, `Claude Code`, `Windsurf`).

## Selected Projects

| Project | Focus | Stack |
| :--- | :--- | :--- |
| [**aistudio-dataset-guard**](https://github.com/YOIMIYA66/aistudio-dataset-guard) ([PyPI](https://pypi.org/project/aistudio-dataset-guard/)) | Safety-first Baidu AI Studio dataset upload guard CLI, Python SDK & Agent Skill: preflight checks, Git LFS protection, lockfiles, and SHA-256 manifest cleanup. | `Python` · `CLI / SDK` |
| [**kaggle-solutions**](https://github.com/YOIMIYA66/kaggle-solutions) | Reproducible Kaggle Bronze solutions, tested inference & QR-SVD LoRA compression modules, notebooks, and Gold-solution post-mortems. | `Python` · `PyTorch` |
| [**AI-Net-Guard**](https://github.com/YOIMIYA66/AI-Net-Guard) | Zero-resident Windows 11 kernel WFP static firewall and DNS/IPv6/WebRTC leak shield for AI coding tools and TUN proxies. | `PowerShell` · `C# WPF` |
| [**herdr-kanban**](https://github.com/YOIMIYA66/herdr-kanban) | Pure native GPUI Kanban board and stacked terminal dock for Herdr Desktop (zero network, zero `exec`, EN/ZH). | `JavaScript` · `GPUI` |

<details>
<summary>More open-source utilities &amp; forks (4)</summary>

| Project | Focus | Stack |
| :--- | :--- | :--- |
| [**codex-browser-use-fix**](https://github.com/YOIMIYA66/codex-browser-use-fix) | Windows troubleshooting runbook & PowerShell scripts for Codex Desktop bundled `Browser` / `Chrome` / `CUA` plugins. | `PowerShell` · `Runbook` |
| [**qingmo-fanqie-workbench**](https://github.com/YOIMIYA66/qingmo-fanqie-workbench) | Local AI novel writing & serialization workbench with intent-verified scheduling (fork of MuMuAINovel, GPL v3). | `Python` · `FastAPI` · `React` |
| [**github-copilot-zh**](https://github.com/YOIMIYA66/github-copilot-zh) | Non-invasive in-memory Chinese localization overlay for GitHub Copilot Desktop via allowlist & hand-written dictionary. | `Node.js` · `CDP` · `WebView2` |
| [**kiro-windows-autonomy**](https://github.com/YOIMIYA66/kiro-windows-autonomy) | Rule-driven `permissions.yaml` guardrail & Windows/PowerShell steering suite for Kiro IDE with CI regression tests. | `YAML` · `Python` · `PS` |

</details>

## Selected Honors & Competitions

| Result | Competition & Artifacts | Date |
| :--- | :--- | :---: |
| 🥉 **Kaggle Bronze** (`256 / 4,185` · Top 6.1%) | **NVIDIA Nemotron Model Reasoning Challenge** · [Writeup & QR-SVD Code](https://github.com/YOIMIYA66/kaggle-solutions/tree/main/nvidia-nemotron-reasoning) | `2026.06` |
| 🥉 **Kaggle Bronze** (`141 / 2,674` · Top 5.3%) | **Deep Past Challenge — Translate Akkadian to English** · [Writeup & MBR Code](https://github.com/YOIMIYA66/kaggle-solutions/tree/main/deep-past-akkadian) | `2026.03` |
| 🚀 **Top 8.5%** (`160 / 1,873`) | **TAAC × KDD Cup 2026 — Tencent Uni-Rec Challenge** | `2026.05` |
| 🥇 **National 1st Prize** | **19th "Challenge Cup" — AI Special Track** | `2025` |
| 🥈 **National 2nd Prize** | **2026 RAICOM Robotics Developer Competition — National Finals** | `2026.08` |

<details>
<summary>More national &amp; global awards (3)</summary>

| Result | Competition | Date |
| :--- | :--- | :---: |
| 🥉 **National 3rd Prize** | 16th Chinese College Students Service Outsourcing Innovation & Entrepreneurship Competition | `2025` |
| 🥉 **National Bronze Award** | China International College Students' Innovation Competition | `2024` |
| 🥉 **Global Final 2nd Runner-up** | 6th Zhongguancun Talent Maker Competition | `2024` |

</details>

## Technical Expertise

| Area | Capabilities |
| :--- | :--- |
| **Languages** | Python · JavaScript · C++ · PowerShell · Bash |
| **AI & Evaluation** | PyTorch · PaddlePaddle · Hugging Face · scikit-learn · Jupyter · LLM Safety & Arena Evaluation |
| **Agent Engineering** | Multi-CLI Orchestration · Agent Hooks & Skills · MCP · Worktree & Mechanical Safety Gates |
| **Application** | Electron · Node.js · FastAPI · React · Windows Native (Win32 / WFP) |
| **Infrastructure** | Docker · GitHub Actions · Automated Regression Testing · PyPI & Cross-Platform Releases |

## Philosophy & Contribution Journey

<div align="center">

<picture>
  <source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="./assets/quote_card_mobile.svg">
  <source media="(max-width: 480px) and (prefers-color-scheme: light)" srcset="./assets/quote_card_mobile_light.svg">
  <source media="(max-width: 480px)" srcset="./assets/quote_card_mobile_light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/quote_card.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/quote_card_light.svg">
  <img src="./assets/quote_card_light.svg" alt="知行合一 · Knowledge and action are one" width="88%" />
</picture>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake.svg">
  <img alt="GitHub contribution graph animation" src="https://raw.githubusercontent.com/YOIMIYA66/YOIMIYA66/output/github-contribution-grid-snake.svg" width="94%" />
</picture>

<p><sub>Building measurable, reliable AI software — one careful iteration at a time.</sub></p>

</div>
