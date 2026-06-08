from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from gitbatch.git import GitExecutor
from gitbatch.models import Config, CommandResult, Repository
from gitbatch.reporter import Reporter


@dataclass(frozen=True)
class OperationContext:
    config: Config
    executor: GitExecutor
    reporter: Reporter
    dry_run: bool = False
    verbose: bool = False
    log_file: Path | None = None


class Operation(Protocol):
    name: str
    description: str

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args: Any = None) -> CommandResult:
        ...
