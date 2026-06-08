# gitbatch 设计文档

版本：v0.1

## 1. 概述

`gitbatch` 是面向开发者的命令行工具，用于对一组 Git 仓库执行批量操作，例如克隆、拉取、查看状态、列出仓库和执行指定 Git 命令。

工具默认复用本机已有 Git 与 SSH 环境，例如 `ssh-agent`、`~/.ssh/config` 和可选的 `GIT_SSH_COMMAND`，不读取、不保存、不托管用户私钥。

## 2. 设计目标

- **密钥安全**：不存储 SSH 私钥，默认继承用户当前 shell 环境。
- **配置简单**：使用单个 YAML 文件描述仓库、分组和全局设置。
- **操作幂等**：`clone` 跳过已有目录，`pull` 默认使用 `--ff-only`。
- **错误隔离**：单个仓库失败不影响其他仓库，最终输出汇总结果。
- **可扩展**：首版预留操作扩展接口，后续可扩展 exec、tag、branch、merge 等高级操作。
- **跨平台**：优先支持 macOS、Linux；Windows 以 WSL/Git Bash 为主要兼容目标。
- **中文提示**：用户可见的提示、日志和错误信息默认使用简体中文，Git、SSH、branch、remote 等核心技术词保留英文。

## 3. 非目标

v1 阶段暂不实现以下能力：

- Git 托管平台 API 集成，例如 GitHub/GitLab REST API。
- 凭据管理、SSH key 管理或密钥生成。
- 自动解决 merge conflict。
- 强制推送、批量删除远程分支等高风险操作。
- 完整插件沙箱。自定义插件默认视为本地可信代码。

## 4. 系统架构

```text
CLI (Click)
  └─ Dispatcher
       ├─ Core
       │    ├─ Config Manager
       │    ├─ Repo Manager
       │    ├─ Git Executor
       │    └─ Result Reporter（结果输出器）
       └─ Operation Extension Interface（操作扩展接口）
            ├─ Built-in Operations（内置操作）
            │    ├─ clone
            │    ├─ pull
            │    ├─ status
            │    └─ list
            └─ Future Extensions
                 ├─ exec
                 ├─ tag
                 ├─ branch
                 ├─ merge
                 └─ custom plugins
```

### 4.1 CLI

负责解析命令行参数、加载配置、选择目标仓库，并将请求分发给对应操作实现。

### 4.2 Config Manager

负责读取、解析和校验 YAML 配置文件，输出标准化后的配置对象。

核心职责：

- 加载默认配置路径 `~/.gitbatch/config.yaml`。
- 支持通过命令行参数指定配置文件路径。
- 展开 `~`、环境变量和相对路径。
- 合并全局配置、分组配置和仓库配置。
- 校验必填字段和字段类型。

### 4.3 Repo Manager

负责根据配置和命令行选择条件生成待操作仓库列表。

核心职责：

- 按 group 过滤仓库。
- 后续可支持按 repo 名称或目录过滤仓库。
- 判断本地目录是否存在。
- 判断目录是否是 Git 仓库。
- 计算仓库实际工作目录。

### 4.4 Git Executor

负责统一执行 `git` 命令。

核心约束：

- 使用 `subprocess` 参数列表调用，不使用 shell 拼接命令。
- 默认继承当前环境变量。
- 如配置了 `git_ssh_command`，仅通过环境变量 `GIT_SSH_COMMAND` 传入。
- 支持超时设置。
- 捕获 stdout、stderr 和退出码。
- 每次执行返回结构化结果。

### 4.5 Result Reporter（结果输出器）

负责统一输出命令执行过程、提示信息、日志内容和最终汇总。用户可见提示默认使用中文，Git、SSH、stdout、stderr、remote、branch 等核心技术词保留英文。

输出应包含：

- 每个仓库的成功、失败、跳过状态。
- 失败原因摘要。
- 最终统计信息。
- 进程退出码。

## 5. 配置文件

默认配置路径：

```text
~/.gitbatch/config.yaml
```

示例：

```yaml
settings:
  base_dir: ~/projects
  default_remote: origin
  parallel: 4
  timeout: 300
  # git_ssh_command: "ssh -i ~/.ssh/id_ed25519"

repos:
  - name: repo1
    url: git@github.com:org/repo1.git
    group: work
    dir: repo1
    branch: main

  - name: repo2
    url: git@gitlab.internal:team/repo2.git
    group: work
    dir: repo2
    branch: develop

  - name: dotfiles
    url: git@github.com:user/dotfiles.git
    group: personal
    base_dir: ~/personal
```

### 5.1 配置字段

#### settings

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `base_dir` | string | `.` | 默认仓库父目录 |
| `default_remote` | string | `origin` | 默认远程名称 |
| `parallel` | int | `4` | 默认并发数 |
| `timeout` | int | `300` | 单个 Git 命令超时时间，单位秒 |
| `git_ssh_command` | string | 未设置 | 可选 SSH 命令 |

