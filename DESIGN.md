# gitbatch 设计文档

版本：v0.1

## 1. 概述

`gitbatch` 是面向开发者的命令行工具，用于基于单个 YAML 配置文件批量管理多个 Git 仓库。当前实现支持列出仓库、克隆缺失工作目录、查看本地状态、批量拉取，以及把已有工作目录同步到配置中的 URL 和 branch。

工具默认复用本机已有 Git 与 SSH 环境，例如 `ssh-agent`、`~/.ssh/config`、Git config 和 `SSH_AUTH_SOCK`。它不读取、不保存、不托管 SSH private key、token 或 password。

## 2. 当前实现目标

- **配置集中**：使用单个 YAML 文件描述全局设置、group 默认值和 repo 列表。
- **本地发现**：未传 `--config` 时，优先发现当前目录下的 `./.gitbatch.yaml`，否则使用 `~/.gitbatch/config.yaml`。
- **选择明确**：支持按 `--group` 和一个或多个 `--repo` 选择目标仓库。
- **操作安全**：`clone` 跳过已有 Git 仓库；`pull` 默认使用 `--ff-only` 并跳过 dirty worktree；`sync` 不强制 checkout、不丢弃本地改动。
- **错误隔离**：单个仓库失败不影响其他仓库，最终用 `CommandResult` 汇总成功、跳过和失败数量。
- **执行安全**：所有 Git 调用通过 `subprocess.run()` 参数列表执行，不使用 `shell=True`。
- **可维护扩展**：内置 operation 与 CLI 分发、配置加载、Git 执行和结果报告解耦，便于新增批量操作。

## 3. 当前非目标

当前版本不实现以下能力：

- GitHub/GitLab 等托管平台 API 集成。
- 凭据管理、SSH key 管理或密钥生成。
- 自动解决 merge conflict。
- 强制推送、hard reset、批量删除远端分支等高风险操作。
- 对用户暴露 `gitbatch exec` 或执行任意 shell 命令。
- 外部插件加载或插件沙箱。

## 4. 系统架构

```text
CLI (Click)
  └─ Dispatcher
       ├─ Config Manager
       ├─ Repo Selector
       ├─ Git Executor
       ├─ Result Reporter
       └─ Operations
            ├─ list
            ├─ clone
            ├─ status
            ├─ pull
            └─ sync
```

### 4.1 CLI

`src/gitbatch/cli.py` 负责定义 Click 命令、全局参数、子命令入口和 operation 分发。

全局参数包括：

| 参数 | 说明 |
|------|------|
| `--config <path>` | 指定配置文件路径 |
| `--group <name>` | 选择指定 group |
| `--repo <name>` | 选择指定 repo，可重复指定 |
| `--parallel <n>` | 覆盖配置并发数，必须大于 0 |
| `--dry-run` | 预览修改性操作 |
| `--verbose` | 输出详细信息 |
| `--log-file <path>` | 写入详细日志 |

`sync` 额外支持命令局部的 `--group`、`--repo`、`--parallel` 和 `--dry-run`，因此以下两种形式都有效：

```bash
gitbatch --group work sync
gitbatch sync --group work
```

### 4.2 Config Manager

`src/gitbatch/config.py` 负责解析 YAML 配置并输出标准化后的 `Config` 对象。

配置路径解析优先级：

1. `--config <path>`。
2. 当前工作目录下的 `./.gitbatch.yaml`。
3. `~/.gitbatch/config.yaml`。

只有 `.gitbatch.yaml` 会被本地自动发现。如果该文件存在但无效，错误会直接抛出，不会静默回退。

路径字段会展开 `~`、环境变量和相对路径。相对路径以当前进程工作目录为基准解析。

### 4.3 配置模型

```yaml
settings:
  base_dir: ~/projects
  default_remote: origin
  parallel: 4
  timeout: 300
  # git_ssh_command: "ssh -i ~/.ssh/id_ed25519"

groups:
  work:
    base_dir: ~/work-projects

repos:
  - name: api
    url: git@example.com:team/api.git
    group: work
    dir: api
    branch: main
```

