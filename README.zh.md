# gitbatch

`gitbatch` 是一个面向开发者的命令行工具，用于基于单个 YAML 配置文件批量管理多个 Git 仓库。当前版本支持列出仓库、批量克隆、查看状态和批量拉取。

语言：[English](README.md) | 中文

## 功能特性

- 使用 YAML 文件集中配置多个 Git 仓库
- 支持按 `group` 或 `repo name` 选择目标仓库
- 支持 `list`、`clone`、`status`、`pull` 四个内置命令
- `clone` 对已存在的 Git 仓库默认跳过
- `pull` 默认使用 `git pull --ff-only`，并在工作区有未提交变更时跳过
- 使用参数列表调用 `subprocess`，不使用 `shell=True`
- 默认继承本机 Git、SSH 和 shell 环境
- 可选通过 `GIT_SSH_COMMAND` 传递自定义 SSH 命令
- 支持并发执行、dry-run、verbose 输出和 log file
- 用户可见输出默认使用英文

## 安装

开发环境中可使用 editable 安装：

```bash
python -m pip install -e .
```

安装测试依赖：

```bash
python -m pip install -e '.[test]'
```

运行测试：

```bash
pytest
```

## 配置文件

默认配置路径：

```text
~/.gitbatch/config.yaml
```

示例配置：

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
  - name: repo1
    url: git@example.com:org/repo1.git
    group: work
    dir: repo1
    branch: main

  - name: repo2
    url: git@example.com:org/repo2.git
    group: work
    dir: repo2
    branch: develop

  - name: dotfiles
    url: git@example.com:user/dotfiles.git
    group: personal
    base_dir: ~/dotfiles
```

## 快速开始

列出所有仓库：

```bash
gitbatch list
```

指定配置文件：

```bash
gitbatch --config ./config.yaml list
```

克隆配置中的全部缺失仓库：

```bash
gitbatch clone
```

按分组克隆：

```bash
gitbatch --group work clone
```

查看指定仓库状态：

```bash
gitbatch --repo repo1 status
```

批量拉取：

```bash
gitbatch --group work pull
```

使用 rebase 拉取：

```bash
gitbatch --group work pull --rebase
```

只预览将执行的操作：

```bash
gitbatch --dry-run --group work clone
```

更多使用说明见 [使用文档](docs/usage.zh.md)。

## 维护者阅读入口

维护代码时，优先阅读离改动位置最近的层级 README：

- [核心包](src/gitbatch/README.md)：CLI 分发、配置加载、仓库选择、Git 执行、结果报告和共享模型。
- [操作层](src/gitbatch/operations/README.md)：operation 抽象、并发 runner 行为，以及 `list` / `clone` / `status` / `pull` 具体逻辑。
- [测试层](tests/README.md)：测试文件职责、覆盖意图和新增测试放置规则。

## 命令

### 全局参数

| 参数 | 说明 |
|------|------|
| `--config <path>` | 指定配置文件路径，默认 `~/.gitbatch/config.yaml` |
| `--group <name>` | 只选择指定分组的仓库 |
| `--repo <name>` | 只选择指定仓库，可重复指定 |
| `--parallel <n>` | 覆盖配置中的并发数，必须大于 0 |
| `--dry-run` | 只显示将执行的操作，不实际执行 Git 命令 |
| `--verbose` | 输出详细执行信息 |
| `--log-file <path>` | 将详细执行信息写入日志文件 |

### 子命令

| 命令 | 说明 |
|------|------|
| `list` | 列出配置中的仓库 |
| `clone` | 克隆缺失的仓库，跳过已存在的 Git 仓库 |
| `status` | 查看本地仓库状态 |
| `pull` | 拉取仓库，默认 `--ff-only` |

## 安全说明

`gitbatch` 不读取、不保存、不托管 SSH private key、token 或 password。工具默认复用当前 shell 环境中的 Git 和 SSH 配置，例如 `ssh-agent`、`~/.ssh/config` 和 `SSH_AUTH_SOCK`。

当前版本不暴露 `gitbatch exec`，也不执行任意 shell 命令。所有 Git 调用都通过参数列表执行。

## 退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有目标仓库成功或安全跳过 |
| `1` | 至少一个仓库操作失败 |
| `2` | 配置错误或命令参数错误 |
| `130` | 用户中断 |
