# 架构与代码约定

> 项目：HLS-test。本文件说明「代码怎么组织」；「什么时候算完成」见 [definition-of-done.md](definition-of-done.md)。

## 1. 目录结构

- `server.py` — CLI 入口：解析参数、初始化媒体、启动 HTTP 服务
- `tests/verify.py` — 全矩阵验证脚本，自建实例断言可观测行为；测试的唯一事实源
- `hls_test/app.py` — 路由表、场景 handler、`CATALOG`、索引页、`/preview` 端点
- `hls_test/playlists.py` — 纯 m3u8 构建函数
- `hls_test/media.py` — MPEG-TS / fMP4 字节生成、ffmpeg 与样例视频解析、缓存管理
- `hls_test/crypto.py` — 纯 Python AES-128-CBC
- `hls_test/keys.py` — 固定密钥与 HMAC 签名
- `hls_test/state.py` — 会话、一次性令牌、限流、封禁
- `hls_test/i18n.py` — 页面文案与中英映射
- `.agents/` — 工程协作文档；`docs` — 使用者文档（当前为空，按需自建）
- `scripts/` — 辅助脚本（含 `check-fast.sh`）；`.githooks/` — 本地门禁；`.github/workflows/` — CI
- `tools/` — 可选手动工具：`frame_check.py` 用真实浏览器校验 frame 策略；`ffmpeg/`、`sample/` 放本地素材（仅 README 入库）

## 2. 分层与依赖方向

- 依赖方向：`app.py` → `playlists.py` / `media.py` / `state.py` / `i18n.py` → `keys.py` / `crypto.py`；底层不得反向依赖 `app.py`。
- `playlists.py` 保持纯函数：相同参数返回相同文本，时间相关量由调用方传入。
- `media.py` 保持确定性：同一分片索引永远得到同样字节，缓存与 Range 长度才不会漂移。
- 门禁：`scripts/check-fast.sh` 断言叶子模块不导入 `app`、`playlists.py` 不导入 `media` / `state`，违规在提交前暴露。
- 请求生命周期与加场景七步流程见 [developing.md](developing.md)（中文：[developing.zh-CN.md](developing.zh-CN.md)）。

## 3. 错误处理

- 不吞异常；`app.py` 用 `Fail(status, ...)` 表达有意的 401 / 403 / 404 / 416 / 429 / 500，未处理异常记录 traceback 后返回 500。
- 错误信息须带定位上下文（场景 id、请求路径），不要只写 `failed`。
- 状态码语义是对外契约：`tests/verify.py` 断言的是这些可观察行为，改动须同步测试。

## 4. 日志

- `app.py` 的逐请求日志是统一入口，`QUIET` 可关闭访问日志。
- 日志不得输出密钥或个人信息。

## 5. 依赖引入规则

- 零依赖是项目约束。新增依赖前先确认标准库无法满足，并在 PR 说明理由。
- `tools/` 下的可选手动工具可以用第三方依赖（如 `frame_check.py` 用 Playwright），前提是 `server.py`、`hls_test/`、`tests/verify.py` 与 CI 都不引用它；核心运行时与门禁保持零依赖（理由见 `adr/0003-browser-frame-check-as-optional-tool.md`）。
- 每个直接依赖须在 [../THIRD-PARTY.md](../THIRD-PARTY.md) 登记许可证（SPDX）、用途、是否随分发。
- 漏洞告警与版本升级的开关、响应约定见 [configuration.md](configuration.md) §5。

## 6. 密钥管理

- 场景用的固定凭据写在 `hls_test/app.py`，是公开的测试值，不得换成真实密钥。
- `$HLS_FFMPEG` / `$HLS_SAMPLE` 只指向本地路径；真实 token / 私钥用环境变量或仓库外文件，`.env` 不入库。

## 7. 腐化信号与重构触发

出现下列任一信号，视为腐化开始：先评估重构；确不重构的，记一条 ADR 写明理由。

- 出现跨层调用 / 反向依赖（违反 §2）
- 同一逻辑出现在三处及以上
- 测试与实现脱节：测试失败已无法定位问题
- `app.py` / `tests/verify.py` 的职责边界模糊到新增一个场景要同时改三处不相关段落

`app.py` 与 `tests/verify.py` 因场景数量天然较长；长度本身不是重构理由，职责混在一起才是。

重构走正常工作流（ROADMAP 立项或随 bugfix 进行），不单开流程。
