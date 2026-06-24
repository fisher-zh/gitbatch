# gitbatch

`gitbatch` 是一个命令行工具，用于通过单个 YAML 配置文件管理多个 Git 仓库。它可以列出配置仓库、克隆缺失工作目录、查看状态、拉取更新，并把已有工作目录同步到配置中的 URL 和 branch。

语言：[English](README.md) | 中文

## 功能特性

- 使用单个 YAML 文件管理多个 Git 仓库。
- 自动发现当前目录下的 `./.gitbatch.yaml`，否则回退到 `~/.gitbatch/config.yaml`。
- 支持通过 `--group` 和一个或多个 `--repo` 名称选择仓库。
- 提供内置 `list`、`clone`、`status`、`pull`、`sync` 命令。
- 支持从全局 settings、group settings 或 repo 覆盖项继承 `base_dir`。
- 使用可配置并发数并发执行仓库操作。
- 使用 `--dry-run` 预览会修改状态的操作。
- 使用 `--verbose` 输出详细信息，或通过 `--log-file` 写入日志文件。
- 通过参数列表调用 Git，不使用 `shell=True`。
- 复用本机 Git 和 SSH 环境；也可通过配置传递 `GIT_SSH_COMMAND`。

## 安装

开发使用时，在项目根目录以 editable 模式安装：

```bash
python -m pip install -e .
```

安装测试依赖并运行测试套件：

```bash
python -m pip install -e '.[test]'
pytest
```

确认 CLI 可用：

```bash
gitbatch --help
```

## 配置

`gitbatch` 按以下顺序解析配置路径：

1. 已传入的 `--config <path>`。
2. 当前工作目录下的 `./.gitbatch.yaml`（如果存在）。
3. `~/.gitbatch/config.yaml`。

只有严格匹配 `.gitbatch.yaml` 的本地文件名会被自动发现。如果该文件存在但内容非法，错误会被直接报告，`gitbatch` 不会回退到全局默认配置。

示例：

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
  personal:
    base_dir: ~/personal

repos:
  - name: api
    url: git@example.com:team/api.git
    group: work
    branch: main

  - name: web
    url: git@example.com:team/web.git
    group: work
    dir: frontend
    branch: develop

  - name: notes
    url: git@example.com:user/notes.git
    group: personal
    base_dir: ~/notes
```

仓库工作目录解析为 `base_dir / dir`。`dir` 默认使用 `name`；repo 级 `base_dir` 覆盖 group 级 `base_dir`，后者覆盖 `settings.base_dir`。

完整字段、校验规则、继承行为和更多示例见 [使用文档](docs/usage.zh.md)。

## 快速开始

列出所有配置仓库：

```bash
gitbatch list
```

使用指定配置文件：

```bash
gitbatch --config ./config.yaml list
```

克隆所有缺失仓库：

```bash
gitbatch clone
```

只克隆某个 group：

```bash
gitbatch --group work clone
```

查看指定仓库：

```bash
gitbatch --repo api --repo web status
```

使用默认 fast-forward-only 模式拉取某个 group：

```bash
gitbatch --group work pull
```

使用 rebase 拉取：

```bash
gitbatch --group work pull --rebase
```

配置中的 URL 或 branch 变更后，同步已有工作目录：

```bash
gitbatch sync --group work
```

预览会修改状态的操作：

```bash
gitbatch --dry-run --group work clone
```

## 命令

### 全局参数

| 参数 | 说明 |
|------|------|
| `--config <path>` | 使用指定配置文件路径 |
| `--group <name>` | 选择某个 group 中的仓库 |
| `--repo <name>` | 按名称选择仓库，可重复指定 |
| `--parallel <n>` | 覆盖配置中的并发数，必须大于 0 |
| `--dry-run` | 报告计划执行的修改性操作，但不实际执行 |
| `--verbose` | 输出详细命令信息 |
| `--log-file <path>` | 将详细命令信息追加写入日志文件 |

### 子命令

| 命令 | 说明 |
|------|------|
| `list` | 从配置中列出选中的仓库 |
| `clone` | 克隆缺失工作目录，跳过已有 Git 仓库，已有非 Git 目录时报错 |
| `status` | 报告选中 Git 仓库的当前 branch 和工作区状态 |
| `pull` | 默认执行 `git pull --ff-only <remote> <branch>`；支持 `--rebase` |
| `sync` | 克隆缺失工作目录、对齐 `origin`、在安全时切换到配置 branch，然后执行 fast-forward pull |

`sync` 也支持命令局部的 `--group`、`--repo`、`--parallel` 和 `--dry-run` 选项，因此 `gitbatch --group work sync` 和 `gitbatch sync --group work` 都可使用。

详细命令行为和故障排查见 [docs/usage.zh.md](docs/usage.zh.md)。

## 维护者阅读入口

维护代码时，优先阅读离改动位置最近的层级 README：

- [核心包](src/gitbatch/README.md)：CLI 分发、配置加载、仓库选择、Git 执行、结果报告和共享模型。
- [操作层](src/gitbatch/operations/README.md)：operation 抽象、并发 runner 行为，以及 `list` / `clone` / `status` / `pull` / `sync` 具体逻辑。
- [测试层](tests/README.md)：测试文件职责、覆盖意图和新增测试放置规则。

## 安全说明

`gitbatch` 不读取、不保存、不托管 SSH private key、token 或 password。它复用当前 shell 环境中的 Git 和 SSH 配置，例如 `ssh-agent`、`~/.ssh/config`、Git config 和 `SSH_AUTH_SOCK`。

当前版本不暴露 `gitbatch exec`，也不执行任意 shell 命令。所有 Git 调用都通过参数列表执行。

输出和日志详情会对 URL 中嵌入的凭据做脱敏。

## 退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有选中仓库成功或安全跳过 |
| `1` | 至少一个仓库操作失败 |
| `2` | 配置错误、选择错误或命令参数错误 |
| `130` | 用户中断 |
