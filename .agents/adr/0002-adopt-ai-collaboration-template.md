# 采用 AI 协作模板约束

- 状态：已接受
- 日期：2026-11-30
- 决策者：HLS-test 维护者

## 背景

项目原先没有给 AI 编码助手的常驻规则，验收标准散落在对话与开发文档里。
开发文档放在 `docs/`，测试脚本 `verify.py` 放在仓库根，缺少提交前门禁与发版守卫。

## 决策

采用 `cocolight/ai-template-repository` 的 `template/` 作为工程约束：

- 新增 `AGENTS.md` 与 `.agents/` 工程文档，`docs/` 只留使用者文档；
- `tests/verify.py` 作为唯一测试入口，开发文档移入 `.agents/developing*.md`；
- 本地 pre-commit 与 CI 共用 `scripts/check-fast.sh`，CI 保留 changelog gate 与 release guard；
- 红线、DoD、单一事实源坐标、同改矩阵按模板原文保留。

## 后果

- 正面：AI 有稳定的入口与红线；门禁在本地与 CI 一致；发版有不可绕过的机械检查。
- 负面：新增约 18 个工程文件；分支迁移到 `main` 与仓库设置需要维护者另行完成。

## 备选方案

- 只写一份简短的 `AGENTS.md`：缺少路由、DoD 与门禁，AI 仍会凭猜测行事。
- 保留原有目录与文档位置：改动小，但 `docs/` 混入工程文档，测试入口与模板约定不一致。
