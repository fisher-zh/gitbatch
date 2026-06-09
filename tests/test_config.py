from pathlib import Path

import pytest

from gitbatch.config import expand_path, load_config, parse_config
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
