## ADDED Requirements

### Requirement: 当前工作目录配置发现
当用户未通过 `--config` 显式指定路径时，系统 SHALL 先尝试在当前工作目录中发现 `.gitbatch.yaml`，再回退到全局默认路径。

本地发现文件名是固定的：仅识别 `.gitbatch.yaml`。其他变体（`gitbatch.yaml`、`.yml` 等）**不**会被自动发现。

#### Scenario: CWD 配置优先于默认路径
- **WHEN** 当前工作目录存在 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统从 `./.gitbatch.yaml` 加载配置，并忽略 `~/.gitbatch/config.yaml`

#### Scenario: 其他文件名不会被自动发现
- **WHEN** 当前工作目录存在 `gitbatch.yaml`（没有点开头）但不存在 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统不会加载 `./gitbatch.yaml`，而是回退到 `~/.gitbatch/config.yaml`

### Requirement: 本地配置错误不被吞掉
对于在 CWD 发现的本地 `.gitbatch.yaml`，系统 SHALL 直接抛出读取或解析错误，而不能静默回退到全局默认路径。

#### Scenario: 本地配置 YAML 格式非法
- **WHEN** 当前工作目录存在内容非合法 YAML 的 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统报告引用 `./.gitbatch.yaml` 的配置错误并以退出码 2 退出，且不再加载全局默认路径

## MODIFIED Requirements

### Requirement: YAML 配置加载
系统 SHALL 从 YAML 文件加载仓库配置，文件包含可选的 `settings` 与必需的 `repos` 条目。配置路径按以下优先级解析：

1. `--config` 提供的路径（按原样使用，不进行发现，不回退）。
2. 当前工作目录中的 `./.gitbatch.yaml`（如存在）。
3. 全局默认路径 `~/.gitbatch/config.yaml`。

#### Scenario: 加载有效配置
- **WHEN** 配置文件定义了 `settings` 以及一组带有 `name` 与 `url` 的 repos
- **THEN** 系统返回一个用于执行的归一化配置对象

#### Scenario: 显式 --config 跳过发现
- **WHEN** 用户运行 `gitbatch --config ./other.yaml list`，且当前工作目录中也存在 `./.gitbatch.yaml`
- **THEN** 系统从 `./other.yaml` 加载配置，并不会考虑 `./.gitbatch.yaml`

#### Scenario: 没有本地配置时使用默认路径
- **WHEN** 当前工作目录中不存在 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统从 `~/.gitbatch/config.yaml` 加载配置

#### Scenario: 默认路径缺失时报告配置错误
- **WHEN** 当前工作目录中不存在 `.gitbatch.yaml`，`~/.gitbatch/config.yaml` 也不存在，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统报告引用 `~/.gitbatch/config.yaml` 的配置错误并以退出码 2 退出
