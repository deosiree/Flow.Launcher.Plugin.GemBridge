"""Start GemBridge in a selected workspace from Flow Launcher."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


PLUGIN_ROOT = Path(__file__).resolve().parent
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))


def parse_workspace(raw: str) -> Path | None:
    """Parse a Flow query path and require an existing absolute directory."""
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1].strip()
    if not value:
        return None

    workspace = Path(value)
    if not workspace.is_absolute():
        raise ValueError(r"请提供绝对路径，例如：gm F:\Documents\Projects\my-app")
    try:
        workspace = workspace.resolve(strict=True)
    except OSError as error:
        raise ValueError(f"目录不可用：{value}（{error}）") from error
    if not workspace.is_dir():
        raise ValueError(f"路径不是目录：{workspace}")
    return workspace


def _python_version(path: Path) -> tuple[int, int]:
    match = re.fullmatch(r"Python(\d+)(?:\.(\d+))?", path.name, re.IGNORECASE)
    if not match:
        return (0, 0)
    version = match.group(1)
    if len(version) >= 2:
        return (int(version[0]), int(version[1:]))
    return (int(version), int(match.group(2) or 0))


def find_gembridge() -> str | None:
    """Find the installed CLI, including the usual per-user Python Scripts path."""
    command = shutil.which("gembridge")
    if command:
        return command

    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return None
    python_root = Path(local_app_data) / "Programs" / "Python"
    candidates = list(python_root.glob("Python*/Scripts/gembridge.exe"))
    if not candidates:
        return None
    return str(max(candidates, key=lambda item: _python_version(item.parent.parent)))


def _result(title: str, subtitle: str, action: dict[str, Any] | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"Title": title, "SubTitle": subtitle}
    if action is not None:
        result["JsonRPCAction"] = action
    return result


def query(raw: str) -> list[dict[str, Any]]:
    try:
        workspace = parse_workspace(raw)
        if workspace is None:
            return [
                _result(
                    "输入项目绝对路径",
                    r"用法：gm F:\Documents\Repertory\your-project",
                )
            ]

        executable = find_gembridge()
        if executable is None:
            return [
                _result(
                    "找不到 gembridge 命令",
                    "请确认已安装 GemBridge；安装后重启 Flow Launcher 以更新 PATH。",
                )
            ]

        return [
            _result(
                "启动 GemBridge（标准模式）",
                f"工作区：{workspace}",
                {
                    "method": "start_gembridge",
                    "parameters": [executable, str(workspace)],
                },
            )
        ]
    except (OSError, ValueError) as error:
        return [_result("无法启动 GemBridge", str(error))]


def start_gembridge(executable: str, workspace: str) -> None:
    """Launch a visible independent console so logs and Ctrl+C remain available."""
    subprocess.Popen(
        [executable, "up", "--workspace", workspace, "--standard"],
        cwd=workspace,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
        close_fds=True,
    )


def handle_request(request: dict[str, Any]) -> dict[str, Any]:
    method = request.get("method", "query")
    parameters = request.get("parameters") or []
    if method == "query":
        results = query(str(parameters[0]) if parameters else "")
        return {"result": results, "debugMessage": ""}
    if method == "start_gembridge":
        try:
            start_gembridge(str(parameters[0]), str(parameters[1]))
            return {"result": [], "debugMessage": ""}
        except (IndexError, OSError, ValueError) as error:
            message = str(error)
            return {
                "result": [_result("启动 GemBridge 失败", message)],
                "debugMessage": message,
            }
    return {"result": [], "debugMessage": ""}


def main() -> None:
    request = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    print(json.dumps(handle_request(request), ensure_ascii=True))


if __name__ == "__main__":
    main()
