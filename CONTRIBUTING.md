# 贡献指南

> 项目：HLS-test

> 使用 AI 编码助手开发时，请先阅读 [AGENTS.md](AGENTS.md)（规则与红线）。

## 分支策略

- `main` 为保护分支，不要直接推送。当前本地分支为 `master`，由维护者改名后再开功能分支。
- 从 `main` 切 `feature/<名称>` 分支，一个功能一个分支。

## 提交规范

- Conventional Commits，type 用英文前缀：
  `feat:`（新功能）`fix:`（修复）`docs:`（文档）`test:`（测试）`chore:`（杂项）`refactor:`（重构）`ci:`（CI）。
- 描述可用中文，简明；标题总长 ≤ 72 字符。

## Pull Request

- 向 `main` 提 PR，说明做了什么、为什么，并关联 `ROADMAP.md` 对应行。
- 确保本地检查通过（见下）后再提。

## 本地检查

克隆后安装一次钩子，否则 `git commit` 不会跑门禁：

```bash
git config core.hooksPath .githooks
```

结构类断言只有一份，在 `scripts/check-fast.sh`，CI 调同一个脚本：

```bash
./scripts/check-fast.sh
```

其余命令与 `AGENTS.md` §2「常用命令」完全一致：

```bash
python --version                                  # 安装依赖：要求 ≥ 3.10，零依赖
python server.py                                  # 运行
python tests/verify.py                            # 测试：完整矩阵
python tests/verify.py --fast                     # 测试：跳过计时检查
python -m compileall -q hls_test server.py tests/verify.py   # Lint
./scripts/check-fast.sh                           # 格式化检查与快速门禁
```

## 发版

发版**单独走一个 PR**，不要混进功能 PR 里顺手做。前置条件与步骤见 `AGENTS.md` §3「发版」，完整清单见 `.agents/releasing.md`。

## 红线与完成定义

- 提交前请阅读 `AGENTS.md` 的「红线」。
- 功能是否算完成，以 `.agents/definition-of-done.md` 为准。

## 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE)。
第三方依赖的许可证另行登记在 [THIRD-PARTY.md](THIRD-PARTY.md)。
