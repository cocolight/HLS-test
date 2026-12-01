# 仓库与项目配置说明

本文面向本项目，说明代码之外还需要配置什么：环境、Git、行尾与权限、CI、分支保护、依赖安全、文档站。
AI 的行为规则见 [AGENTS.md](../AGENTS.md)。

## 1. 环境要求

| 组件 | 要求 | 说明 |
|------|------|------|
| Python | ≥ 3.10 | 只用标准库；本机 3.13 已验证 |
| Git | ≥ 2.28 | 需要 `git init -b`、`git branch -m` |
| Shell | POSIX `sh` | 仓库内脚本用 `#!/bin/sh`；Windows 下用 Git Bash |
| 编码 / 行尾 | UTF-8 / LF | 由 `.gitattributes` 强制，见 §2「行尾」 |
| ffmpeg | 可选 | 缺失时自动退回合成分片；见 [developing.md](developing.md) §9 |

## 2. Git 配置

### 默认分支

目标分支是 `main`。当前本地仍是 `master`，由维护者执行重命名：

```bash
git branch -m master main
```

### 提交署名（仓库级）

只影响当前仓库，不改动全局配置：

```bash
git config user.name  "your-name"
git config user.email "you@example.com"
```

### 行尾（最容易踩的坑）

仓库自带 `.gitattributes`，**库内一律以 LF 存储，且它会覆盖全局 `core.autocrlf=true`** —— 防止 shell 脚本在 Windows 检出后变成 CRLF（`#!/bin/sh^M: bad interpreter`）。

```bash
git check-attr eol -- scripts/check-fast.sh   # 期望输出: eol: lf
```

若克隆后文件已被转成 CRLF，重新归一化并提交 `chore: normalize line endings`。

### 文件权限位

shell 脚本在索引中必须是 `100755`，否则 Linux / macOS 上 `./scripts/x.sh` 会报 `Permission denied`。
Windows 上 `core.filemode=false`，本地看不出来。

```bash
git ls-files -s scripts/ .githooks/ | head
git update-index --chmod=+x scripts/check-fast.sh .githooks/pre-commit
```

## 3. 目录约定

| 路径 | 用途 |
|------|------|
| `server.py` / `hls_test/` | 源码 |
| `tests/` | 测试（`verify.py` 在此） |
| `docs` | **只放使用者文档**；当前为空，按需自建 |
| `.agents/` | 工程协作文档与 AI skill；含架构、配置、DoD、发版、ADR、扩展点、开发指南 |
| `scripts/` | 辅助脚本，含 `check-fast.sh` 快速门禁 |
| `.githooks/` | 本地 git 钩子，clone 后执行一次 `git config core.hooksPath .githooks` |
| `.github/workflows/` | CI 工作流 |

边界判据：**不读它，AI 会做错事吗？** 会 → `.agents/`；不会 → `docs`。

## 4. CI（GitHub Actions）

工作流是 `.github/workflows/build.yml`，`test` job 已填真实命令：快速门禁、语法检查、全矩阵验证。
结构类断言只有一份：`scripts/check-fast.sh`，本地 pre-commit 与 CI 调同一个脚本。

首次推送到 GitHub 后，补齐三步：

1. **启用 Actions**：Settings → Actions → General → Allow all actions and reusable workflows。
2. **收紧权限**：同页 Workflow permissions 选 *Read repository contents*。
3. **设置分支保护**：Settings → Branches → Add branch protection rule，分支填 `main`，勾选
   *Require a pull request before merging*，以及 *Require status checks to pass before merging*，搜索并勾选 **`test`** 与 **`Changelog gate`**。

required status checks 的名字必须与 workflow 中的 job 名一致。PR 分支保护里只勾 **`test`** 与 **`Changelog gate`**：
`Release guard` 只在推送 `v*` tag 时运行，不出现在 PR 的 check 列表里，勾上会让 PR 永远卡在等待状态。
改 job 名时这里要同步改。

runner 镜像显式钉在 `ubuntu-24.04`，不跟随 `ubuntu-latest`：镜像切换会让 CI 行为突变。

### 仓库公开时再补的社区健康文件

`CODE_OF_CONDUCT.md`、`SECURITY.md`、`SUPPORT.md`、`ISSUE_TEMPLATE` 未预置，因为都要项目级信息。
公开仓库时用 GitHub 的 **Insights → Community Standards** 逐项 Add。

## 5. 依赖更新与漏洞防护

本项目零直接依赖，登记见 [../THIRD-PARTY.md](../THIRD-PARTY.md)。

| 开关 | 公开仓库 | 私有仓库 |
|------|---------|---------|
| Dependabot alerts | 免费 | 免费 |
| Dependabot security updates | 免费 | 免费 |
| Dependabot version updates | 免费，需 `dependabot.yml` | 免费，需 `dependabot.yml` |
| Secret scanning + push protection | 免费 | 需 GitHub Advanced Security |
| Code scanning（CodeQL 默认设置） | 免费 | 需 GitHub Advanced Security |

本项目建议：前两项必开；版本更新暂不开（零直接依赖，开了也没有依赖可升）；secret scanning 与 code scanning 按仓库可见性和预算决定。
Dependabot 与 Renovate 二选一，同时开会重复提 PR。

漏洞响应：先看 `THIRD-PARTY.md` 的「是否随分发」列，随分发优先修复；修复记入 `CHANGELOG.md`。

## 6. 文档站与静态发布

工程文档在 `.agents/`，不会被静态站生成器带上。`docs` 里所有内容都会发布且公网可访问，即使仓库私有。
当前没有 `docs` 内容；放进去之前先确认没有内部草稿。

## 7. 落地配置清单

- [x] 填写 `AGENTS.md` §2「常用命令」表与 §8 坐标表
- [x] 用真实命令替换 `build.yml` 的占位步骤
- [x] 确认 `.gitattributes` 已随仓库提交（库内 LF）
- [x] 维护者执行 `git branch -m master main`
- [x] 执行一次 `git config core.hooksPath .githooks`
- [x] 确认 `./scripts/check-fast.sh` 通过
- [x] 确认 `python tests/verify.py` 通过
- [x] 确认 `scripts/check-fast.sh` 与 `.githooks/pre-commit` 索引模式为 `100755`
- [x] GitHub：启用 Actions、收紧 Workflow permissions
- [x] GitHub：为 `main` 开启分支保护 + required status checks（`test`、`Changelog gate`）
- [x] GitHub：开启 Dependabot 漏洞告警与自动修复
- [x] GitHub：默认分支由 `master` 改名为 `main`；Secret protection 与 push protection 原已开启

## 8. 常见问题

| 现象 | 原因 | 处理 |
|------|------|------|
| `bad interpreter: /bin/sh^M` | 脚本被检出为 CRLF | 见 §2 行尾 |
| `Permission denied: ./scripts/x.sh` | 索引缺可执行位 | 见 §2 文件权限位 |
| `ModuleNotFoundError: hls_test` | 从 `tests/` 以外运行且路径不对 | 用 `python tests/verify.py`，脚本自行把仓库根加入 `sys.path` |
| 改了 job 名后 PR 一直卡在 "Expected" | required status checks 名称未同步 | 见 §4 第 3 步 |
