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
    description = "Pull repositories"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args: PullArgs | None = None) -> CommandResult:
        pull_args = args or PullArgs()
        return run_for_repos(repos, context.config.settings.parallel, lambda repo: self._run_one(context, repo, pull_args))

    def _run_one(self, context: OperationContext, repo: Repository, args: PullArgs) -> RepoResult:
        if classify_directory(repo.workdir) != DirectoryState.GIT_REPO:
            return RepoResult(repo.name, "failed", message="Target directory is not a Git repository")
        dirty = context.executor.run(["status", "--porcelain"], cwd=repo.workdir)
        if dirty.returncode != 0:
            return RepoResult(repo.name, "failed", ("status", "--porcelain"), dirty.returncode, dirty.stdout, dirty.stderr, "Command failed")
        if dirty.stdout.strip():
            return RepoResult(repo.name, "skipped", message="Working tree has uncommitted changes")
        branch = repo.branch or self._current_branch(context, repo)
        command = self._command(context, branch, args.rebase)
        if context.dry_run:
            return RepoResult(repo.name, "skipped", tuple(command), message="dry-run: would run pull")
        result = context.executor.run(command, cwd=repo.workdir)
        status = "success" if result.returncode == 0 else "failed"
        message = "Pull succeeded" if status == "success" else "Command failed"
        return RepoResult(repo.name, status, tuple(command), result.returncode, result.stdout, result.stderr, message)

    def _current_branch(self, context: OperationContext, repo: Repository) -> str:
        result = context.executor.run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo.workdir)
        return result.stdout.strip()

    def _command(self, context: OperationContext, branch: str, rebase: bool) -> list[str]:
        mode = "--rebase" if rebase else "--ff-only"
        return ["pull", mode, context.config.settings.default_remote, branch]
