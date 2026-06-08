from gitbatch.models import CommandResult, RepoResult, Repository
from gitbatch.operations.base import OperationContext
from gitbatch.operations.runner import run_for_repos
from gitbatch.repo import DirectoryState, classify_directory


class StatusOperation:
    name = "status"
    description = "显示本地状态"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args=None) -> CommandResult:
        return run_for_repos(repos, context.config.settings.parallel, lambda repo: self._run_one(context, repo))

    def _run_one(self, context: OperationContext, repo: Repository) -> RepoResult:
        if classify_directory(repo.workdir) != DirectoryState.GIT_REPO:
            return RepoResult(repo.name, "failed", message="目标目录不是 Git 仓库")
        branch = context.executor.run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo.workdir)
        porcelain = context.executor.run(["status", "--porcelain=v1", "--branch"], cwd=repo.workdir)
        status = "success" if branch.returncode == 0 and porcelain.returncode == 0 else "failed"
        message = self._message(branch.stdout, porcelain.stdout) if status == "success" else "执行失败"
        return RepoResult(
            repo.name,
            status,
            ("status", "--porcelain=v1", "--branch"),
            porcelain.returncode,
            porcelain.stdout,
            porcelain.stderr,
            message,
        )

    def _message(self, branch_stdout: str, status_stdout: str) -> str:
        branch = branch_stdout.strip()
        lines = [line for line in status_stdout.splitlines() if not line.startswith("##")]
        state = "工作区干净" if not lines else "存在变更"
        return f"branch {branch}，{state}"
