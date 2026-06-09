## Context

`gitbatch` 是一个从零开始实现的 Python 3.10+ 命令行工具，目标是用单个 YAML 配置批量管理多 Git 仓库。首版需要覆盖配置加载、目标仓库选择、Git 命令执行、并发调度、结果输出和内置操作，同时保留未来扩展边界。

当前仓库已有 `DESIGN.md` 作为产品与架构输入，但尚未形成可直接指导实现与验收的 OpenSpec 产物。本设计将 `DESIGN.md` 中的 MVP 范围落为模块边界和实现决策。

主要约束：

- 用户可见 CLI 提示、汇总和错误信息默认使用简体中文。
- Git、SSH、stdout、stderr、remote、branch、URL 等核心技术术语可以保留英文。
- 工具不得读取、保存或托管 SSH 私钥、token、password。
- Git 命令必须通过参数列表执行，不使用 `shell=True`。
- 首版不暴露 `gitbatch exec`，不实现 Git 托管平台 API，不实现自定义插件加载。

## Goals / Non-Goals

**Goals:**

- 建立标准 Python 包结构，提供 `gitbatch` CLI 入口。
- 实现 `--config`、`--group`、`--repo`、`--parallel`、`--dry-run`、`--verbose`、`--log-file` 等全局参数。
- 实现 YAML 配置加载、路径展开、默认值合并和配置校验。
- 实现目标仓库选择、目录解析和 Git 仓库识别。
- 实现安全 Git 执行封装，支持超时、环境继承、`GIT_SSH_COMMAND`、stdout/stderr 捕获和返回码记录。
- 实现 `list`、`clone`、`status`、`pull` 四个内置命令。
- 实现并发执行、结果汇总、中文输出、详细日志和进程退出码。
- 建立接近 Operation 接口的内部结构，为后续扩展降低重构成本。

**Non-Goals:**

- 不实现 `gitbatch exec` 用户命令。
- 不实现 GitHub/GitLab API 集成。
- 不管理 SSH key、token 或 password。
- 不自动解决 merge conflict。
- 不实现强制推送、批量删除远程分支等高风险操作。
- 不实现动态插件发现、外部插件加载或插件沙箱。
- 不优先支持 Windows 原生命令行环境，首版以 macOS、Linux、WSL/Git Bash 为主要目标。

## Decisions

### 使用 Click 实现 CLI 分发

选择 Click 是因为它能简洁表达命令组、全局参数、子命令和错误处理，适合 `gitbatch <command>` 的结构。全局参数在根命令解析后放入运行上下文，再交给具体操作执行。

替代方案是 `argparse`。`argparse` 减少依赖，但多子命令和共享上下文维护更繁琐，不利于后续扩展。

### 使用扁平 `repos` 配置模型

配置文件采用 `settings` 加扁平 `repos` 列表。每个 repo 可以声明 `name`、`url`、`group`、`dir`、`branch`、`base_dir`，加载后合并全局默认值并生成标准化 Repo 对象。

替代方案是 `groups -> repos` 嵌套结构。嵌套结构直观表达分组，但不利于唯一名称校验，也限制未来多分组或标签扩展。

### 以 dataclass 表达内部数据模型

标准化配置、仓库、Git 执行结果、单仓库操作结果和整体命令结果使用 dataclass。内部状态枚举保留英文，终端展示时映射为中文。

替代方案是直接传递 dict。dict 更快开始，但字段约束弱，测试和重构成本更高。

### Git Executor 只接受参数列表

Git Executor 接收 `args: list[str]` 并执行 `subprocess.run(["git", *args], shell=False, ...)`。调用方不得传入 shell 字符串。配置中的 `git_ssh_command` 只通过子进程环境变量 `GIT_SSH_COMMAND` 注入。

替代方案是拼接 shell 命令。该方案更接近用户输入形式，但会引入命令注入风险，不符合安全目标。

### 操作层与执行层解耦

`clone`、`pull`、`status`、`list` 实现为内部操作对象或操作函数，统一接收 Operation Context、目标 repos 和命令参数，返回结构化结果。CLI 层只负责解析参数和选择操作。

替代方案是在 Click 命令函数中直接实现所有逻辑。这样首版代码更少，但后续扩展 `exec`、tag、branch、merge 时会产生重复逻辑。

### 并发只用于仓库级 I/O 操作

对需要访问本地 Git 或远端的操作使用 `ThreadPoolExecutor`，并发粒度为仓库。`list` 可保持顺序执行或复用统一操作管线，但不需要启动外部 Git 命令。

替代方案是 `asyncio`。Git 调用本质是子进程 I/O，线程池与同步代码更容易测试和维护。

### 默认输出摘要，详细信息进入 verbose 或 log file

并发执行时，终端默认按仓库完成结果输出摘要，不直接交错打印原始 stdout/stderr。`--verbose` 可显示更详细信息，`--log-file` 按仓库分块记录命令、cwd、stdout、stderr、returncode 和耗时。

替代方案是实时透传所有 Git 输出。实时输出利于观察长任务，但并发时可读性差，并且更容易泄露敏感信息。

### 首版保留扩展接口但不加载插件

首版将内置命令组织成接近 `Operation.run(context, repos, args)` 的结构，并让 Git Executor 支持通用 Git 参数列表，但不暴露 `gitbatch exec`，也不加载外部插件。

替代方案是直接实现完整插件系统。插件系统会扩大安全面和实现范围，不适合 MVP。

## Risks / Trade-offs

- [配置 schema 过宽导致运行期失败] → 在执行任何 Git 命令前完成 YAML 类型、必填字段、repo name 唯一性和 parallel 正数校验。
- [Git 输出或 URL 泄露凭据] → 输出前对包含用户名、password、token 的 URL 做脱敏，默认不展示完整 stdout/stderr。
- [并发输出混乱] → 每个仓库执行结果先收集再输出摘要，详细日志按仓库分块写入。
- [工作区有未提交变更时 pull 造成冲突] → `pull` 执行前检查工作区状态，默认跳过并提示。
- [Ctrl-C 处理中断不彻底] → 停止调度新任务，等待已启动任务结束或超时，并返回退出码 130。
- [扩展接口过度设计] → 首版只抽取必要上下文、结果模型和操作注册边界，不实现动态发现或插件沙箱。

## Migration Plan

这是新工具的首版实现，不涉及已有用户数据迁移。

实施顺序建议：

1. 初始化 Python 包、依赖、CLI 入口和测试框架。
2. 实现配置模型与加载校验。
3. 实现仓库选择和目录状态识别。
4. 实现 Git Executor 和结果模型。
5. 实现结果输出器和退出码规则。
6. 实现 `list`、`clone`、`status`、`pull`。
7. 接入并发调度、dry-run、verbose 和 log-file。
8. 补齐单元测试和必要的端到端 CLI 测试。

回滚策略：如果实现过程中发现范围过大，优先保留配置、`list`、`clone` 和基础结果输出，延后 `status`、`pull` 或并发细节，但不得放宽安全约束。

## Open Questions

- `--repo` 是否在首版支持重复指定多个仓库；设计文档建议支持，应按重复参数实现。
- `status` 的 ahead/behind 是否要求无网络访问；首版可基于本地 upstream 信息计算，不主动 fetch。
- `--verbose` 是否直接打印 stdout/stderr；建议只在失败或用户显式 verbose 时展示，并保持 log-file 为完整记录。
