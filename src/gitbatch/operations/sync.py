from gitbatch.models import CommandResult, GitResult, RepoResult, Repository
from gitbatch.operations.base import OperationContext
from gitbatch.operations.runner import run_for_repos
from gitbatch.repo import DirectoryState, classify_directory


class SyncOperation:
    name = "sync"
    description = "Sync repositories with config"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args=None) -> CommandResult:
        return run_for_repos(repos, context.config.settings.parallel, lambda repo: self._run_one(context, repo))

    def _run_one(self, context: OperationContext, repo: Repository) -> RepoResult:
        state = classify_directory(repo.workdir)
        if state == DirectoryState.MISSING:
            return self._clone(context, repo)
        if state == DirectoryState.NON_GIT:
            return RepoResult(repo.name, "failed", message="目标目录不是 Git 仓库")

        actions: list[str] = []
        planned: list[list[str]] = []

        remote_result = read_origin_url(context, repo)
        if remote_result.returncode == 0:
            origin_url = remote_result.stdout.strip()
            if origin_url != repo.url:
                command = ["remote", "set-url", "origin", repo.url]
                if context.dry_run:
                    planned.append(command)
                else:
                    result = context.executor.run(command, cwd=repo.workdir)
                    if result.returncode != 0:
                        return self._failed(repo, result, "更新 origin URL 失败")
                actions.append("已更新 origin URL")
        else:
            command = ["remote", "add", "origin", repo.url]
            if context.dry_run:
                planned.append(command)
            else:
                result = context.executor.run(command, cwd=repo.workdir)
                if result.returncode != 0:
                    return self._failed(repo, result, "新增 origin 失败")
            actions.append("已新增 origin")

        current_result = read_current_branch(context, repo)
        if current_result.returncode != 0:
            return self._failed(repo, current_result, "读取当前分支失败")
        current_branch = current_result.stdout.strip()
        target_branch = repo.branch or current_branch

        if current_branch != target_branch:
            dirty_result = read_worktree_status(context, repo)
            if dirty_result.returncode != 0:
                return self._failed(repo, dirty_result, "读取工作区状态失败")
            if is_worktree_dirty(dirty_result):
                return RepoResult(repo.name, "skipped", message="工作区有未提交改动，跳过分支切换")

            if local_branch_exists(context, repo, target_branch):
                command = ["switch", target_branch]
            elif remote_branch_exists(context, repo, context.config.settings.default_remote, target_branch):
                command = [
                    "switch",
                    "-c",
                    target_branch,
                    "--track",
                    f"{context.config.settings.default_remote}/{target_branch}",
                ]
            else:
                return RepoResult(repo.name, "failed", message=f"远端不存在分支 {target_branch}")

            if context.dry_run:
                planned.append(command)
            else:
                result = context.executor.run(command, cwd=repo.workdir)
                if result.returncode != 0:
                    return self._failed(repo, result, "切换分支失败")
            actions.append(f"已切换到 {target_branch}")

        dirty_result = read_worktree_status(context, repo)
        if dirty_result.returncode != 0:
            return self._failed(repo, dirty_result, "读取工作区状态失败")
        if is_worktree_dirty(dirty_result):
            return RepoResult(repo.name, "skipped", message="工作区有未提交改动，跳过拉取")

        pull_command = ["pull", "--ff-only", context.config.settings.default_remote, target_branch]
        if context.dry_run:
            planned.append(pull_command)
            return RepoResult(repo.name, "skipped", tuple(planned[0]), message=f"dry-run: 计划执行 {self._message(planned)}")

        pull_result = context.executor.run(pull_command, cwd=repo.workdir)
        if pull_result.returncode != 0:
            return self._failed(repo, pull_result, "拉取失败")
        if actions or pull_result.stdout.strip():
            actions.append("已拉取最新代码")
        return RepoResult(repo.name, "success", tuple(pull_command), pull_result.returncode, pull_result.stdout, pull_result.stderr, self._message(actions))

    def _clone(self, context: OperationContext, repo: Repository) -> RepoResult:
        command = ["clone", "--branch", repo.branch, repo.url, str(repo.workdir)] if repo.branch else ["clone", repo.url, str(repo.workdir)]
        if context.dry_run:
            return RepoResult(repo.name, "skipped", tuple(command), message="dry-run: 计划克隆仓库")
        result = context.executor.run(command)
        if result.returncode != 0:
            return self._failed(repo, result, "克隆失败")
        return RepoResult(repo.name, "success", tuple(command), result.returncode, result.stdout, result.stderr, "已克隆")

    def _failed(self, repo: Repository, result: GitResult, message: str) -> RepoResult:
        return RepoResult(repo.name, "failed", tuple(result.args), result.returncode, result.stdout, result.stderr, message)

    def _message(self, actions: list[str] | list[list[str]]) -> str:
        if not actions:
            return "已是最新"
        if isinstance(actions[0], list):
            return "；".join("git " + " ".join(action) for action in actions)
        return "；".join(actions)


def read_origin_url(context: OperationContext, repo: Repository) -> GitResult:
    return context.executor.run(["remote", "get-url", "origin"], cwd=repo.workdir)


def read_current_branch(context: OperationContext, repo: Repository) -> GitResult:
    return context.executor.run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo.workdir)


def local_branch_exists(context: OperationContext, repo: Repository, branch: str) -> bool:
    result = context.executor.run(["rev-parse", "--verify", f"refs/heads/{branch}"], cwd=repo.workdir)
    return result.returncode == 0


def remote_branch_exists(context: OperationContext, repo: Repository, remote: str, branch: str) -> bool:
    result = context.executor.run(["rev-parse", "--verify", f"refs/remotes/{remote}/{branch}"], cwd=repo.workdir)
    return result.returncode == 0


def read_worktree_status(context: OperationContext, repo: Repository) -> GitResult:
    return context.executor.run(["status", "--porcelain"], cwd=repo.workdir)


def is_worktree_dirty(result: GitResult) -> bool:
    return bool(result.stdout.strip())
