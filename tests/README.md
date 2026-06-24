# tests 验证层

## 这一层负责什么

`tests/` 负责验证 `gitbatch` 的 CLI 行为、配置解析、仓库选择、Git 执行封装、operation 业务逻辑、结果输出和端到端集成路径。

这一层主要负责：

- 用单元测试覆盖纯函数、数据模型和边界校验。
- 用 CLI 测试覆盖命令入口、选项传递、配置路径、selector 和退出码。
- 用 operation 测试覆盖每个批量操作的成功、失败、跳过和 `dry-run` 场景。
- 用 `sync` 专项测试覆盖配置对齐、remote 更新、branch 切换和安全跳过行为。
- 用集成和 smoke 测试确认典型命令链路可运行。
- 防止文档或重构改动意外改变运行时行为。

## 不负责什么

这一层不负责实现业务逻辑，也不作为用户手册。测试中的样例配置、临时仓库和断言应服务于行为验证，而不是替代 `README.md` 或 `docs/usage*.md`。

这一层也不负责：

- 访问真实用户仓库。
- 依赖全局 Git 配置中的业务状态。
- 测试外部网络服务的可用性。
- 为缓存目录或生成物提供文档。

## 关键文件

- `test_cli.py`：验证 Click CLI 命令入口、全局选项、重复 `--repo`、`sync` 命令局部选项、错误输出和退出码。
- `test_config.py`：验证 YAML 配置解析、默认值、分组继承、路径展开、本地 `.gitbatch.yaml` 发现和配置错误。
- `test_repo.py`：验证仓库选择、目录解析和 Git 目录识别。
- `test_git.py`：验证 `GitExecutor` 的参数列表执行、环境变量注入和超时处理。
- `test_reporter.py`：验证结果汇总、输出格式、verbose 明细、日志写入和凭据脱敏。
- `test_runner.py`：验证并发 runner 的结果聚合、空仓库列表、worker 异常和中断行为。
- `test_operations.py`：验证 `list`、`clone`、`status`、`pull` 等 operation 的核心分支。
- `test_sync.py`：验证 `sync` 的 clone、remote set-url/add、branch switch、tracking branch、dirty worktree skip、remote branch missing、fast-forward failure 和 dry-run 行为。
- `test_integration.py`：验证多个模块协作后的集成行为。
- `test_smoke.py`：验证项目最基础的可运行路径。

## 核心流程

1. 根据改动位置选择对应测试文件。
2. 使用 `tmp_path`、Click runner 或测试内构造的仓库对象隔离测试状态。
3. 对配置、选择和模型类逻辑优先写小范围单元测试。
4. 对 CLI 行为验证命令输出、退出码和上下文传递。
5. 对 operation 行为验证返回的 `RepoResult` 和 `CommandResult`，避免只断言打印文本。
6. 对涉及 Git 命令的路径，优先使用临时目录或可控的 executor 行为，避免依赖用户本机仓库。

## 覆盖归属

| 改动类型 | 优先测试位置 |
|----------|--------------|
| CLI command、全局参数、命令局部参数 | `test_cli.py` |
| 配置发现、字段解析、继承、错误消息 | `test_config.py` |
| repo selector、workdir、目录状态 | `test_repo.py` |
| Git 命令执行、环境变量、timeout | `test_git.py` |
| 输出、summary、verbose、log、脱敏 | `test_reporter.py` |
| 并发聚合、中断、worker 异常 | `test_runner.py` |
| `list` / `clone` / `status` / `pull` | `test_operations.py` |
| `sync` 行为 | `test_sync.py` |
| 多模块协作 | `test_integration.py` |
| 基础可运行性 | `test_smoke.py` |

## 扩展和维护规则

- 修改 `config.py` 时，应同步检查 `test_config.py`。
- 修改 `cli.py` 时，应同步检查 `test_cli.py`，尤其是选项传递、`ctx.obj` 合并和退出码。
- 修改 `repo.py` 时，应同步检查 `test_repo.py`。
- 修改 `git.py` 时，应同步检查 `test_git.py`，确保继续使用参数列表并保持环境变量行为。
- 修改 `operations/` 时，应优先补充对应 operation 测试；`sync` 相关改动优先放入 `test_sync.py`。
- 修改 `runner.py` 时，应同步检查 `test_runner.py`。
- 修改 `reporter.py` 或 `redact.py` 时，应补充输出和脱敏断言。
- 新增 operation 时，至少添加 operation 级测试、CLI 注册测试和必要的 usage 文档更新。
- 测试应验证当前已实现行为，不应为尚未实现的能力写通过性断言。

## 阅读建议

如果想了解某个模块的预期行为，先找到同名或相近的测试文件，再回到 `src/gitbatch/` 中阅读实现。

如果要做安全相关修改，例如命令执行、凭据输出、dirty worktree 保护或 `sync` 分支切换，优先阅读 `test_git.py`、`test_reporter.py`、`test_operations.py` 和 `test_sync.py`。

如果只想确认文档改动没有影响代码行为，运行现有测试套件即可。
