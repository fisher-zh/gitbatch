from enum import Enum
from pathlib import Path

from gitbatch.errors import SelectionError
from gitbatch.models import Repository


class DirectoryState(str, Enum):
    MISSING = "missing"
    GIT_REPO = "git_repo"
    NON_GIT = "non_git"


def select_repos(
    repos: tuple[Repository, ...],
    group: str | None = None,
    repo_names: tuple[str, ...] = (),
) -> tuple[Repository, ...]:
    selected = repos
    if group is not None:
        selected = tuple(repo for repo in selected if repo.group == group)
    if repo_names:
        names = set(repo_names)
        existing = {repo.name for repo in repos}
        missing = sorted(names - existing)
        if missing:
            raise SelectionError(f"Repo not found: {', '.join(missing)}")
        selected = tuple(repo for repo in selected if repo.name in names)
    return selected


def resolve_workdir(repo: Repository) -> Path:
    return repo.workdir


def classify_directory(path: Path) -> DirectoryState:
    if not path.exists():
        return DirectoryState.MISSING
    if is_git_repo(path):
        return DirectoryState.GIT_REPO
    return DirectoryState.NON_GIT


def is_git_repo(path: Path) -> bool:
    return path.is_dir() and ((path / ".git").exists() or (path / "HEAD").exists() and (path / "objects").is_dir())
