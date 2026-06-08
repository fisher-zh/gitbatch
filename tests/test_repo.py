from pathlib import Path

import pytest

from gitbatch.errors import SelectionError
from gitbatch.models import Repository
from gitbatch.repo import DirectoryState, classify_directory, resolve_workdir, select_repos


def make_repo(name, group=None, base_dir=Path("/tmp/projects")):
    return Repository(
        name=name,
        url=f"git@example.com:org/{name}.git",
        group=group,
        dir=name,
        branch=None,
        base_dir=base_dir,
    )


def test_select_repos_by_group():
    repos = (make_repo("repo1", "work"), make_repo("repo2", "personal"))

    selected = select_repos(repos, group="work")

    assert [repo.name for repo in selected] == ["repo1"]


def test_select_repos_by_repeated_names():
    repos = (make_repo("repo1"), make_repo("repo2"), make_repo("repo3"))

    selected = select_repos(repos, repo_names=("repo1", "repo3"))

    assert [repo.name for repo in selected] == ["repo1", "repo3"]


def test_missing_selected_repo_raises():
    with pytest.raises(SelectionError):
        select_repos((make_repo("repo1"),), repo_names=("missing",))


def test_resolve_workdir():
    repo = make_repo("repo1", base_dir=Path("/tmp/projects"))

    assert resolve_workdir(repo) == Path("/tmp/projects/repo1")


def test_classify_missing_directory(tmp_path):
    assert classify_directory(tmp_path / "missing") == DirectoryState.MISSING


def test_classify_git_repository(tmp_path):
    repo_dir = tmp_path / "repo"
    (repo_dir / ".git").mkdir(parents=True)

    assert classify_directory(repo_dir) == DirectoryState.GIT_REPO


def test_classify_non_git_directory(tmp_path):
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()

    assert classify_directory(repo_dir) == DirectoryState.NON_GIT
