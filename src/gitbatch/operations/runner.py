from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed

from gitbatch.models import CommandResult, RepoResult, Repository
from gitbatch.reporter import aggregate_results


def run_for_repos(
    repos: tuple[Repository, ...],
    parallel: int,
    worker: Callable[[Repository], RepoResult],
) -> CommandResult:
    if not repos:
        return aggregate_results(())
    results: list[RepoResult] = []
    try:
        with ThreadPoolExecutor(max_workers=parallel) as executor:
            futures = [executor.submit(worker, repo) for repo in repos]
            for future in as_completed(futures):
                results.append(future.result())
    except KeyboardInterrupt:
        return aggregate_results(results, interrupted=True)
    return aggregate_results(results)
