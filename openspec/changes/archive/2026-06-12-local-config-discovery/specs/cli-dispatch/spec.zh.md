## MODIFIED Requirements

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
