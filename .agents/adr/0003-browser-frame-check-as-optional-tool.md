# 浏览器 frame 校验作为可选工具，不进测试与 CI

- 状态：已接受
- 日期：2026-12-02
- 决策者：HLS-test 维护者

## 背景

`/embed` 场景引入两类只有浏览器能判定的行为：`X-Frame-Options` 与
`frame-ancestors` 是否真的阻止文档提交，以及 `<meta name="referrer">` 是否真的
改变子请求的 Referer。`tests/verify.py` 只断言响应头存在，断言不了"拦没拦住"。

`tests/verify.py` 的定位是零依赖、纯 HTTP、自建实例（见 `.agents/architecture.md`）。
CI 里装浏览器会拉长流水线，并把网络与渲染引擎版本引进确定性门禁。

## 决策

新增 `tools/frame_check.py` 作为**可选**校验工具：

- 用 Playwright 驱动本机 Chromium（或 `--channel msedge`），自建实例，
  父页与子页分别取 `localhost` 与 `127.0.0.1`，构成真实跨源；
- 判定信号有两个：Chromium 控制台的拒绝信息，以及子页面自身 `fetch` 是否发出；
- 不修改 `tests/verify.py` 的依赖，不进 `scripts/check-fast.sh`，不进 CI，
  不作为完成定义（DoD）的条件；
- 已实测的矩阵记录在本条 ADR 下方，作为人工验证证据。

## 后果

- 正面：核心门禁保持零依赖；frame 与 referrer 行为可复现地人工验证；
  判定不依赖"响应头看起来对不对"这类间接证据。
- 负面：不是自动回归，frame 行为退化只能靠人工跑该工具发现；
  Playwright 与浏览器版本会漂移，结果需注明版本。
- 负面：`localhost` 解析到 `::1` 而服务只监听 `127.0.0.1` 时跨源前提不成立，
  工具需在启动时预检并明确报错。

## 已实测行为（Chromium 159.0.8154.6 headless，Playwright 1.65.2，2026-12-02）

- 跨源：`frame=none` 放行；`deny` / `sameorigin` / `csp-self` / 指向其他源的
  `csp-allow` 全部拦截，控制台分别为 `Refused to display … 'X-Frame-Options'`
  与 `violates … "frame-ancestors"`，且子页面 `fetch` 一条未发。
- 同源：`sameorigin` 与 `csp-self` 放行；`csp-allow` 指向其他源仍拦截。
- `?ref=` 生效：`no-referrer` 不发 Referer；`origin` 只发源；两种
  `*-when-cross-origin` 在子页面同源 fetch 下发完整 URL。
- 区分两处 Referer：iframe 的**文档请求**带父页面 URL（`Sec-Fetch-Dest: iframe`）；
  页面内**子资源请求**带播放页自身 URL，与是否被内嵌无关。

## 备选方案

- 并入 `tests/verify.py`：CI 需装浏览器，慢且受渲染引擎版本影响，违背零依赖定位。
- 只保留 HTTP 层断言：`frame-ancestors` 写错方向、`meta` 拼错都能"测试通过"，
  真正的问题恰恰在浏览器侧。
- 只在文档里写明预期行为：无脚本可复现，回归无人发现。
