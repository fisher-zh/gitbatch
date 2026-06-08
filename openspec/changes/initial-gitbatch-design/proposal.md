## Why

`gitbatch` 需要一个面向开发者的首版 CLI，用单一配置文件对多 Git 仓库执行常见批量操作，减少重复手工执行 `clone`、`pull`、`status` 和仓库清单查看的成本。

当前设计文档已经明确了安全边界、MVP 范围和技术选型，因此需要先形成可实施的 OpenSpec 变更，作为后续开发与验收的依据。

## What Changes

- 新增 `gitbatch` 命令行入口，支持全局参数、目标仓库选择和内置命令分发。
- 新增 YAML 配置加载、路径展开、默认值合并和配置校验能力。
- 新增仓库选择与本地目录状态识别能力，支持按 group 和 repo 过滤目标仓库。
- 新增安全的 Git 命令执行封装，使用参数列表调用 `subprocess`，默认继承当前 shell 环境，并支持超时和 `GIT_SSH_COMMAND`。
- 新增 `list`、`clone`、`status`、`pull` 四个首版内置操作。
- 新增并发执行模型，使多仓库 Git 操作互不阻塞，单仓库失败不影响其他仓库。
- 新增统一结果模型、中文终端输出、详细日志和退出码规则。
- 预留操作扩展接口和底层通用 Git 参数执行能力，但首版不暴露 `exec` 命令，也不实现自定义插件加载。

## Capabilities

### New Capabilities
- `cli-dispatch`: 覆盖命令行入口、全局参数解析、内置命令注册和操作分发。
- `config-management`: 覆盖 YAML 配置加载、路径展开、默认值合并和字段校验。
- `repo-selection`: 覆盖仓库配置标准化、group/repo 过滤和本地 Git 目录识别。
- `git-execution`: 覆盖安全执行 Git 命令、环境继承、超时、输出捕获和敏感信息脱敏。
- `batch-operations`: 覆盖 `list`、`clone`、`status`、`pull` 的用户可见行为。
- `result-reporting`: 覆盖结构化结果、中文输出、详细日志、汇总统计和退出码。
- `operation-extension`: 覆盖首版内部操作接口和未来扩展边界。

### Modified Capabilities

无。

## Impact

- 新增 Python 3.10+ 项目结构、`pyproject.toml`、Click CLI 入口、PyYAML 配置解析和 pytest 测试套件。
- 新增核心模块：配置管理、仓库管理、Git 执行、结果输出、内置操作和 CLI 分发。
- 用户可见 CLI 行为包括 `gitbatch list`、`gitbatch clone`、`gitbatch status`、`gitbatch pull` 以及全局参数。
- 安全边界要求不读取或保存 SSH 私钥、token、password，不使用 `shell=True`，不在首版暴露高风险批量执行命令。
