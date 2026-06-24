# cli-dispatch Specification

## Purpose
定义 gitbatch CLI 入口、全局选项解析、命令注册以及参数错误行为。
## Requirements
### Requirement: CLI 入口与全局选项
系统 SHALL 提供一个 `gitbatch` 命令行入口，在分发到子命令之前先解析全局选项。当用户未提供 `--config` 时，入口 SHALL 将路径解析委托给配置层处理：优先使用当前工作目录中的 `./.gitbatch.yaml`，其次回退到 `~/.gitbatch/config.yaml`。

#### Scenario: 默认配置路径回退到用户主目录
- **WHEN** 当前工作目录中不存在 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统使用 `~/.gitbatch/config.yaml` 作为配置路径

#### Scenario: 默认情况下优先使用当前工作目录的配置
- **WHEN** 当前工作目录中存在 `.gitbatch.yaml`，且用户在未指定 `--config` 的情况下运行 `gitbatch list`
- **THEN** 系统使用 `./.gitbatch.yaml` 作为配置路径，而不是 `~/.gitbatch/config.yaml`

#### Scenario: 覆盖全局选项
- **WHEN** 用户运行 `gitbatch --config ./config.yaml --group work --parallel 8 --dry-run list`
- **THEN** 系统将所提供的 config 路径、group 过滤、parallel 覆盖以及 dry-run 模式应用到命令上下文

### Requirement: 仓库选择选项
系统 SHALL 支持按 group 选择仓库，并支持通过可重复的仓库名选项选择仓库。

#### Scenario: 通过可重复的 repo 选项选择仓库
- **WHEN** 用户运行 `gitbatch --repo repo1 --repo repo2 status`
- **THEN** 系统仅对 `repo1` 与 `repo2` 分发 status 操作

### Requirement: 内置命令注册
系统 SHALL 在首版中暴露 `list`、`clone`、`status`、`pull`、`sync` 作为内置子命令。

#### Scenario: 执行已知的内置命令
- **WHEN** 用户运行 `gitbatch clone --group work`
- **THEN** 系统按 group `work` 过滤仓库，并分发到 clone 操作

#### Scenario: 执行 sync 内置命令
- **WHEN** 用户运行 `gitbatch sync --group work`
- **THEN** 系统按 group `work` 过滤仓库，并分发到 sync 操作

### Requirement: 隐藏的 exec 命令
首版中系统 MUST NOT 将 `gitbatch exec` 作为面向用户的命令暴露。

#### Scenario: exec 命令不可用
- **WHEN** 用户运行 `gitbatch exec -- status --short`
- **THEN** 系统将该命令视为不可用或未知并拒绝

### Requirement: CLI 参数错误
当命令行参数非法时，系统 SHALL 返回退出码 2。

#### Scenario: 非法的 parallel 值
- **WHEN** 用户运行 `gitbatch --parallel 0 list`
- **THEN** 系统报告参数错误并以退出码 2 退出
