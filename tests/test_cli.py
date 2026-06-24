from click.testing import CliRunner

from gitbatch.cli import cli


def write_config(path):
    path.write_text(
        """
settings:
  base_dir: .
repos:
  - name: repo1
    url: git@example.com:org/repo1.git
    group: work
  - name: repo2
    url: git@example.com:org/repo2.git
    group: personal
"""
    )


def test_cli_list_with_global_options(tmp_path):
    config_path = tmp_path / "config.yaml"
    write_config(config_path)

    result = CliRunner().invoke(cli, ["--config", str(config_path), "--group", "work", "list"])

    assert result.exit_code == 0
    assert "repo1" in result.output
    assert "repo2" not in result.output


def test_cli_repeated_repo_selector(tmp_path):
    config_path = tmp_path / "config.yaml"
    write_config(config_path)

    result = CliRunner().invoke(cli, ["--config", str(config_path), "--repo", "repo2", "list"])

    assert result.exit_code == 0
    assert "repo2" in result.output
    assert "repo1" not in result.output


def test_cli_invalid_parallel_exits_2(tmp_path):
    config_path = tmp_path / "config.yaml"
    write_config(config_path)

    result = CliRunner().invoke(cli, ["--config", str(config_path), "--parallel", "0", "list"])

    assert result.exit_code == 2


def test_cli_exec_is_unavailable():
    result = CliRunner().invoke(cli, ["exec", "--", "status", "--short"])

    assert result.exit_code != 0
    assert "No such command" in result.output


def test_cli_missing_repo_selector_exits_2(tmp_path):
    config_path = tmp_path / "config.yaml"
    write_config(config_path)

    result = CliRunner().invoke(cli, ["--config", str(config_path), "--repo", "missing", "list"])

    assert result.exit_code == 2
    assert "Repo not found" in result.output


def test_cli_sync_accepts_group_after_command(tmp_path):
    config_path = tmp_path / "config.yaml"
    write_config(config_path)

    result = CliRunner().invoke(cli, ["--config", str(config_path), "sync", "--group", "work", "--dry-run"])

    assert result.exit_code == 0
    assert "repo1" in result.output
    assert "repo2" not in result.output
