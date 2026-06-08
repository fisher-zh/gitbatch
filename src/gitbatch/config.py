import os
from pathlib import Path
from typing import Any

import yaml

from gitbatch.errors import ConfigError
from gitbatch.models import Config, Repository, Settings

DEFAULT_CONFIG_PATH = Path("~/.gitbatch/config.yaml")


def expand_path(value: str | Path) -> Path:
    expanded = os.path.expandvars(os.path.expanduser(str(value)))
    return Path(expanded).resolve()


def load_config(path: str | Path | None = None) -> Config:
    config_path = expand_path(path or DEFAULT_CONFIG_PATH)
    try:
        raw = yaml.safe_load(config_path.read_text())
    except FileNotFoundError as exc:
        raise ConfigError(f"配置文件不存在：{config_path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"YAML 配置格式错误：{exc}") from exc

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ConfigError("配置文件根节点必须是对象")
    return parse_config(raw)


def parse_config(raw: dict[str, Any]) -> Config:
    settings_raw = raw.get("settings", {})
    repos_raw = raw.get("repos")
    if not isinstance(settings_raw, dict):
        raise ConfigError("settings 必须是对象")
    if not isinstance(repos_raw, list):
        raise ConfigError("repos 必须是列表")

    settings = parse_settings(settings_raw)
    repos = tuple(parse_repo(repo, settings) for repo in repos_raw)
    names = [repo.name for repo in repos]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ConfigError(f"repo name 重复：{', '.join(duplicates)}")
    return Config(settings=settings, repos=repos)


def parse_settings(raw: dict[str, Any]) -> Settings:
    base_dir = raw.get("base_dir", ".")
    default_remote = raw.get("default_remote", "origin")
    parallel = raw.get("parallel", 4)
    timeout = raw.get("timeout", 300)
    git_ssh_command = raw.get("git_ssh_command")

    if not isinstance(base_dir, str):
        raise ConfigError("settings.base_dir 必须是字符串")
    if not isinstance(default_remote, str):
        raise ConfigError("settings.default_remote 必须是字符串")
    if not isinstance(parallel, int) or parallel <= 0:
        raise ConfigError("settings.parallel 必须是大于 0 的整数")
    if not isinstance(timeout, int) or timeout <= 0:
        raise ConfigError("settings.timeout 必须是大于 0 的整数")
    if git_ssh_command is not None and not isinstance(git_ssh_command, str):
        raise ConfigError("settings.git_ssh_command 必须是字符串")

    return Settings(
        base_dir=expand_path(base_dir),
        default_remote=default_remote,
        parallel=parallel,
        timeout=timeout,
        git_ssh_command=git_ssh_command,
    )


def parse_repo(raw: Any, settings: Settings) -> Repository:
    if not isinstance(raw, dict):
        raise ConfigError("repo 条目必须是对象")
    name = raw.get("name")
    url = raw.get("url")
    group = raw.get("group")
    dir_name = raw.get("dir", name)
    branch = raw.get("branch")
    base_dir = raw.get("base_dir")

    if not isinstance(name, str) or not name:
        raise ConfigError("repo.name 必须是非空字符串")
    if not isinstance(url, str) or not url:
        raise ConfigError(f"repo {name} 的 url 必须是非空字符串")
    if group is not None and not isinstance(group, str):
        raise ConfigError(f"repo {name} 的 group 必须是字符串")
    if not isinstance(dir_name, str) or not dir_name:
        raise ConfigError(f"repo {name} 的 dir 必须是非空字符串")
    if branch is not None and not isinstance(branch, str):
        raise ConfigError(f"repo {name} 的 branch 必须是字符串")
    if base_dir is not None and not isinstance(base_dir, str):
        raise ConfigError(f"repo {name} 的 base_dir 必须是字符串")

    return Repository(
        name=name,
        url=url,
        group=group,
        dir=dir_name,
        branch=branch,
        base_dir=expand_path(base_dir) if base_dir is not None else settings.base_dir,
    )
