import subprocess
from pathlib import Path

from gitbatch.git import GitExecutor
from gitbatch.redact import redact_credentials


def test_git_executor_uses_argument_list_without_shell(monkeypatch):
    calls = {}

    def fake_run(command, **kwargs):
        calls["command"] = command
        calls["kwargs"] = kwargs
        return subprocess.CompletedProcess(command, 0, "ok", "")

    monkeypatch.setattr(subprocess, "run", fake_run)

    result = GitExecutor(timeout=10).run(["status", "--short"], cwd=Path("/tmp/repo"))

    assert calls["command"] == ["git", "status", "--short"]
    assert calls["kwargs"]["shell"] is False
    assert calls["kwargs"]["cwd"] == Path("/tmp/repo")
    assert result.args == ("status", "--short")
    assert result.stdout == "ok"
    assert result.returncode == 0


def test_git_executor_inherits_environment_and_sets_ssh_command(monkeypatch):
    monkeypatch.setenv("SSH_AUTH_SOCK", "/tmp/agent.sock")
    executor = GitExecutor(git_ssh_command="ssh -i ~/.ssh/id_ed25519")

    env = executor.build_env()

    assert env["SSH_AUTH_SOCK"] == "/tmp/agent.sock"
    assert env["GIT_SSH_COMMAND"] == "ssh -i ~/.ssh/id_ed25519"


def test_git_executor_returns_timeout_result(monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd=args[0], timeout=1, output="out", stderr="err")

    monkeypatch.setattr(subprocess, "run", fake_run)

    result = GitExecutor(timeout=1).run(["status"])

    assert result.timed_out is True
    assert result.returncode is None
    assert result.stdout == "out"
    assert result.stderr == "err"


def test_redact_credentials_from_urls():
    text = "clone https://user:token@example.com/repo.git and https://token@example.com/x.git"

    assert redact_credentials(text) == "clone https://***@example.com/repo.git and https://***@example.com/x.git"