#### repos[]

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 仓库唯一名称 |
| `url` | string | 是 | Git 远程地址 |
| `group` | string | 否 | 仓库分组 |
| `dir` | string | 否 | 本地目录名，默认使用 `name` |
| `branch` | string | 否 | 默认目标分支 |
| `base_dir` | string | 否 | 覆盖全局 `base_dir` |

### 5.2 配置结构选择

v0.1 推荐使用扁平的 `repos` 列表，而不是 `groups -> repos` 嵌套结构。

原因：

- 便于保证 `name` 唯一。
- 一个仓库未来可以更容易支持多个标签或分组。
- CLI 过滤逻辑更简单。
- 配置 schema 更容易校验和迁移。

如后续需要多分组，可将 `group` 扩展为 `groups: [work, backend]`。

## 6. CLI 命令 v1

### 6.1 全局参数

```bash
gitbatch --config ~/.gitbatch/config.yaml <command>
gitbatch --group work <command>
gitbatch --repo repo1 <command>
gitbatch --parallel 8 <command>
gitbatch --dry-run <command>
```

建议全局支持：

| 参数 | 说明 |
|------|------|
| `--config <path>` | 指定配置文件路径 |
| `--group <name>` | 选择指定分组 |
| `--repo <name>` | 选择指定仓库，可重复 |
| `--parallel <n>` | 覆盖并发数 |
| `--dry-run` | 只显示将执行的操作，不实际执行 |
| `--verbose` | 输出详细日志 |
| `--log-file <path>` | 写入详细日志 |

### 6.2 内置命令

| 命令 | 说明 |
|------|------|
| `gitbatch list` | 列出配置中的仓库 |
| `gitbatch clone` | 批量克隆 |
| `gitbatch pull` | 批量拉取 |
| `gitbatch status` | 显示本地状态 |
| `gitbatch exec -- <git args>` | 预留扩展命令，首版不实现 |

### 6.3 clone

```bash
gitbatch clone --group work
gitbatch clone --repo repo1 --dry-run
```

行为：

- 如果目标目录不存在，执行 `git clone <url> <dir>`。
- 如果目标目录已存在且是 Git 仓库，默认跳过。
- 如果目标目录已存在但不是 Git 仓库，标记失败。
- 如果配置了 `branch`，可执行 `git clone --branch <branch> <url> <dir>`。

### 6.4 pull

```bash
gitbatch pull --group work
gitbatch pull --rebase
```

默认行为：

```bash
git pull --ff-only <remote> <branch>
```

规则：

- 默认 remote 使用 `settings.default_remote`。
- branch 优先使用仓库配置的 `branch`。
- 如果未配置 branch，使用当前分支。
- `--rebase` 时执行 `git pull --rebase <remote> <branch>`。
- 工作区有未提交变更时，默认跳过并提示。

### 6.5 status

```bash
gitbatch status --group work
```

输出信息：

- 当前分支。
- 工作区是否干净。
- 是否存在 staged/unstaged/untracked 变更。
- 本地与上游 ahead/behind 状态。
- 最近一次错误摘要。

### 6.6 exec 扩展预留

`exec` 用于对目标仓库执行指定 Git 子命令，但首版不实现，只保留扩展接口和安全约束。

未来命令形式：

```bash
gitbatch exec -- status --short
gitbatch exec -- fetch --prune
```

未来行为约束：

- 仅执行 `git <args>`，不执行任意 shell 命令。
- 参数以列表形式传递给 `subprocess`。
- 默认禁止明显危险命令，后续可通过 `--confirm` 放行。

危险命令示例：

- `push --force`
- `reset --hard`
- `clean -fd`
- `branch -D`

首版需要做的是：

- 保留命令注册层的扩展点。
- 保留 `Git Executor` 对任意 Git 参数列表的底层支持。
- 不向用户暴露 `gitbatch exec` 命令。

## 7. 扩展机制预留

首版不实现自定义插件加载，也不要求内置命令完全插件化。首版只需要把命令实现与核心执行能力解耦，避免后续增加 `exec`、tag、branch、merge 或自定义插件时大规模重构。

### 7.1 操作接口草案

```python
class Operation:
    name: str
    description: str

    def run(self, context, repos, args):
        ...
```

首版可以不提供动态发现和外部加载，只需要让 `clone`、`pull`、`status`、`list` 的内部实现接近该接口。

### 7.2 Operation Context

`context` 应包含：

- 标准化配置。
- Git Executor。
- Result Reporter。
- dry-run 状态。
- verbose/log-file 设置。

### 7.3 Operation Result

每个仓库返回结构化结果：

```python
class RepoResult:
    repo_name: str
    status: str  # success, failed, skipped，内部枚举保留英文
    command: list[str]
    returncode: int | None
    stdout: str
    stderr: str
    message: str  # 用户可见信息使用中文
```

整体命令返回：

```python
class CommandResult:
    results: list[RepoResult]
    success_count: int
    failed_count: int
    skipped_count: int
    exit_code: int
```

### 7.4 自定义插件加载

自定义插件加载不属于首版范围。

未来开放时应满足：

