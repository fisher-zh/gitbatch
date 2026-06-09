from gitbatch.models import CommandResult, RepoResult, Repository
from gitbatch.operations.base import OperationContext
from gitbatch.reporter import aggregate_results


class ListOperation:
    name = "list"
    description = "List configured repositories"

    def run(self, context: OperationContext, repos: tuple[Repository, ...], args=None) -> CommandResult:
        results = [
            RepoResult(
                repo_name=repo.name,
                status="success",
                message=f"{repo.name} {repo.url} {repo.workdir}",
            )
            for repo in repos
        ]
        return aggregate_results(results)
