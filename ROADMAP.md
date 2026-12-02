# HLS-test 功能清单（ROADMAP）

> 状态取值：`planned` / `in-progress` / `done` / `dropped`。
> 「验收标准」须**可判定**（能被命令或明确检查验证），AI 助手据此判断功能是否完成。
>
> **归档规则**：`done` / `dropped` 行累计约 20 条时，把最旧的移入 `docs/archive/` 目录下的 `roadmap.md`
> （按需创建该目录；移动而非删除，历史可追溯）；本表保留未完成行与最近完成项。
> 归档不改写任何行的内容与验收标准。

| # | 功能 | 分支 | 状态 | 依赖 | 验收标准 |
|---|------|------|------|------|----------|
| 1 | 48 个 HLS 场景与全矩阵断言 | - | done | - | `python tests/verify.py` 退出码 0，输出 566/566 通过 |
| 2 | AI 协作工程约束落地 | - | done | 1 | `./scripts/check-fast.sh` 与 `python tests/verify.py` 退出码 0；`AGENTS.md` §2 / §8 无待填；`build.yml` 无占位步骤 |
| 3 | iframe 嵌入策略与 Referer 比对场景 | - | done | 1 | `python tests/verify.py` 退出码 0，输出 608/608 通过；`/embed?frame=` 五个取值分别输出对应的 `X-Frame-Options` / `frame-ancestors`；`/hls/embed/seg/0.ts` 在 `match=exact\|origin\|prefix` 三档下的 200/403 矩阵符合预期，后缀伪装 Referer 三档全 403 |
