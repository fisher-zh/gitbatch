from gitbatch.models import RepoResult
from gitbatch.reporter import Reporter, aggregate_results


def test_aggregate_results_and_exit_code():
    command_result = aggregate_results(
        (
            RepoResult(repo_name="repo1", status="success"),
            RepoResult(repo_name="repo2", status="skipped"),
            RepoResult(repo_name="repo3", status="failed"),
        )
    )

    assert command_result.success_count == 1
    assert command_result.skipped_count == 1
    assert command_result.failed_count == 1
    assert command_result.exit_code == 1


def test_success_and_skip_exit_code_zero():
    command_result = aggregate_results(
        (
            RepoResult(repo_name="repo1", status="success"),
            RepoResult(repo_name="repo2", status="skipped"),
        )
    )

    assert command_result.exit_code == 0


def test_interrupted_exit_code():
    command_result = aggregate_results((), interrupted=True)

    assert command_result.exit_code == 130


def test_reporter_outputs_english_summary(capsys):
    reporter = Reporter()
    command_result = aggregate_results(
        (
            RepoResult(repo_name="repo1", status="success", message="Clone succeeded"),
            RepoResult(repo_name="repo2", status="skipped", message="Target directory already exists"),
        )
    )

    reporter.report_command(command_result)

    output = capsys.readouterr().out
    assert "[repo1] success: Clone succeeded" in output
    assert "[repo2] skipped: Target directory already exists" in output
    assert "Summary: success 1, skipped 1, failed 0" in output


def test_verbose_and_log_file_redact_credentials(capsys, tmp_path):
    log_file = tmp_path / "gitbatch.log"
    reporter = Reporter(verbose=True, log_file=log_file)
    result = RepoResult(
        repo_name="repo1",
        status="failed",
        command=("clone", "https://user:token@example.com/repo.git"),
        returncode=128,
        stdout="",
        stderr="failed https://user:token@example.com/repo.git",
        message="Command failed",
    )

    reporter.report_repo(result)

    output = capsys.readouterr().out
    log_text = log_file.read_text()
    assert "https://***@example.com/repo.git" in output
    assert "https://***@example.com/repo.git" in log_text
    assert "user:token" not in output
    assert "user:token" not in log_text
