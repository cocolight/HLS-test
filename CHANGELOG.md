# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与
[语义化版本](https://semver.org/lang/zh-CN/)。

> 条目一行说清「改了什么」，一条一事，单条不超过 150 字符（CI 断言）。取舍只在非显而易见时
> 在条目末尾用「（理由：…）」附**一句话**，多数条目不带理由；不写破折号插入语与推导叙事。
> 小决策的留痕在此，重大决策走 `.agents/adr/`。

## [Unreleased]

### Added

- 新增 iframe 嵌入场景：`/embed` 的 frame 与 referrer 策略、`/embed/echo` 头回显、`/hls/embed` 的 Referer 三档比对
- 新增可选浏览器校验工具 `tools/frame_check.py` 与 ADR-0003（Playwright 驱动，不进 CI）

## [1.0.0] - 2026-12-01

### Added

- 首个发布：48 个 HLS 场景与全矩阵断言（566 项）
- 引入模板工程约束：AGENTS.md、.agents 工程文档、统一门禁、PR 模板与 CI 发版守卫

### Changed

- verify.py 移至 tests/verify.py，开发文档移至 .agents/（理由：对齐模板目录边界）
- README 与代码注释中的文档路径、测试命令同步更新
