from pathlib import Path

from gitbatch.config import parse_config
from gitbatch.git import GitExecutor
from gitbatch.models import GitResult
from gitbatch.operations.base import OperationContext
from gitbatch.operations.clone import CloneOperation
from gitbatch.operations.list import ListOperation
from gitbatch.operations.pull import PullArgs, PullOperation
from gitbatch.operations.status import StatusOperation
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


def make_context(tmp_path, executor=None, dry_run=False):
    config = parse_config(
        {
            "settings": {"base_dir": str(tmp_path), "default_remote": "origin"},
            "repos": [
                {"name": "repo1", "url": "git@example.com:org/repo1.git", "branch": "main"},
            ],
        }
    )
    return OperationContext(
        config=config,
        executor=executor or FakeExecutor(),
        reporter=Reporter(),
        dry_run=dry_run,
    )


def test_list_operation_outputs_repositories(tmp_path):
    context = make_context(tmp_path)

    result = ListOperation().run(context, context.config.repos)

    assert result.exit_code == 0
    assert result.results[0].repo_name == "repo1"
    assert "git@example.com:org/repo1.git" in result.results[0].message


def test_clone_missing_directory_runs_git_clone(tmp_path):
    executor = FakeExecutor([GitResult(("clone",), None, "", "", 0, 0.0)])
    context = make_context(tmp_path, executor)

    result = CloneOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert executor.calls[0][0][:3] == ["clone", "--branch", "main"]


def test_clone_skips_existing_git_repo(tmp_path):
    repo_dir = tmp_path / "repo1"
    (repo_dir / ".git").mkdir(parents=True)
    context = make_context(tmp_path)

    result = CloneOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"


def test_clone_fails_existing_non_git_directory(tmp_path):
    (tmp_path / "repo1").mkdir()
    context = make_context(tmp_path)

    result = CloneOperation().run(context, context.config.repos)

    assert result.results[0].status == "failed"


def test_status_reports_clean_repo(tmp_path):
    repo_dir = tmp_path / "repo1"
    (repo_dir / ".git").mkdir(parents=True)
    executor = FakeExecutor(
        [
            GitResult(("rev-parse",), repo_dir, "main\n", "", 0, 0.0),
            GitResult(("status",), repo_dir, "## main...origin/main\n", "", 0, 0.0),
        ]
    )
    context = make_context(tmp_path, executor)

    result = StatusOperation().run(context, context.config.repos)

    assert result.results[0].status == "success"
    assert "branch main" in result.results[0].message
    assert "working tree clean" in result.results[0].message


def test_pull_skips_dirty_worktree(tmp_path):
    repo_dir = tmp_path / "repo1"
    (repo_dir / ".git").mkdir(parents=True)
    executor = FakeExecutor([GitResult(("status",), repo_dir, " M file.txt\n", "", 0, 0.0)])
    context = make_context(tmp_path, executor)

    result = PullOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"
    assert "uncommitted changes" in result.results[0].message


def test_pull_uses_rebase_and_configured_branch(tmp_path):
    repo_dir = tmp_path / "repo1"
    (repo_dir / ".git").mkdir(parents=True)
    executor = FakeExecutor(
        [
            GitResult(("status",), repo_dir, "", "", 0, 0.0),
            GitResult(("pull",), repo_dir, "", "", 0, 0.0),
        ]
    )
    context = make_context(tmp_path, executor)

    result = PullOperation().run(context, context.config.repos, PullArgs(rebase=True))

    assert result.results[0].status == "success"
    assert executor.calls[1][0] == ["pull", "--rebase", "origin", "main"]


def test_dry_run_clone_does_not_execute_git(tmp_path):
    executor = FakeExecutor()
    context = make_context(tmp_path, executor, dry_run=True)

    result = CloneOperation().run(context, context.config.repos)

    assert result.results[0].status == "skipped"
    assert executor.calls == []
