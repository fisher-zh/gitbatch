from pathlib import Path

import click

from gitbatch.models import CommandResult, RepoResult
from gitbatch.redact import redact_credentials

STATUS_LABELS = {
    "success": "成功",
    "failed": "失败",
    "skipped": "跳过",
}


def aggregate_results(results: list[RepoResult] | tuple[RepoResult, ...], interrupted: bool = False) -> CommandResult:
    return CommandResult(results=tuple(results), interrupted=interrupted)


class Reporter:
    def __init__(self, verbose: bool = False, log_file: Path | None = None):
        self.verbose = verbose
        self.log_file = log_file

    def report_repo(self, result: RepoResult) -> None:
        label = STATUS_LABELS.get(result.status, result.status)
        message = redact_credentials(result.message)
        click.echo(f"[{result.repo_name}] {label}" + (f"：{message}" if message else ""))
        if self.verbose:
            self._print_verbose(result)
        if self.log_file is not None:
            self._write_log(result)

    def report_summary(self, command_result: CommandResult) -> None:
        click.echo(
            f"汇总：成功 {command_result.success_count} 个，"
            f"跳过 {command_result.skipped_count} 个，失败 {command_result.failed_count} 个"
        )

    def report_command(self, command_result: CommandResult) -> None:
        for result in command_result.results:
            self.report_repo(result)
        self.report_summary(command_result)

    def _print_verbose(self, result: RepoResult) -> None:
        for line in self._detail_lines(result):
            click.echo(line)

    def _write_log(self, result: RepoResult) -> None:
        assert self.log_file is not None
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with self.log_file.open("a") as file:
            for line in self._detail_lines(result):
                file.write(f"{line}\n")

    def _detail_lines(self, result: RepoResult) -> list[str]:
        command = "git " + " ".join(result.command) if result.command else ""
        return [
            redact_credentials(f"[{result.repo_name}] 执行命令：{command}"),
            f"[{result.repo_name}] 退出码：{result.returncode}",
            redact_credentials(f"[{result.repo_name}] stdout：{result.stdout}"),
            redact_credentials(f"[{result.repo_name}] stderr：{result.stderr}"),
        ]
