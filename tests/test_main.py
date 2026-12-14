import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class ParseWorkspaceTests(unittest.TestCase):
    def test_accepts_quoted_absolute_directory_with_spaces(self):
        with tempfile.TemporaryDirectory(prefix="GemBridge project ") as directory:
            path = main.parse_workspace(f'"{directory}"')
            self.assertEqual(path, Path(directory).resolve())

    def test_accepts_single_quote_in_path(self):
        with tempfile.TemporaryDirectory(prefix="GemBridge's project ") as directory:
            self.assertEqual(main.parse_workspace(directory), Path(directory).resolve())

    def test_empty_query_requests_a_path(self):
        self.assertIsNone(main.parse_workspace("  "))

    def test_rejects_relative_path(self):
        with self.assertRaisesRegex(ValueError, "绝对路径"):
            main.parse_workspace("relative/project")

    def test_rejects_home_directory_shorthand(self):
        with self.assertRaisesRegex(ValueError, "绝对路径"):
            main.parse_workspace(r"~\project")

    def test_rejects_file_path(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "file.txt"
            file_path.touch()
            with self.assertRaisesRegex(ValueError, "不是目录"):
                main.parse_workspace(str(file_path))

    def test_rejects_missing_path(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing"
            with self.assertRaisesRegex(ValueError, "目录不可用"):
                main.parse_workspace(str(missing))


class FlowRequestTests(unittest.TestCase):
    def test_finds_cli_from_path(self):
        with patch.object(main.shutil, "which", return_value="C:/Python/Scripts/gembridge.exe"):
            self.assertEqual(main.find_gembridge(), "C:/Python/Scripts/gembridge.exe")

    def test_finds_cli_in_user_python_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "Programs" / "Python" / "Python312" / "Scripts" / "gembridge.exe"
            executable.parent.mkdir(parents=True)
            executable.touch()
            with (
                patch.object(main.shutil, "which", return_value=None),
                patch.dict(os.environ, {"LOCALAPPDATA": directory}),
            ):
                self.assertEqual(main.find_gembridge(), str(executable))

    def test_query_returns_start_action_with_workspace(self):
        with tempfile.TemporaryDirectory(prefix="GemBridge project ") as directory:
            with patch.object(main, "find_gembridge", return_value="C:/Python/Scripts/gembridge.exe"):
                response = main.handle_request(
                    {"method": "query", "parameters": [f'"{directory}"']}
                )

        self.assertEqual(response["debugMessage"], "")
        action = response["result"][0]["JsonRPCAction"]
        self.assertEqual(action["method"], "start_gembridge")
        self.assertEqual(action["parameters"][1], str(Path(directory).resolve()))

    def test_action_passes_each_cli_argument_without_shell(self):
        executable = "C:/Python/Scripts/gembridge.exe"
        workspace = "F:/Projects/a path/it's safe"
        with patch.object(main.subprocess, "Popen") as popen:
            main.start_gembridge(executable, workspace)

        args, kwargs = popen.call_args
        self.assertEqual(args[0], [executable, "up", "--workspace", workspace, "--standard"])
        self.assertEqual(kwargs["cwd"], workspace)
        self.assertEqual(kwargs["creationflags"], main.subprocess.CREATE_NEW_CONSOLE)
        self.assertNotIn("shell", kwargs)

    def test_json_rpc_query_round_trip(self):
        with patch.object(main, "find_gembridge", return_value="gembridge.exe"):
            response = main.handle_request(
                {"method": "query", "parameters": [os.getcwd()]}
            )
        self.assertEqual(json.loads(json.dumps(response))["result"][0]["Title"], "启动 GemBridge（标准模式）")


if __name__ == "__main__":
    unittest.main()
