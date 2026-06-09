from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    base_dir: Path
    default_remote: str = "origin"
    parallel: int = 4
    timeout: int = 300
    git_ssh_command: str | None = None


@dataclass(frozen=True)
class PartialSettings:
    base_dir: Path | None = None


@dataclass(frozen=True)
class Repository:
    name: str
    url: str
    group: str | None
    dir: str
    branch: str | None
    base_dir: Path

    @property
    def workdir(self) -> Path:
        return self.base_dir / self.dir


@dataclass(frozen=True)
class Config:
    settings: Settings
    repos: tuple[Repository, ...]
    groups: dict[str, PartialSettings] = field(default_factory=dict)


@dataclass(frozen=True)
class GitResult:
    args: tuple[str, ...]
    cwd: Path | None
    stdout: str
    stderr: str
    returncode: int | None
    elapsed: float
    timed_out: bool = False


@dataclass(frozen=True)
class RepoResult:
    repo_name: str
    status: str
    command: tuple[str, ...] = ()
    returncode: int | None = None
    stdout: str = ""
    stderr: str = ""
    message: str = ""


@dataclass(frozen=True)
class CommandResult:
    results: tuple[RepoResult, ...] = field(default_factory=tuple)
    interrupted: bool = False

    @property
    def success_count(self) -> int:
        return sum(1 for result in self.results if result.status == "success")

    @property
    def failed_count(self) -> int:
        return sum(1 for result in self.results if result.status == "failed")

    @property
    def skipped_count(self) -> int:
        return sum(1 for result in self.results if result.status == "skipped")

    @property
    def exit_code(self) -> int:
        if self.interrupted:
            return 130
        if self.failed_count:
            return 1
        return 0
