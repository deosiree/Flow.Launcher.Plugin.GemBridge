# GemBridge Flow Launcher 插件规格

## 目标与场景

用户在 Flow Launcher 输入 `gm <绝对路径>`，快速在指定项目目录启动本机 GemBridge。启动参数固定为 `gembridge up --workspace "<绝对路径>" --standard`。

## 范围与非目标

- 本次实现 Flow Launcher Python JSON-RPC 插件，Action Keyword 为 `gm`。
- 只接受已存在的绝对目录路径；支持带空格路径及外层成对单/双引号。
- 选择结果后在独立 PowerShell 控制台以前台方式启动 GemBridge，保持日志可见，并可通过 Ctrl+C 正常停止。
- 固定使用 `--standard`，不自动改用 `power`、`readonly` 或其他权限档位。
- 不负责安装 Python、GemBridge、Flow Launcher 或 Tailscale；不创建/改写 GemBridge 配置；不自动停止、重启已有服务；插件本身不执行 Git 操作。

## 功能需求与验收

| ID | 需求 | Pass 条件 |
| --- | --- | --- |
| FR-01 | 以 `gm` 触发查询 | 插件清单声明 `ActionKeyword: gm`，Flow 查询 `gm <path>` 显示启动项 |
| FR-02 | 验证工作区路径 | 空路径、相对路径、不存在路径、文件路径分别返回可读错误，不执行启动 |
| FR-03 | 安全保留路径参数 | 绝对路径含空格或单引号时完整作为 `--workspace` 的单个参数传入，不经 shell 拼接 |
| FR-04 | 启动权限档位 | 回车后新控制台收到参数 `up`, `--workspace`, `<path>`, `--standard` |
| FR-05 | 命令定位 | 优先从 PATH 定位 `gembridge`，并支持当前 Windows Python 用户安装位置；均不存在时显示安装/PATH 提示 |
| FR-06 | 可观察与停止 | 独立控制台展示 GemBridge 输出，前台运行且可用 Ctrl+C 停止 |
| FR-07 | 本机安装 | 插件文件安装到 Flow Launcher Plugins 目录，重载后可由 `gm` 搜索 |

## 设计参数与依赖

| DP | 设计选择 | 满足 FR |
| --- | --- | --- |
| DP-01 | Python JSON-RPC 入口与 plugin.json 元数据 | FR-01, FR-07 |
| DP-02 | 用 `pathlib` 校验绝对路径/目录并只剥离匹配的成对引号 | FR-02, FR-03 |
| DP-03 | 用 `shutil.which` 与 Windows 用户 Python Scripts 目录定位可执行文件 | FR-05 |
| DP-04 | 通过 `subprocess.Popen` 参数数组和 `CREATE_NEW_CONSOLE` 直接启动，不调用 shell | FR-03, FR-04, FR-06 |
| DP-05 | 将开发仓库复制到当前用户的 Flow Launcher 插件目录并重载 | FR-07 |

### 设计矩阵（DP 为行，FR 为列）

|  | FR-01 | FR-02 | FR-03 | FR-04 | FR-05 | FR-06 | FR-07 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DP-01 | X |  |  |  |  |  | X |
| DP-02 |  | X | X |  |  |  |  |
| DP-03 |  |  |  |  | X |  |  |
| DP-04 |  |  | X | X |  | X |  |
| DP-05 |  |  |  |  |  |  | X |

矩阵为非方阵；各 DP 关注不同接口/行为，当前规格未发现相互耦合。路径安全与进程启动通过参数数组连接，需由验收验证引号和空格不发生参数拆分。

## 验证计划

1. 运行单元测试覆盖路径判定、引号、命令发现及启动参数。
2. 以 Flow Python JSON-RPC 入口分别调用 query/action，检查返回结构和子进程参数。
3. 安装/重载插件后，使用 Flow Launcher 输入有效项目路径，检查独立控制台及 GemBridge `LIVE` 信息。
4. 验证错误路径不会启动进程。若真实 GemBridge 已占用默认端口，不停止现有服务；将如实记录实际集成验证边界。

## 执行记录

- 状态：实现完成并已复制安装；Flow Launcher 需要按 F5 重载插件数据后才能发现新插件。
- 自动化验证：`py -m unittest discover -s tests -v`，12 项通过；`git diff --check` 通过。
- 运行时验证：用 Flow Launcher 随附 Python 3.11 执行已安装插件 JSON-RPC query，返回正确工作区、启动项、GemBridge 可执行文件与 `start_gembridge` action。
- 真实启动限制：当前 GemBridge 已在本机 8787 端口运行（`gembridge status` 的 `/health` 为 200）。未通过插件再启动同端口服务，以免影响当前会话；Flow GUI 中的 F5 重载/回车启动尚待手动验收。
- GitHub 写操作：用户于 2026-12-14 授权推送初始中文 README、功能分支及中文 PR。
