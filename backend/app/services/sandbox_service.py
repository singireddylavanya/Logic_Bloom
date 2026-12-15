import json
import os
import shutil
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple
from app.core.config import get_settings

# Bootstrap executed INSIDE the isolated Docker container only.
# Reads {"code": ..., "stdin": ...} from stdin, replaces sys.stdin with StringIO,
# compiles and runs student code in complete container isolation.
_CONTAINER_BOOTSTRAP = r"""
import io, json, sys, traceback
payload = json.loads(sys.stdin.read())
code = payload.get("code", "")
stdin_data = payload.get("stdin", "")
sys.stdin = io.StringIO(stdin_data)
try:
    compiled = compile(code, "main.py", "exec")
except SyntaxError as e:
    sys.stderr.write(f"SyntaxError: {e.msg} (line {e.lineno})\n")
    sys.exit(2)
try:
    exec(compiled, {"__name__": "__main__"})
except SystemExit as e:
    code_val = e.code if isinstance(e.code, int) else 0
    sys.exit(code_val)
except Exception:
    traceback.print_exc()
    sys.exit(1)
"""


class SandboxService:
    """Secure Python code execution via isolated Docker containers.

    Never falls back to unrestricted exec()/eval() or unsandboxed subprocesses.
    """

    @staticmethod
    def get_status() -> Tuple[bool, str, str]:
        settings = get_settings()
        mode = (settings.SANDBOX_MODE or "disabled").strip().lower()
        if mode != "docker":
            return (
                False,
                mode,
                "Secure code execution is disabled. Set SANDBOX_MODE=docker in backend/.env "
                "and start Docker Desktop to run Python code in an isolated container.",
            )

        docker_bin = shutil.which("docker")
        if not docker_bin:
            return (
                False,
                "docker",
                "SANDBOX_MODE=docker is configured, but the 'docker' CLI was not found in PATH. "
                "Install Docker Desktop and ensure it is running.",
            )

        try:
            probe = subprocess.run(
                [docker_bin, "info"],
                capture_output=True,
                text=True,
                timeout=3,
            )
            if probe.returncode != 0:
                return (
                    False,
                    "docker",
                    "SANDBOX_MODE=docker is configured, but the Docker daemon is not running. "
                    "Start Docker Desktop to enable isolated code execution.",
                )
        except Exception:
            return (
                False,
                "docker",
                "SANDBOX_MODE=docker is configured, but Docker could not be reached within 3s.",
            )

        return (True, "docker", "Isolated Docker sandbox is active and ready.")

    @classmethod
    def execute_python(cls, code: str, stdin_data: str = "") -> Dict[str, Any]:
        configured, mode, msg = cls.get_status()
        if not configured:
            return {
                "sandbox_configured": False,
                "sandbox_mode": mode,
                "status": "Sandbox Not Configured",
                "stdout": "",
                "stderr": "",
                "execution_time_ms": 0.0,
                "message": msg,
            }

        settings = get_settings()
        docker_bin = shutil.which("docker")
        payload = json.dumps({"code": code, "stdin": stdin_data})
        max_bytes = settings.SANDBOX_MAX_OUTPUT_BYTES
        timeout_sec = max(1, settings.SANDBOX_TIMEOUT_SECONDS)

        cmd = [
            docker_bin,
            "run",
            "--rm",
            "-i",
            "--network=none",
            "--read-only",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=16m",
            f"--memory={settings.SANDBOX_MEMORY_LIMIT}",
            f"--memory-swap={settings.SANDBOX_MEMORY_LIMIT}",
            f"--cpus={settings.SANDBOX_CPU_LIMIT}",
            "--pids-limit=32",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--user",
            "nobody",
            settings.SANDBOX_DOCKER_IMAGE,
            "python",
            "-I",
            "-c",
            _CONTAINER_BOOTSTRAP,
        ]

        start = time.perf_counter()
        # Pass only non-secret OS/CLI vars needed for docker.exe named-pipe connection on Windows;
        # the isolated container receives zero host environment variables or backend secrets.
        cli_env = {
            k: os.environ[k]
            for k in ("PATH", "SystemRoot", "WINDIR", "USERPROFILE", "HOME", "DOCKER_HOST", "DOCKER_CONTEXT")
            if k in os.environ
        }
        try:
            proc = subprocess.run(
                cmd,
                input=payload.encode("utf-8"),
                capture_output=True,
                timeout=timeout_sec + 2,
                env=cli_env,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            stdout = proc.stdout[:max_bytes].decode("utf-8", errors="replace")
            stderr = proc.stderr[:max_bytes].decode("utf-8", errors="replace")

            if proc.returncode == 125 and "Unable to find image" in stderr:
                return {
                    "sandbox_configured": False,
                    "sandbox_mode": "docker",
                    "status": "Sandbox Not Configured",
                    "stdout": "",
                    "stderr": stderr,
                    "execution_time_ms": elapsed_ms,
                    "message": (
                        f"Docker image '{settings.SANDBOX_DOCKER_IMAGE}' is not pulled yet. "
                        f"Run: docker pull {settings.SANDBOX_DOCKER_IMAGE}"
                    ),
                }

            if proc.returncode == 0:
                status = "Success"
            elif proc.returncode == 2:
                status = "Compilation Error"
            else:
                status = "Runtime Error"

            return {
                "sandbox_configured": True,
                "sandbox_mode": "docker",
                "status": status,
                "stdout": stdout,
                "stderr": stderr,
                "execution_time_ms": elapsed_ms,
                "message": None,
            }
        except subprocess.TimeoutExpired:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "sandbox_configured": True,
                "sandbox_mode": "docker",
                "status": "Time Limit Exceeded",
                "stdout": "",
                "stderr": f"Execution exceeded the {timeout_sec}s time limit.",
                "execution_time_ms": elapsed_ms,
                "message": f"Time Limit Exceeded ({timeout_sec}s).",
            }
        except Exception as exc:
            return {
                "sandbox_configured": True,
                "sandbox_mode": "docker",
                "status": "Runtime Error",
                "stdout": "",
                "stderr": f"Sandbox invocation failed: {exc}",
                "execution_time_ms": 0.0,
                "message": "Sandbox invocation failed.",
            }

    @staticmethod
    def normalize_output(text: str) -> str:
        lines = [line.rstrip() for line in (text or "").replace("\r\n", "\n").split("\n")]
        while lines and lines[-1] == "":
            lines.pop()
        return "\n".join(lines)

    @classmethod
    def evaluate_cases(
        cls,
        code: str,
        test_cases: List[Any],
        include_hidden_details: bool = False,
    ) -> Dict[str, Any]:
        configured, mode, msg = cls.get_status()
        if not configured:
            return {
                "sandbox_configured": False,
                "sandbox_mode": mode,
                "verdict": "Sandbox Not Configured",
                "passed_cases": 0,
                "total_cases": len(test_cases),
                "execution_time_ms": 0.0,
                "results": [],
                "message": msg,
            }

        results = []
        passed_count = 0
        total_time = 0.0
        overall_verdict = "Accepted"

        for idx, tc in enumerate(test_cases, start=1):
            run = cls.execute_python(code, tc.input_data)
            total_time += run["execution_time_ms"]

            if run["status"] in ("Time Limit Exceeded", "Compilation Error", "Runtime Error"):
                case_passed = False
                case_status = run["status"]
                if overall_verdict == "Accepted":
                    overall_verdict = run["status"]
            else:
                actual_norm = cls.normalize_output(run["stdout"])
                expected_norm = cls.normalize_output(tc.expected_output)
                case_passed = actual_norm == expected_norm
                case_status = "Passed" if case_passed else "Wrong Answer"
                if not case_passed and overall_verdict == "Accepted":
                    overall_verdict = "Wrong Answer"

            if case_passed:
                passed_count += 1

            is_hidden = bool(tc.is_hidden)
            if is_hidden and not include_hidden_details:
                results.append(
                    {
                        "case_number": idx,
                        "is_hidden": True,
                        "passed": case_passed,
                        "status": case_status,
                        "execution_time_ms": run["execution_time_ms"],
                        "input_data": None,
                        "expected_output": None,
                        "actual_output": None,
                        "error": run["stderr"] if not case_passed and run["status"] != "Wrong Answer" else None,
                    }
                )
            else:
                results.append(
                    {
                        "case_number": idx,
                        "is_hidden": is_hidden,
                        "passed": case_passed,
                        "status": case_status,
                        "execution_time_ms": run["execution_time_ms"],
                        "input_data": tc.input_data,
                        "expected_output": tc.expected_output,
                        "actual_output": run["stdout"],
                        "error": run["stderr"] or None,
                    }
                )

        return {
            "sandbox_configured": True,
            "sandbox_mode": "docker",
            "verdict": overall_verdict,
            "passed_cases": passed_count,
            "total_cases": len(test_cases),
            "execution_time_ms": round(total_time, 2),
            "results": results,
            "message": None,
        }
