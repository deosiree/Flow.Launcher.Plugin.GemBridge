# GemBridge Flow Launcher 插件

在 Flow Launcher 中输入 `gm <项目绝对路径>`，即可在指定项目目录启动本机 GemBridge。插件固定使用 `--standard` 权限模式，并在独立控制台显示服务日志。

## 要求

- Windows
- Flow Launcher
- 已安装并可运行的 GemBridge CLI
- 项目路径必须是已存在的绝对目录

## 安装

先安装 GemBridge。插件会优先从系统 `PATH` 查找 `gembridge`，也会检查 Windows 用户 Python 安装目录下的 `Scripts` 文件夹。

将本仓库克隆到本机：

```powershell
git clone https://github.com/deosiree/Flow.Launcher.Plugin.GemBridge.git "$env:LOCALAPPDATA\Flow.Launcher.Plugin.GemBridge"
```

复制插件入口与清单到 Flow Launcher 插件目录：

```powershell
$source = Join-Path $env:LOCALAPPDATA 'Flow.Launcher.Plugin.GemBridge'
$target = Join-Path $env:APPDATA 'FlowLauncher\Plugins\GemBridge-Launcher'
New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item "$source\main.py", "$source\plugin.json" -Destination $target -Force
```

在 Flow Launcher 搜索框按 **F5** 重新加载插件数据。若刚安装 GemBridge 或修改了 `PATH`，请先重启 Flow Launcher。

## 使用

在 Flow Launcher 输入项目绝对路径，选择启动项并按回车：

```text
gm "F:\Documents\Repertory\k3code\translationManage"
```

路径含空格时可用单引号或双引号包住。插件拒绝相对路径、文件路径和不存在的目录。成功启动后，新控制台会显示 GemBridge 地址、工作区及运行状态；按 **Ctrl+C** 可正常停止服务。

实际执行的命令等价于：

```powershell
gembridge up --workspace "<项目绝对路径>" --standard
```

## 权限说明

`standard` 模式允许 GemBridge 在指定工作区内读写文件，并提供白名单开发工具；它不开放自由终端。详见 [GemBridge 权限模式说明](https://github.com/mingzi206-gh/GemBridge/blob/main/README_zh.md#权限模式与目录范围)。插件只传入用户明确输入的工作区，不会自动授权整盘或额外挂载目录。请检查启动输出中的工作区路径和权限模式。

## 故障排查

- **提示找不到 `gembridge`**：确认已安装 GemBridge；如果刚安装或更新 `PATH`，重启 Flow Launcher。
- **提示路径不可用**：确认输入的是已存在的绝对目录，而不是文件或相对路径。
- **端口已被占用 / GemBridge 已在运行**：先检查当前 GemBridge 实例，再决定是否停止；插件不会自动关闭已有服务。
- **插件没有出现在搜索结果中**：确认目录 `%APPDATA%\FlowLauncher\Plugins\GemBridge-Launcher` 中有 `plugin.json` 和 `main.py`，然后在 Flow Launcher 按 F5；仍未加载时重启 Flow Launcher。

## 开发与测试

```powershell
py -m unittest discover -s tests -v
```

测试覆盖路径校验、GemBridge 命令定位、Flow JSON-RPC 查询结果及启动参数传递。