#### settings

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `base_dir` | string | `.` | 默认仓库父目录 |
| `default_remote` | string | `origin` | `pull` 和 `sync` 使用的默认 remote |
| `parallel` | int | `4` | 默认并发数，必须大于 0 |
| `timeout` | int | `300` | 单个 Git 命令超时时间，单位秒，必须大于 0 |
| `git_ssh_command` | string | 未设置 | 可选 SSH 命令，通过 `GIT_SSH_COMMAND` 传给 Git |

#### groups

`groups` 是可选对象，目前只支持为 group 配置 `base_dir`。

#### repos

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 仓库唯一名称 |
| `url` | string | 是 | Git remote URL |
| `group` | string | 否 | 仓库 group |
| `dir` | string | 否 | 本地目录名，默认使用 `name` |
| `branch` | string | 否 | 目标 branch |
| `base_dir` | string | 否 | repo 级父目录覆盖项 |

repo workdir 解析为 `base_dir / dir`。`base_dir` 继承顺序为 repo 级 `base_dir` > group 级 `base_dir` > `settings.base_dir`。

### 4.4 Repo Selector

`src/gitbatch/repo.py` 负责：

- 按 `--group` 过滤 repo。
- 按一个或多个 `--repo` 过滤 repo。
- 在 `--repo` 指向不存在的名称时抛出 `SelectionError`，退出码为 `2`。
- 判断 workdir 状态：缺失、Git 仓库、非 Git 目录。

同时使用 `--group` 和 `--repo` 时，结果必须同时满足两个条件。

### 4.5 Git Executor

`src/gitbatch/git.py` 统一执行 Git 命令。

核心约束：

- 所有命令通过参数列表传给 `subprocess.run()`。
- 不使用 `shell=True`。
- 默认继承当前环境变量。
- 如配置了 `git_ssh_command`，只通过 `GIT_SSH_COMMAND` 传给 Git。
- 支持超时并返回结构化 `GitResult`。

### 4.6 Result Reporter

`src/gitbatch/reporter.py` 负责统一输出每个 repo 的结果和最终 summary。

当前终端输出主要使用英文状态值：`success`、`failed`、`skipped`。部分 `sync` 业务消息仍为中文，因为这是当前实现状态。verbose 输出和 log file 会包含命令参数、return code、stdout 和 stderr，并对 URL 中的凭据做脱敏。

### 4.7 Operations

`src/gitbatch/operations/` 实现内置批量操作。

| Operation | 当前行为 |
|-----------|----------|
| `list` | 从配置中列出选中 repo 的 name、URL 和 workdir |
| `clone` | 克隆缺失 workdir；跳过已有 Git 仓库；已有非 Git 目录时报错 |
| `status` | 对 Git workdir 读取当前 branch 和 `git status --porcelain=v1 --branch` |
| `pull` | dirty worktree 时跳过；默认执行 `git pull --ff-only <remote> <branch>`；支持 `--rebase` |
| `sync` | 克隆缺失 workdir；对齐 `origin`；安全切换/创建 tracking branch；最后执行 fast-forward pull |

逐仓库 operation 通过 `run_for_repos()` 使用 `ThreadPoolExecutor` 并发执行。

## 5. 命令行为

### 5.1 list

```bash
gitbatch list
gitbatch --group work list
```

`list` 不访问文件系统，也不执行 Git 命令。它只展示配置中被 selector 选中的 repo。

### 5.2 clone

```bash
gitbatch clone
gitbatch --group work --dry-run clone
```

行为：

- workdir 不存在：执行 `git clone <url> <workdir>`。
- 配置了 `branch`：执行 `git clone --branch <branch> <url> <workdir>`。
- workdir 已存在且是 Git 仓库：跳过。
- workdir 已存在但不是 Git 仓库：失败。
- dry-run：只返回计划命令，不执行 clone。

### 5.3 status

```bash
gitbatch status
gitbatch --repo api status
```

行为：

- workdir 不是 Git 仓库：失败。
- Git 仓库：读取当前 branch，并根据 porcelain 输出判断 worktree clean 或 has changes。

### 5.4 pull

```bash
gitbatch pull
gitbatch pull --rebase
```

