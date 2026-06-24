from gitbatch.config import parse_config
from gitbatch.models import GitResult
from gitbatch.operations.base import OperationContext
from gitbatch.operations.sync import (
    SyncOperation,
    is_worktree_dirty,
    local_branch_exists,
    read_current_branch,
    read_origin_url,
    read_worktree_status,
    remote_branch_exists,
)
from gitbatch.reporter import Reporter


class FakeExecutor:
    def __init__(self, results=None):
        self.results = list(results or [])
        self.calls = []

    def run(self, args, cwd=None):
        self.calls.append((list(args), cwd))
        if self.results:
            return self.results.pop(0)
        return GitResult(tuple(args), cwd, "", "", 0, 0.0)


class GuardedExecutor(FakeExecutor):
    MUTATING = {
        ("clone",),
        ("remote", "add"),
        ("remote", "set-url"),
        ("switch",),
        ("pull",),
    }

    def run(self, args, cwd=None):
        if any(tuple(args[: len(command)]) == command for command in self.MUTATING):
            raise AssertionError(f"mutating command executed: {args}")
        return super().run(args, cwd)


def git_result(args, cwd, stdout="", stderr="", returncode=0):
    return GitResult(tuple(args), cwd, stdout, stderr, returncode, 0.0)


def make_context(tmp_path, executor=None, dry_run=False, branch="main"):
    config = parse_config(
        {
            "settings": {"base_dir": str(tmp_path), "default_remote": "origin"},
            "repos": [
                {"name": "repo1", "url": "git@example.com:org/repo1.git", "branch": branch},
            ],
        }
    )
    return OperationContext(
        config=config,
        executor=executor or FakeExecutor(),
        reporter=Reporter(),
        dry_run=dry_run,
    )


def make_git_repo(tmp_path):
    repo_dir = tmp_path / "repo1"
    (repo_dir / ".git").mkdir(parents=True)
    return repo_dir


def test_git_helpers(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("rev-parse",), repo_dir, "", "", 0),
            git_result(("rev-parse",), repo_dir, "", "", 1),
            git_result(("status",), repo_dir, " M file.txt\n"),
        ]
    )
    context = make_context(tmp_path, executor)
    repo = context.config.repos[0]

    assert read_origin_url(context, repo).stdout.strip() == "git@example.com:org/repo1.git"
    assert read_current_branch(context, repo).stdout.strip() == "main"
    assert local_branch_exists(context, repo, "main") is True
    assert remote_branch_exists(context, repo, "origin", "missing") is False
    assert is_worktree_dirty(read_worktree_status(context, repo)) is True


def test_sync_missing_workdir_clones(tmp_path):
    executor = FakeExecutor([git_result(("clone",), None)])
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert executor.calls[0][0] == ["clone", "--branch", "main", "git@example.com:org/repo1.git", str(tmp_path / "repo1")]


def test_sync_fails_non_git_directory(tmp_path):
    (tmp_path / "repo1").mkdir()
    context = make_context(tmp_path)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "failed"
    assert "不是 Git 仓库" in result.results[0].message


def test_sync_updates_origin_url(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/old.git\n"),
            git_result(("remote",), repo_dir),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert ["remote", "set-url", "origin", "git@example.com:org/repo1.git"] in [call[0] for call in executor.calls]
    assert "已更新 origin URL" in result.results[0].message


def test_sync_adds_missing_origin(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "", "No such remote", 2),
            git_result(("remote",), repo_dir),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert ["remote", "add", "origin", "git@example.com:org/repo1.git"] in [call[0] for call in executor.calls]


def test_sync_switches_existing_local_branch(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "dev\n"),
            git_result(("status",), repo_dir),
            git_result(("rev-parse",), repo_dir, "", "", 0),
            git_result(("switch",), repo_dir),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert ["switch", "main"] in [call[0] for call in executor.calls]


def test_sync_creates_tracking_branch(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "dev\n"),
            git_result(("status",), repo_dir),
            git_result(("rev-parse",), repo_dir, "", "", 1),
            git_result(("rev-parse",), repo_dir, "", "", 0),
            git_result(("switch",), repo_dir),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert ["switch", "-c", "main", "--track", "origin/main"] in [call[0] for call in executor.calls]


def test_sync_fails_when_remote_branch_missing(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "dev\n"),
            git_result(("status",), repo_dir),
            git_result(("rev-parse",), repo_dir, "", "", 1),
            git_result(("rev-parse",), repo_dir, "", "", 1),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "failed"
    assert "远端不存在分支 main" in result.results[0].message


def test_sync_skips_dirty_worktree_before_switch(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "dev\n"),
            git_result(("status",), repo_dir, " M file.txt\n"),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"
    assert "跳过分支切换" in result.results[0].message


def test_sync_skips_dirty_worktree_before_pull(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("status",), repo_dir, "?? file.txt\n"),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"
    assert "跳过拉取" in result.results[0].message


def test_sync_fast_forward_failure(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir, "", "fatal: Not possible to fast-forward", 1),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "failed"
    assert "Not possible" in result.results[0].stderr


def test_sync_already_in_sync(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = FakeExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "main\n"),
            git_result(("status",), repo_dir),
            git_result(("pull",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert result.results[0].message == "已是最新"


def test_sync_dry_run_does_not_mutate(tmp_path):
    repo_dir = make_git_repo(tmp_path)
    executor = GuardedExecutor(
        [
            git_result(("remote",), repo_dir, "git@example.com:org/repo1.git\n"),
            git_result(("rev-parse",), repo_dir, "dev\n"),
            git_result(("status",), repo_dir),
            git_result(("rev-parse",), repo_dir, "", "", 0),
            git_result(("status",), repo_dir),
        ]
    )
    context = make_context(tmp_path, executor, dry_run=True)

    result = SyncOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"
    assert "dry-run" in result.results[0].message
    assert "git switch main" in result.results[0].message
    assert "git pull --ff-only origin main" in result.results[0].message
