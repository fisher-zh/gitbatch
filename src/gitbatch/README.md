# gitbatch 核心包

## 这一层负责什么

`src/gitbatch/` 是项目的核心业务层，负责把 CLI 输入转换为可执行的批量 Git 操作，并把执行结果统一汇总给用户。

这一层主要负责：

- 定义 Click CLI、全局参数和子命令入口。
- 解析配置路径：显式 `--config` > 当前目录 `./.gitbatch.yaml` > `~/.gitbatch/config.yaml`。
- 加载、校验并合并 `settings`、`groups` 和 `repos`。
- 根据 `--group`、一个或多个 `--repo` 选择目标仓库。
- 创建 `GitExecutor`、`Reporter` 和 `OperationContext`，把运行所需依赖传给 operation 层。
- 注册内置 operation：`list`、`clone`、`status`、`pull`、`sync`。
- 定义跨模块共享的数据模型、异常类型和输出脱敏逻辑。

## 不负责什么

这一层不直接实现每个批量操作的单仓库业务步骤，例如 `clone`、`status`、`pull`、`sync` 的具体处理逻辑属于 `operations/`。

这一层也不负责：

- 维护真实 Git 仓库状态。
- 生成或修改用户配置文件。
- 定义测试策略。
- 拼接 shell 命令；Git 命令统一通过 `subprocess.run(..., shell=False)` 执行。
- 执行外部插件或任意 shell 命令。

## 关键文件

- `cli.py`：定义 Click CLI、全局选项、子命令入口、`OPERATIONS` 注册表、`run_operation()` 和 `build_context()`。
- `config.py`：解析配置路径，加载 YAML 配置，解析 `settings`、`groups`、`repos`，并做边界校验。
- `models.py`：定义 `Settings`、`PartialSettings`、`Repository`、`Config`、`GitResult`、`RepoResult`、`CommandResult` 等不可变数据结构。
- `repo.py`：处理仓库选择、工作目录解析和目录状态识别。
- `git.py`：封装 Git 命令执行、超时处理和 `GIT_SSH_COMMAND` 环境变量注入。
- `reporter.py`：输出单仓库结果、summary、verbose 详情和日志文件。
- `redact.py`：在输出和日志中隐藏 URL 凭据。
- `errors.py`：定义业务异常及 CLI 退出码。
- `operations/`：实现具体批量操作和并发执行协调。

## 核心流程

1. `cli.py` 接收全局选项和子命令。
2. 子命令调用 `run_operation()`，根据名称从 `OPERATIONS` 中选择 operation 实例。
3. `build_context()` 调用 `resolve_config_path()` 解析配置路径。
4. `load_config()` 读取配置，并由 `parse_config()` 解析成 `Config`。
5. 如传入 CLI `--parallel`，`build_context()` 覆盖 `config.settings.parallel`。
6. `select_repos()` 根据 group 和 repo 名称过滤目标仓库。
7. `build_context()` 创建 `Reporter`、`GitExecutor` 和 `OperationContext`。
8. operation 执行业务逻辑并返回 `CommandResult`。
9. `Reporter.report_command()` 输出每个仓库的结果和最终 summary。
10. CLI 使用 `CommandResult.exit_code` 或业务异常的 `exit_code` 退出。

## CLI 分发细节

`OPERATIONS` 是 CLI 层到 operation 层的注册表。新增 operation 时，除了实现 operation 类，还需要在这里注册实例并添加对应 Click command。

`sync` 目前同时支持全局 selector 和命令局部 selector：

```bash
gitbatch --group work sync
gitbatch sync --group work --dry-run
```

`sync_command()` 会把命令局部的 `--group`、`--repo`、`--parallel`、`--dry-run` 写回 `ctx.obj`，然后复用 `run_operation("sync")` 的统一流程。

## 配置解析边界

- `resolve_config_path()` 只负责路径优先级和路径展开。
- `load_config()` 负责读取 YAML 并处理文件不存在或 YAML 非法。
- `parse_config()` 负责对象结构校验、默认值、group 解析、repo 解析和重复 repo name 检查。
- `parse_repo()` 负责 repo 字段类型校验和 `base_dir` 继承。

`base_dir` 继承顺序为 repo 级 `base_dir` > group 级 `base_dir` > `settings.base_dir`。

## 扩展和维护规则

- 新增 CLI 子命令时，需要在 `cli.py` 中注册 Click command，并把 operation 实例加入 `OPERATIONS`。
- 新增配置字段时，需要同时更新 `models.py`、`config.py` 的解析和校验逻辑、用户文档以及相关测试。
- 修改配置发现、selector、operation 注册或命令局部参数时，需要同步更新根 README、`docs/usage*.md` 和本 README。
- 涉及用户输入、配置文件、文件路径或外部命令时，应在边界处校验，内部对象保持简单可信。
- 输出中可能包含远程 URL 时，应继续经过 `redact_credentials()` 或 `Reporter` 的既有输出路径。
- 不要在业务逻辑中手动拼接 shell 命令；新增 Git 调用应通过 `GitExecutor.run()` 传递参数列表。
- 修改退出码语义时，需要同步检查 CLI 测试、错误类型和用户文档。

## 阅读建议

如果想理解一次命令如何运行，先读 `cli.py` 的 `run_operation()` 和 `build_context()`，再读 `operations/README.md` 中对应 operation 的说明。

如果想理解配置结构，先读 `models.py` 的数据模型，再读 `config.py` 中的 `resolve_config_path()`、`parse_config()`、`parse_settings()` 和 `parse_repo()`。

如果想排查输出差异，优先阅读 `reporter.py`，再查看 operation 返回的 `RepoResult` 内容。
