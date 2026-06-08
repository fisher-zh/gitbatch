import os
import subprocess
import time
from pathlib import Path
from typing import Mapping

from gitbatch.models import GitResult


class GitExecutor:
    def __init__(self, timeout: int = 300, git_ssh_command: str | None = None):
        self.timeout = timeout
        self.git_ssh_command = git_ssh_command

    def build_env(self) -> dict[str, str]:
        env = dict(os.environ)
        if self.git_ssh_command is not None:
            env["GIT_SSH_COMMAND"] = self.git_ssh_command
        return env

    def run(self, args: list[str] | tuple[str, ...], cwd: Path | None = None) -> GitResult:
        command = ["git", *args]
        start = time.monotonic()
        try:
            completed = subprocess.run(
                command,
                cwd=cwd,
                env=self.build_env(),
                text=True,
                capture_output=True,
                timeout=self.timeout,
                shell=False,
            )
            elapsed = time.monotonic() - start
            return GitResult(
                args=tuple(args),
                cwd=cwd,
                stdout=completed.stdout,
                stderr=completed.stderr,
                returncode=completed.returncode,
                elapsed=elapsed,
            )
        except subprocess.TimeoutExpired as exc:
            elapsed = time.monotonic() - start
            stdout = exc.stdout or ""
            stderr = exc.stderr or ""
            if isinstance(stdout, bytes):
                stdout = stdout.decode(errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode(errors="replace")
            return GitResult(
                args=tuple(args),
                cwd=cwd,
                stdout=stdout,
                stderr=stderr,
                returncode=None,
                elapsed=elapsed,
                timed_out=True,
            )
