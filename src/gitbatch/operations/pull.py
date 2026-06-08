from dataclasses import dataclass

from gitbatch.models import CommandResult, RepoResult, Repository
from gitbatch.operations.base import OperationContext
from gitbatch.operations.runner import run_for_repos
from gitbatch.repo import DirectoryState, classify_directory


@dataclass(frozen=True)
class PullArgs:
    rebase: bool = False


class PullOperation:
    name = "pull"
    description = "批量拉取"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args: PullArgs | None = None) -> CommandResult:
        pull_args = args or PullArgs()
        return run_for_repos(repos, context.config.settings.parallel, lambda repo: self._run_one(context, repo, pull_args))

    def _run_one(self, context: OperationContext, repo: Repository, args: PullArgs) -> RepoResult:
        if classify_directory(repo.workdir) != DirectoryState.GIT_REPO:
            return RepoResult(repo.name, "failed", message="目标目录不是 Git 仓库")
        dirty = context.executor.run(["status", "--porcelain"], cwd=repo.workdir)
        if dirty.returncode != 0:
            return RepoResult(repo.name, "failed", ("status", "--porcelain"), dirty.returncode, dirty.stdout, dirty.stderr, "执行失败")
        if dirty.stdout.strip():
            return RepoResult(repo.name, "skipped", message="工作区有未提交变更")
        branch = repo.branch or self._current_branch(context, repo)
        command = self._command(context, branch, args.rebase)
        if context.dry_run:
            return RepoResult(repo.name, "skipped", tuple(command), message="dry-run：将执行 pull")
        result = context.executor.run(command, cwd=repo.workdir)
        status = "success" if result.returncode == 0 else "failed"
        message = "拉取成功" if status == "success" else "执行失败"
        return RepoResult(repo.name, status, tuple(command), result.returncode, result.stdout, result.stderr, message)

    def _current_branch(self, context: OperationContext, repo: Repository) -> str:
        result = context.executor.run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo.workdir)
        return result.stdout.strip()

    def _command(self, context: OperationContext, branch: str, rebase: bool) -> list[str]:
        mode = "--rebase" if rebase else "--ff-only"
        return ["pull", mode, context.config.settings.default_remote, branch]
