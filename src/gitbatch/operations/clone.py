from gitbatch.models import CommandResult, RepoResult, Repository
from gitbatch.operations.base import OperationContext
from gitbatch.operations.runner import run_for_repos
from gitbatch.repo import DirectoryState, classify_directory


class CloneOperation:
    name = "clone"
    description = "Clone repositories"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args=None) -> CommandResult:
        return run_for_repos(repos, context.config.settings.parallel, lambda repo: self._run_one(context, repo))

    def _run_one(self, context: OperationContext, repo: Repository) -> RepoResult:
        state = classify_directory(repo.workdir)
        command = self._command(repo)
        if state == DirectoryState.GIT_REPO:
            return RepoResult(repo.name, "skipped", tuple(command), message="Target directory already exists")
        if state == DirectoryState.NON_GIT:
            return RepoResult(repo.name, "failed", tuple(command), message="Target directory is not a Git repository")
        if context.dry_run:
            return RepoResult(repo.name, "skipped", tuple(command), message="dry-run: would run clone")
        result = context.executor.run(command)
        status = "success" if result.returncode == 0 else "failed"
        message = "Clone succeeded" if status == "success" else "Command failed"
        return RepoResult(repo.name, status, tuple(command), result.returncode, result.stdout, result.stderr, message)

    def _command(self, repo: Repository) -> list[str]:
        if repo.branch:
            return ["clone", "--branch", repo.branch, repo.url, str(repo.workdir)]
        return ["clone", repo.url, str(repo.workdir)]
