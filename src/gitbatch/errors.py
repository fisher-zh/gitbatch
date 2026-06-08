class GitBatchError(Exception):
    exit_code = 1


class ConfigError(GitBatchError):
    exit_code = 2


class SelectionError(GitBatchError):
    exit_code = 2
