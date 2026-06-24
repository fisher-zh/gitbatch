from pathlib import Path

import pytest

from gitbatch.config import (
    DEFAULT_CONFIG_PATH,
    expand_path,
    load_config,
    parse_config,
    resolve_config_path,
)
from gitbatch.errors import ConfigError


def test_load_config_from_yaml(tmp_path):
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        """
settings:
  base_dir: projects
  default_remote: upstream
  parallel: 2
  timeout: 30
repos:
  - name: repo1
    url: git@example.com:org/repo1.git
    group: work
    branch: main
"""
    )

    config = load_config(config_path)

    assert config.settings.default_remote == "upstream"
    assert config.settings.parallel == 2
    assert config.settings.timeout == 30
    assert config.repos[0].name == "repo1"
    assert config.repos[0].dir == "repo1"
    assert config.repos[0].branch == "main"


def test_defaults_and_repo_overrides(tmp_path):
    config = parse_config(
        {
            "repos": [
                {"name": "repo1", "url": "git@example.com:org/repo1.git"},
                {
                    "name": "repo2",
                    "url": "git@example.com:org/repo2.git",
                    "dir": "custom",
                    "base_dir": str(tmp_path / "personal"),
                },
            ]
        }
    )

    assert config.settings.default_remote == "origin"
    assert config.settings.parallel == 4
    assert config.settings.timeout == 300
    assert config.groups == {}
    assert config.repos[0].dir == "repo1"
    assert config.repos[0].base_dir == Path.cwd()
    assert config.repos[1].dir == "custom"
    assert config.repos[1].base_dir == tmp_path / "personal"


def test_repo_inherits_group_base_dir(tmp_path):
    config = parse_config(
        {
            "settings": {"base_dir": str(tmp_path / "global")},
            "groups": {"work": {"base_dir": str(tmp_path / "work")}},
            "repos": [
                {"name": "api", "url": "git@example.com:team/api.git", "group": "work"},
                {"name": "notes", "url": "git@example.com:user/notes.git", "group": "personal"},
            ],
        }
    )

    assert config.groups["work"].base_dir == tmp_path / "work"
    assert config.repos[0].base_dir == tmp_path / "work"
    assert config.repos[0].workdir == tmp_path / "work" / "api"
    assert config.repos[1].base_dir == tmp_path / "global"


def test_repo_base_dir_overrides_group_and_global(tmp_path):
    config = parse_config(
        {
            "settings": {"base_dir": str(tmp_path / "global")},
            "groups": {"work": {"base_dir": str(tmp_path / "work")}},
            "repos": [
                {
                    "name": "api",
                    "url": "git@example.com:team/api.git",
                    "group": "work",
                    "base_dir": str(tmp_path / "override"),
                }
            ],
        }
    )

    assert config.repos[0].base_dir == tmp_path / "override"


def test_expand_path_handles_home_env_and_relative(monkeypatch, tmp_path):
    monkeypatch.setenv("GITBATCH_TEST_DIR", str(tmp_path))

    assert expand_path("$GITBATCH_TEST_DIR/repo") == tmp_path / "repo"
    assert expand_path(".") == Path.cwd()
    assert str(expand_path("~")).startswith(str(Path.home()))


@pytest.mark.parametrize(
    "raw",
    [
        {},
        {"repos": [{"url": "git@example.com:org/repo.git"}]},
        {"repos": [{"name": "repo"}]},
        {"settings": {"parallel": 0}, "repos": []},
        {"groups": [], "repos": []},
        {"groups": {"work": []}, "repos": []},
        {"groups": {"work": {"base_dir": 1}}, "repos": []},
        {"repos": [{"name": "repo", "url": "a"}, {"name": "repo", "url": "b"}]},
    ],
)
def test_invalid_config_raises(raw):
    with pytest.raises(ConfigError):
        parse_config(raw)


def _write_local_config(path: Path) -> None:
    path.write_text(
        """
repos:
  - name: repo1
    url: git@example.com:org/repo1.git
"""
    )


def test_resolve_config_path_explicit_wins(tmp_path):
    local = tmp_path / ".gitbatch.yaml"
    local.write_text("repos: []")
    explicit = tmp_path / "explicit.yaml"
    explicit.write_text("repos: []")

    resolved = resolve_config_path(explicit, cwd=tmp_path)

    assert resolved == expand_path(explicit)


def test_resolve_config_path_finds_local_dotfile(tmp_path):
    local = tmp_path / ".gitbatch.yaml"
    local.write_text("repos: []")

    resolved = resolve_config_path(None, cwd=tmp_path)

    assert resolved == expand_path(local)


def test_resolve_config_path_ignores_non_dotfile_variant(tmp_path):
    (tmp_path / "gitbatch.yaml").write_text("repos: []")

    resolved = resolve_config_path(None, cwd=tmp_path)

    assert resolved == expand_path(DEFAULT_CONFIG_PATH)


def test_resolve_config_path_falls_back_to_default(tmp_path):
    resolved = resolve_config_path(None, cwd=tmp_path)

    assert resolved == expand_path(DEFAULT_CONFIG_PATH)


def test_load_config_uses_local_dotfile(monkeypatch, tmp_path):
    _write_local_config(tmp_path / ".gitbatch.yaml")
    monkeypatch.chdir(tmp_path)

    config = load_config()

    assert config.repos[0].name == "repo1"


def test_load_config_local_invalid_yaml_does_not_fall_back(monkeypatch, tmp_path):
    (tmp_path / ".gitbatch.yaml").write_text(": : :\n  - not valid")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(ConfigError) as exc:
        load_config()

    assert ".gitbatch.yaml" in str(exc.value)


def test_load_config_default_path_used_when_no_local(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("gitbatch.config.DEFAULT_CONFIG_PATH", Path("/nonexistent/no-such.yaml"))

    with pytest.raises(ConfigError) as exc:
        load_config()

    assert "no-such.yaml" in str(exc.value)