- 默认不自动加载任意目录插件。
- 只有显式传入 `--plugin-dir` 时才加载。
- 加载前提示自定义插件是本地代码，会以当前用户权限执行。
- 后续再考虑插件白名单、签名或隔离执行。

## 8. 并发模型

使用 `concurrent.futures.ThreadPoolExecutor` 执行 I/O 型 Git 命令。

规则：

- 默认并发数为 `settings.parallel`。
- 命令行 `--parallel` 可覆盖配置。
- 并发数必须大于 0。
- 每个仓库独立执行。
- 单个仓库失败不取消其他仓库。
- Ctrl-C 时停止调度新任务，并等待已启动任务结束或超时。

输出策略：

- 并发执行时不要交错输出每个 Git 命令的原始 stdout/stderr。
- 每个仓库完成后输出一条摘要。
- `--verbose` 或 `--log-file` 时保留详细输出。

## 9. 安全设计

### 9.1 SSH 与凭据

- 不读取私钥文件内容。
- 不保存 token、password 或 private key。
- 默认继承用户环境中的 `SSH_AUTH_SOCK`。
- `git_ssh_command` 只作为环境变量传给 Git。

### 9.2 subprocess

- 禁止使用 `shell=True`。
- 所有命令使用参数列表。
- 首版不暴露 `exec` 命令，但 `Git Executor` 应支持参数列表形式的通用 Git 调用。
- 日志输出前应尽量脱敏 URL 中的凭据信息。

### 9.3 危险操作

危险操作默认拒绝或要求显式确认。

建议要求 `--confirm` 的操作：

- force push。
- hard reset。
- clean 删除文件。
- 删除分支或 tag。
- 未来的批量 merge/release 操作。

### 9.4 插件风险

自定义插件本质上是本地 Python 代码，具有当前用户权限。文档和 CLI 提示需要明确这一点。

## 10. 错误处理与退出码

### 10.1 单仓库状态

内部状态值保留英文枚举，便于代码实现、测试和后续 JSON 输出；终端展示时转换为中文提示。

| 内部状态 | 终端展示 | 说明 |
|----------|----------|------|
| `success` | 成功 | 操作成功 |
| `failed` | 失败 | 操作失败 |
| `skipped` | 跳过 | 因幂等、过滤或安全策略跳过 |

### 10.2 进程退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有目标仓库成功或安全跳过 |
| `1` | 至少一个仓库失败 |
| `2` | 配置错误或命令参数错误 |
| `130` | 用户中断 |

### 10.3 配置错误

配置错误应在执行任何 Git 命令前失败，例如：

- YAML 格式错误。
- 缺少必填字段。
- repo name 重复。
- base_dir 无法展开。
- parallel 小于等于 0。

## 11. 日志与输出

默认输出应简洁，并以中文提示为主。Git、SSH、stdout、stderr、remote、branch、URL、token 等核心技术词可以保留英文。

默认输出示例：

```text
[repo1] 克隆成功
[repo2] 已跳过：目标目录已存在
[repo3] 执行失败：目标目录不是 Git 仓库

汇总：成功 1 个，跳过 1 个，失败 1 个
```

详细日志包含：

- 实际执行的 Git 参数列表。
- 工作目录。
- stdout/stderr。
- 退出码。
- 耗时。

详细日志示例：

```text
[repo1] 工作目录：/Users/example/projects/repo1
[repo1] 执行命令：git pull --ff-only origin main
[repo1] 退出码：0
[repo1] 耗时：1.23s
```

日志注意事项：

- 用户可见提示优先使用中文。
- 内部状态枚举、字段名和代码标识可以保留英文。
- 避免输出私钥路径以外的敏感内容。
- 对 URL 中的用户名、token、password 做脱敏。
- 并发日志按仓库分块记录，避免交错。

## 12. 技术选型

| 领域 | 选型 |
|------|------|
| 语言 | Python 3.10+ |
| CLI | Click |
| 配置 | PyYAML |
| Git 执行 | subprocess |
| 并发 | concurrent.futures |
| 测试 | pytest |
| 打包 | pyproject.toml |

## 13. MVP 范围

建议 MVP 先实现：

1. 配置加载与校验。
2. `list`。
3. `clone`。
4. `status`。
5. `pull`。
6. 基础并发执行。
7. 统一结果汇总和退出码。
8. dry-run。

`exec` 不属于首版范围，只保留底层 Git Executor 和命令注册层的扩展能力。

自定义插件不属于首版范围，只保留操作接口、上下文对象和结果对象的设计边界，避免后续重构成本过高。

## 14. 后续扩展方向

```bash
gitbatch tag create v1.2.3 --branch main --message "Release"
gitbatch branch create feat-x --source develop
gitbatch merge feat-x --into develop
gitbatch fetch --prune
gitbatch foreach --changed-only -- <git args>
```

后续可考虑：

- 多 group/tag 选择。
- repo include/exclude 规则。
- JSON 输出。
- shell completion。
- 自定义插件。
- GitHub/GitLab API 辅助能力。
- 更完整的 Windows 原生支持。
