import subprocess

from click.testing import CliRunner

from gitbatch.cli import cli


def git(args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True, check=True)


def setup_remote(tmp_path):
    source = tmp_path / "source"
    remote = tmp_path / "remote.git"
    source.mkdir()
    git(["init"], source)
    git(["config", "user.email", "test@example.com"], source)
    git(["config", "user.name", "Test User"], source)
    (source / "README.md").write_text("hello\n")
    git(["add", "README.md"], source)
    git(["commit", "-m", "initial"], source)
    git(["init", "--bare", str(remote)], tmp_path)
    git(["remote", "add", "origin", str(remote)], source)
    git(["push", "origin", "HEAD:main"], source)
    return remote


def write_config(path, base_dir, remote):
    path.write_text(
        f"""
settings:
  base_dir: {base_dir}
  default_remote: origin
repos:
  - name: repo1
    url: {remote}
    branch: main
"""
    )


def test_cli_clone_status_and_pull_golden_path(tmp_path):
    remote = setup_remote(tmp_path)
    work = tmp_path / "work"
    config_path = tmp_path / "config.yaml"
    write_config(config_path, work, remote)

    runner = CliRunner()
    clone_result = runner.invoke(cli, ["--config", str(config_path), "clone"])
    status_result = runner.invoke(cli, ["--config", str(config_path), "status"])
    pull_result = runner.invoke(cli, ["--config", str(config_path), "pull"])

    assert clone_result.exit_code == 0
    assert "Clone succeeded" in clone_result.output
    assert status_result.exit_code == 0
    assert "working tree clean" in status_result.output
    assert pull_result.exit_code == 0
    assert "Pull succeeded" in pull_result.output


def test_cli_failure_paths(tmp_path):
    config_path = tmp_path / "config.yaml"
    config_path.write_text("settings:\n  parallel: 0\nrepos: []\n")
    invalid_config = CliRunner().invoke(cli, ["--config", str(config_path), "list"])
    assert invalid_config.exit_code == 2

    config_path.write_text(
        f"""
settings:
  base_dir: {tmp_path}
repos:
  - name: repo1
    url: git@example.com:org/repo1.git
"""
    )
    missing_repo = CliRunner().invoke(cli, ["--config", str(config_path), "--repo", "missing", "list"])
    assert missing_repo.exit_code == 2

    (tmp_path / "repo1").mkdir()
    non_git = CliRunner().invoke(cli, ["--config", str(config_path), "clone"])
    assert non_git.exit_code == 1
    assert "Target directory is not a Git repository" in non_git.output


def test_no_exec_command_exposed():
    result = CliRunner().invoke(cli, ["exec"])

    assert result.exit_code != 0
    assert "No such command" in result.output