行为：

- workdir 不是 Git 仓库：失败。
- dirty worktree：跳过。
- branch 优先使用 repo 配置的 `branch`，否则读取当前 branch。
- 默认执行 `git pull --ff-only <remote> <branch>`。
- `--rebase` 时执行 `git pull --rebase <remote> <branch>`。
- dry-run：只返回计划命令，不执行 pull。

### 5.5 sync

```bash
gitbatch sync --group work
gitbatch sync --group work --dry-run
```

行为：

- workdir 缺失时按配置克隆。
- workdir 已存在但不是 Git 仓库时失败。
- 读取 `origin`，不同则 `remote set-url`，缺失则 `remote add`。
- target branch 来自 repo `branch`；未配置时使用当前 branch。
- branch 不一致时，先检查 dirty worktree。
- 本地 branch 存在时执行 `git switch <branch>`。
- 远端 tracking branch 存在时执行 `git switch -c <branch> --track <remote>/<branch>`。
- branch 不存在时失败。
- 拉取前再次检查 dirty worktree。
- 最后执行 `git pull --ff-only <remote> <branch>`。

`sync` 不强制 checkout，也不丢弃本地改动。

## 6. 并发模型

逐仓库 operation 使用 `concurrent.futures.ThreadPoolExecutor`。并发数来自 `settings.parallel`，可由 CLI `--parallel` 覆盖。

规则：

- 并发数必须大于 0。
- 每个 repo 独立执行。
- 单个 repo 失败不取消其他 repo。
- `KeyboardInterrupt` 会停止调度并返回 interrupted 结果，最终退出码为 `130`。

## 7. 安全设计

### 7.1 SSH 与凭据

- 不读取 private key 内容。
- 不保存 token、password 或 private key。
- 默认继承用户环境中的 Git 和 SSH 配置。
- `git_ssh_command` 只通过 `GIT_SSH_COMMAND` 传给 Git。

### 7.2 命令执行

- 禁止 shell 字符串拼接。
- 所有 Git 命令使用参数列表。
- 当前不暴露 `exec` 命令。
- 输出和日志路径会对 URL 中的凭据做脱敏。

### 7.3 本地改动保护

- `pull` 在 dirty worktree 时跳过。
- `sync` 在切换 branch 或拉取前检查 dirty worktree。
- `sync` 不使用 force checkout。
- 当前没有 hard reset、clean、force push 等高风险命令。

## 8. 错误处理与退出码

### 8.1 RepoResult 状态

| 状态 | 说明 |
|------|------|
| `success` | 单仓库操作成功 |
| `failed` | 单仓库操作失败 |
| `skipped` | 因幂等、安全策略或 dry-run 跳过 |

### 8.2 进程退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有选中 repo 成功或安全跳过 |
| `1` | 至少一个 repo 失败 |
| `2` | 配置错误、选择错误或命令参数错误 |
| `130` | 用户中断 |

配置错误和选择错误会在执行 Git 命令前失败。

## 9. 测试范围

当前测试覆盖：

- CLI 全局参数、重复 repo selector、`sync` 命令局部 selector 和退出码。
- 配置解析、默认值、路径展开、本地 `.gitbatch.yaml` 发现和 invalid YAML 不回退。
- repo 选择和目录状态识别。
- GitExecutor 参数列表执行、环境变量和超时。
- Reporter summary、verbose、log file 和凭据脱敏。
- operation 的成功、失败、跳过和 dry-run 分支。
- `sync` 的 clone、remote 更新/新增、branch 切换、tracking branch、dirty worktree 跳过和 fast-forward 失败。

## 10. 后续扩展方向

以下能力不是当前实现，只是未来可能方向：

- JSON 输出。
- shell completion。
- 多 group/tag 选择。
- include/exclude selector。
- fetch/prune、tag、branch、merge 等更多 Git operation。
- 受限的 `gitbatch exec`，仅执行 `git <args>`，不执行任意 shell。
- GitHub/GitLab API 辅助能力。
- 外部插件加载机制。

新增高风险能力前，应先补充 OpenSpec 变更、安全约束和测试覆盖。
