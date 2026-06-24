import os
from pathlib import Path
from typing import Any

import yaml

from gitbatch.errors import ConfigError
from gitbatch.models import Config, PartialSettings, Repository, Settings

DEFAULT_CONFIG_PATH = Path("~/.gitbatch/config.yaml")
LOCAL_CONFIG_FILENAME = ".gitbatch.yaml"


def expand_path(value: str | Path) -> Path:
    expanded = os.path.expandvars(os.path.expanduser(str(value)))
    return Path(expanded).resolve()


def resolve_config_path(explicit: str | Path | None, cwd: Path | None = None) -> Path:
    if explicit is not None:
        return expand_path(explicit)
    base = cwd if cwd is not None else Path.cwd()
    local = base / LOCAL_CONFIG_FILENAME
    if local.is_file():
        return expand_path(local)
    return expand_path(DEFAULT_CONFIG_PATH)


def load_config(path: str | Path | None = None) -> Config:
    config_path = resolve_config_path(path)
    try:
        raw = yaml.safe_load(config_path.read_text())
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file does not exist:{config_path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML configuration at {config_path}: {exc}") from exc

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ConfigError("Configuration root must be an object")
    return parse_config(raw)


def parse_config(raw: dict[str, Any]) -> Config:
    settings_raw = raw.get("settings", {})
    groups_raw = raw.get("groups", {})
    repos_raw = raw.get("repos")
    if not isinstance(settings_raw, dict):
        raise ConfigError("settings must be an object")
    if not isinstance(groups_raw, dict):
        raise ConfigError("groups must be an object")
    if not isinstance(repos_raw, list):
        raise ConfigError("repos must be a list")

    settings = parse_settings(settings_raw)
    groups = parse_groups(groups_raw)
    repos = tuple(parse_repo(repo, settings, groups) for repo in repos_raw)
    names = [repo.name for repo in repos]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ConfigError(f"Duplicate repo name: {', '.join(duplicates)}")
    return Config(settings=settings, repos=repos, groups=groups)


def parse_settings(raw: dict[str, Any]) -> Settings:
    base_dir = raw.get("base_dir", ".")
    default_remote = raw.get("default_remote", "origin")
    parallel = raw.get("parallel", 4)
    timeout = raw.get("timeout", 300)
    git_ssh_command = raw.get("git_ssh_command")

    if not isinstance(base_dir, str):
        raise ConfigError("settings.base_dir must be a string")
    if not isinstance(default_remote, str):
        raise ConfigError("settings.default_remote must be a string")
    if not isinstance(parallel, int) or parallel <= 0:
        raise ConfigError("settings.parallel must be an integer greater than 0")
    if not isinstance(timeout, int) or timeout <= 0:
        raise ConfigError("settings.timeout must be an integer greater than 0")
    if git_ssh_command is not None and not isinstance(git_ssh_command, str):
        raise ConfigError("settings.git_ssh_command must be a string")

    return Settings(
        base_dir=expand_path(base_dir),
        default_remote=default_remote,
        parallel=parallel,
        timeout=timeout,
        git_ssh_command=git_ssh_command,
    )


def parse_groups(raw: dict[str, Any]) -> dict[str, PartialSettings]:
    groups: dict[str, PartialSettings] = {}
    for name, value in raw.items():
        if not isinstance(name, str) or not name:
            raise ConfigError("groups key must be a non-empty string")
        if not isinstance(value, dict):
            raise ConfigError(f"groups.{name} must be an object")
        groups[name] = parse_partial_settings(value, f"groups.{name}")
    return groups


def parse_partial_settings(raw: dict[str, Any], path: str) -> PartialSettings:
    base_dir = raw.get("base_dir")

    if base_dir is not None and not isinstance(base_dir, str):
        raise ConfigError(f"{path}.base_dir must be a string")

    return PartialSettings(base_dir=expand_path(base_dir) if base_dir is not None else None)


def apply_partial_settings(settings: Settings, partial: PartialSettings | None) -> Settings:
    if partial is None:
        return settings
    return Settings(
        base_dir=partial.base_dir if partial.base_dir is not None else settings.base_dir,
        default_remote=settings.default_remote,
        parallel=settings.parallel,
        timeout=settings.timeout,
        git_ssh_command=settings.git_ssh_command,
    )


def parse_repo(raw: Any, settings: Settings, groups: dict[str, PartialSettings]) -> Repository:
    if not isinstance(raw, dict):
        raise ConfigError("repo entry must be an object")
    name = raw.get("name")
    url = raw.get("url")
    group = raw.get("group")
    dir_name = raw.get("dir", name)
    branch = raw.get("branch")
    base_dir = raw.get("base_dir")

    if not isinstance(name, str) or not name:
        raise ConfigError("repo.name must be a non-empty string")
    if not isinstance(url, str) or not url:
        raise ConfigError(f"repo {name} url must be a non-empty string")
    if group is not None and not isinstance(group, str):
        raise ConfigError(f"repo {name} group must be a string")
    if not isinstance(dir_name, str) or not dir_name:
        raise ConfigError(f"repo {name} dir must be a non-empty string")
    if branch is not None and not isinstance(branch, str):
        raise ConfigError(f"repo {name} branch must be a string")
    if base_dir is not None and not isinstance(base_dir, str):
        raise ConfigError(f"repo {name} base_dir must be a string")

    inherited_settings = apply_partial_settings(settings, groups.get(group) if group is not None else None)

    return Repository(
        name=name,
        url=url,
        group=group,
        dir=dir_name,
        branch=branch,
        base_dir=expand_path(base_dir) if base_dir is not None else inherited_settings.base_dir,
    )
