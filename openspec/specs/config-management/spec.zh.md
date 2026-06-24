# config-management Specification

## Purpose
定义 gitbatch 如何加载、应用默认值、归一化和校验 YAML 仓库配置。
## Requirements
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

### Requirement: 配置默认值
当可选的设置项被省略时，系统 SHALL 应用默认设置。

#### Scenario: 缺失的设置使用默认值
- **WHEN** 配置中省略了 `settings.base_dir`、`settings.default_remote`、`settings.parallel` 与 `settings.timeout`
- **THEN** 系统分别使用 `.`、`origin`、`4` 与 `300`

### Requirement: 路径展开
系统 SHALL 展开配置路径中的 `~`、环境变量和相对路径。

#### Scenario: base_dir 中展开用户主目录
- **WHEN** `settings.base_dir` 为 `~/projects`
- **THEN** 系统将其解析为当前用户主目录下的绝对路径

### Requirement: 仓库字段归一化
系统 SHALL 将全局设置、仓库级覆盖以及仓库默认值合并到每个仓库中。

#### Scenario: repo dir 默认为 name
- **WHEN** 某仓库定义 `name: repo1` 且省略 `dir`
- **THEN** 系统使用 `repo1` 作为本地目录名

#### Scenario: 仓库 base_dir 覆盖全局 base_dir
- **WHEN** 全局 `base_dir` 为 `~/projects`，且某仓库设置 `base_dir: ~/personal`
- **THEN** 系统对该仓库使用其仓库级 base_dir

### Requirement: 配置校验
当配置非法时，系统 SHALL 在执行任何 Git 命令之前失败。

#### Scenario: 缺失必填的仓库字段
- **WHEN** 某仓库条目省略了 `name` 或 `url`
- **THEN** 系统报告配置错误并以退出码 2 退出

#### Scenario: 重复的仓库名
- **WHEN** 两个仓库条目使用相同的 `name`
- **THEN** 系统报告配置错误并以退出码 2 退出

#### Scenario: 非法的 parallel 值
- **WHEN** `settings.parallel` 小于或等于 0
- **THEN** 系统报告配置错误并以退出码 2 退出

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
