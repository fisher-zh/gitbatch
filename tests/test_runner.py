from pathlib import Path

from gitbatch.models import RepoResult, Repository
from gitbatch.operations.runner import run_for_repos


def make_repo(name):
    return Repository(name, "url", None, name, None, Path("/tmp"))


def test_run_for_repos_collects_all_results_despite_failures():
    repos = (make_repo("repo1"), make_repo("repo2"))

    def worker(repo):
        status = "failed" if repo.name == "repo1" else "success"
        return RepoResult(repo.name, status)

    result = run_for_repos(repos, parallel=2, worker=worker)

    assert result.failed_count == 1
    assert result.success_count == 1
    assert {repo_result.repo_name for repo_result in result.results} == {"repo1", "repo2"}


def test_run_for_repos_handles_keyboard_interrupt():
    repos = (make_repo("repo1"),)

    def worker(repo):
        raise KeyboardInterrupt

    result = run_for_repos(repos, parallel=1, worker=worker)

    assert result.interrupted is True
    assert result.exit_code == 130
