from pathlib import Path
from typing import Any

import click

from gitbatch.config import load_config, resolve_config_path
from gitbatch.errors import ConfigError, SelectionError
from gitbatch.git import GitExecutor
from gitbatch.operations.base import OperationContext
from gitbatch.operations.clone import CloneOperation
from gitbatch.operations.list import ListOperation
from gitbatch.operations.pull import PullArgs, PullOperation
from gitbatch.operations.status import StatusOperation
from gitbatch.operations.sync import SyncOperation
from gitbatch.repo import select_repos
from gitbatch.reporter import Reporter

OPERATIONS = {
    "list": ListOperation(),
    "clone": CloneOperation(),
    "status": StatusOperation(),
    "pull": PullOperation(),
    "sync": SyncOperation(),
}


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.option("--config", "config_path", type=click.Path(path_type=Path), default=None)
@click.option("--group", "group_name", default=None)
@click.option("--repo", "repo_names", multiple=True)
@click.option("--parallel", "parallel", type=click.IntRange(min=1), default=None)
@click.option("--dry-run", is_flag=True, default=False)
@click.option("--verbose", is_flag=True, default=False)
@click.option("--log-file", type=click.Path(path_type=Path), default=None)
@click.pass_context
def cli(
    ctx: click.Context,
    config_path: Path | None,
    group_name: str | None,
    repo_names: tuple[str, ...],
    parallel: int | None,
    dry_run: bool,
    verbose: bool,
    log_file: Path | None,
) -> None:
    ctx.ensure_object(dict)
    ctx.obj.update(
        config_path=config_path,
        group_name=group_name,
        repo_names=repo_names,
        parallel=parallel,
        dry_run=dry_run,
        verbose=verbose,
        log_file=log_file,
    )


def run_operation(operation_name: str, args: Any = None) -> None:
    try:
        context, repos = build_context()
        result = OPERATIONS[operation_name].run(context, repos, args)
        context.reporter.report_command(result)
        raise click.exceptions.Exit(result.exit_code)
    except (ConfigError, SelectionError) as exc:
        click.echo(str(exc), err=True)
        raise click.exceptions.Exit(exc.exit_code) from exc
    except KeyboardInterrupt as exc:
        click.echo("Interrupted by user", err=True)
        raise click.exceptions.Exit(130) from exc


def build_context() -> tuple[OperationContext, tuple]:
    ctx = click.get_current_context()
    options = ctx.obj
    resolved_path = resolve_config_path(options["config_path"])
    if options["verbose"]:
        click.echo(f"Loaded config: {resolved_path}")
    config = load_config(resolved_path)
    if options["parallel"] is not None:
        config = replace_parallel(config, options["parallel"])
    repos = select_repos(config.repos, options["group_name"], options["repo_names"])
    reporter = Reporter(verbose=options["verbose"], log_file=options["log_file"])
    executor = GitExecutor(timeout=config.settings.timeout, git_ssh_command=config.settings.git_ssh_command)
    return (
        OperationContext(
            config=config,
            executor=executor,
            reporter=reporter,
            dry_run=options["dry_run"],
            verbose=options["verbose"],
            log_file=options["log_file"],
        ),
        repos,
    )


def replace_parallel(config, parallel: int):
    from dataclasses import replace

    return replace(config, settings=replace(config.settings, parallel=parallel))


@cli.command("list")
def list_command() -> None:
    run_operation("list")


@cli.command("clone")
def clone_command() -> None:
    run_operation("clone")


@cli.command("status")
def status_command() -> None:
    run_operation("status")


@cli.command("pull")
@click.option("--rebase", is_flag=True, default=False)
def pull_command(rebase: bool) -> None:
    run_operation("pull", PullArgs(rebase=rebase))


@cli.command("sync")
@click.option("--group", "group_name", default=None)
@click.option("--repo", "repo_names", multiple=True)
@click.option("--parallel", "parallel", type=click.IntRange(min=1), default=None)
@click.option("--dry-run", "dry_run", is_flag=True, default=None)
@click.pass_context
def sync_command(
    ctx: click.Context,
    group_name: str | None,
    repo_names: tuple[str, ...],
    parallel: int | None,
    dry_run: bool | None,
) -> None:
    if group_name is not None:
        ctx.obj["group_name"] = group_name
    if repo_names:
        ctx.obj["repo_names"] = repo_names
    if parallel is not None:
        ctx.obj["parallel"] = parallel
    if dry_run is not None:
        ctx.obj["dry_run"] = dry_run
    run_operation("sync")
