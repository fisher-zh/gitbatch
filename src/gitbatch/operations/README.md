# operations 操作层

## 这一层负责什么

`src/gitbatch/operations/` 负责实现每个批量 Git 操作的业务逻辑。核心包层负责准备配置、仓库列表和运行上下文；这一层负责决定每个 operation 如何处理仓库、何时跳过、何时失败、执行哪些 Git 参数，以及如何返回统一的 `CommandResult`。

这一层主要负责：

- 定义 operation 的协议和共享上下文。
- 为需要逐仓库执行的操作提供并发 runner。
- 实现 `list`、`clone`、`status`、`pull` 等具体操作。
- 把单仓库执行结果转换为 `RepoResult`。
- 通过 `CommandResult` 汇总 operation 的最终状态。

## 不负责什么

这一层不负责解析 CLI 参数、读取配置文件或选择仓库集合；这些由 `src/gitbatch/` 核心包完成。

这一层也不负责：

- 直接打印最终命令结果；输出统一由 `Reporter` 处理。
- 维护配置继承规则。
- 处理顶层 CLI 异常和退出码。
- 绕过 `GitExecutor` 直接执行 Git 命令。

## 关键文件

- `base.py`：定义 `OperationContext` 和 `Operation` 协议，是新增 operation 的基本契约。
- `runner.py`：提供 `run_for_repos()`，用 `ThreadPoolExecutor` 并发执行单仓库 worker，并处理 `KeyboardInterrupt`。
- `list.py`：实现 `list`，把已选仓库的名称、URL 和工作目录作为成功结果返回。
- `clone.py`：实现 `clone`，根据目标目录状态决定 clone、skip 或 fail，并支持 `dry-run`。
- `status.py`：实现 `status`，检查目标目录是否为 Git 仓库，并读取当前分支和工作区状态。
- `pull.py`：实现 `pull`，拒绝在非 Git 仓库或有未提交变更时拉取，支持 `--rebase` 和 `dry-run`。
- `__init__.py`：保留包初始化入口，目前不承载业务逻辑。

## 核心流程

对于 `clone`、`status`、`pull` 这类逐仓库操作，典型流程是：

1. CLI 层创建 `OperationContext` 和目标 `Repository` 列表。
2. operation 的 `run()` 调用 `run_for_repos()`，传入并发数和单仓库 worker。
3. `run_for_repos()` 使用线程池并发执行 worker。
4. 每个 worker 根据仓库目录状态、配置和 operation 参数决定结果。
5. 需要执行 Git 时，worker 通过 `context.executor.run()` 调用 `git`。
6. worker 返回 `RepoResult`。
7. `run_for_repos()` 汇总为 `CommandResult`。
8. CLI 层把 `CommandResult` 交给 `Reporter` 输出。

`list` 不需要访问文件系统或执行 Git 命令，因此直接把仓库列表映射为成功结果。

## 扩展和维护规则

- 新增 operation 时，应实现与 `Operation` 协议一致的 `name`、`description` 和 `run()`。
- 如果 operation 需要逐仓库执行，优先复用 `run_for_repos()`，避免重复管理线程池和中断状态。
- 单仓库逻辑应返回 `RepoResult`，不要直接调用 `click.echo()`。
- Git 命令参数应以列表形式传给 `GitExecutor.run()`，不要拼接 shell 字符串。
- 对仓库目录状态有要求时，应复用 `classify_directory()` 和 `DirectoryState`。
- 支持 `dry-run` 的 operation 应返回 `skipped` 状态，并在 `message` 中说明将执行的动作。
- 新增 operation 后，需要在 `cli.py` 的 `OPERATIONS` 中注册，并补充对应 CLI 测试和 operation 测试。

## 阅读建议

如果想新增一个批量操作，先读 `base.py` 和 `runner.py`，再选择一个接近需求的现有 operation 作为参考。

如果新操作会改变本地仓库状态，优先参考 `pull.py` 的前置检查和 `dry-run` 处理方式。

如果新操作只展示配置或仓库信息，优先参考 `list.py`，通常不需要并发 runner。
