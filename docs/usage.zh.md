# gitbatch 使用文档

本文档说明如何配置和使用 `gitbatch` 批量管理 Git 仓库。

语言：[English](usage.md) | 中文

用户可见的终端输出默认使用英文。

## 1. 安装与运行

在项目根目录安装：

```bash
python -m pip install -e .
```

确认命令可用：

```bash
gitbatch --help
```

如果只想在源码目录内测试，也可以直接运行测试套件：

```bash
python -m pip install -e '.[test]'
pytest
```

## 2. 创建配置文件

默认配置文件路径为：

```text
~/.gitbatch/config.yaml
```

也可以通过 `--config` 指定其他路径：

```bash
gitbatch --config ./config.yaml list
```

### 2.1 完整示例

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
    dir: api
    branch: main

  - name: web
    url: git@example.com:team/web.git
    group: work
    dir: web
    branch: develop

  - name: notes
    url: git@example.com:user/notes.git
    group: personal
    base_dir: ~/notes
```

### 2.2 settings 字段

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `base_dir` | `.` | 默认仓库父目录 |
| `default_remote` | `origin` | `pull` 使用的默认 remote |
| `parallel` | `4` | 默认并发数 |
| `timeout` | `300` | 单个 Git 命令超时时间，单位秒 |
| `git_ssh_command` | 未设置 | 可选 SSH 命令，会通过 `GIT_SSH_COMMAND` 传给 Git |

### 2.3 groups 字段

`groups` 是可选对象，key 为 group 名称，value 为该 group 的默认配置。当前支持配置 `base_dir`。

```yaml
groups:
  work:
    base_dir: ~/work-projects
```

### 2.4 repos 字段

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 仓库唯一名称 |
| `url` | 是 | Git 远程地址 |
| `group` | 否 | 仓库分组，也用于匹配 `groups` 中的默认配置 |
| `dir` | 否 | 本地目录名，默认等于 `name` |
| `branch` | 否 | 默认目标分支 |
| `base_dir` | 否 | 覆盖 group 或全局 `base_dir` |

配置优先级为：repo 字段 > 匹配的 group 配置 > 全局 `settings`。如果 repo 没有 group，或没有匹配的 group 配置，则直接回退到全局 `settings`。

路径字段支持 `~`、环境变量和相对路径展开。

## 3. 选择仓库

默认选择配置中的所有仓库。

按 group 选择：

```bash
gitbatch --group work list
```

按 repo name 选择：

```bash
gitbatch --repo api list
```

选择多个 repo：

```bash
gitbatch --repo api --repo web status
```

`--group` 和 `--repo` 可以组合使用；最终只会操作同时满足条件的仓库。

## 4. list：列出仓库

列出全部仓库：

```bash
gitbatch list
```

使用指定配置文件列出仓库：

```bash
gitbatch --config ./config.yaml list
```

输出会包含仓库名称、URL 和解析后的本地目录。

## 5. clone：批量克隆

`clone` 是 `gitbatch` 的子命令。不指定 `--group` 或 `--repo` 时，默认选择配置文件中的全部仓库，并克隆其中本地目录缺失的仓库：

```bash
gitbatch clone
```

克隆指定分组：

```bash
gitbatch --group work clone
```

只预览 clone 命令：

```bash
gitbatch --dry-run --group work clone
```

行为规则：

- 目标目录不存在时执行 `git clone <url> <dir>`。
- 配置了 `branch` 时执行 `git clone --branch <branch> <url> <dir>`。
- 目标目录已存在且是 Git 仓库时跳过。
- 目标目录已存在但不是 Git 仓库时标记失败。

## 6. status：查看状态

查看所有仓库状态：

```bash
gitbatch status
```

查看指定仓库状态：

```bash
gitbatch --repo api status
```

当前状态输出包含：

- 当前 branch
- 工作区是否干净
- 是否存在变更

## 7. pull：批量拉取

默认使用 fast-forward only：

```bash
gitbatch pull
```

等价于对每个目标仓库执行：

```bash
git pull --ff-only <remote> <branch>
```

其中：

- `remote` 来自 `settings.default_remote`，默认 `origin`。
- `branch` 优先使用 repo 配置中的 `branch`。
- 如果 repo 未配置 `branch`，则使用当前分支。

使用 rebase：

```bash
gitbatch pull --rebase
```

等价于：

```bash
git pull --rebase <remote> <branch>
```

如果工作区存在 staged、unstaged 或 untracked 变更，`pull` 会默认跳过该仓库并输出提示。

## 8. 并发、详细输出和日志

覆盖并发数：

```bash
gitbatch --parallel 8 --group work pull
```

输出详细信息：

```bash
gitbatch --verbose status
```

写入日志文件：

```bash
gitbatch --log-file ./gitbatch.log pull
```

日志内容包含命令、stdout、stderr 和退出码等信息。输出和日志会对 URL 中的凭据做脱敏。

## 9. SSH 与凭据

`gitbatch` 不读取、不保存、不托管 SSH private key、token 或 password。认证交给本机 Git 和 SSH 环境处理。

默认会继承当前环境，例如：

- `SSH_AUTH_SOCK`
- `~/.ssh/config`
- 当前 shell 中的 Git 配置

如果确实需要指定 SSH 命令，可以在配置中设置：

```yaml
settings:
  git_ssh_command: "ssh -i ~/.ssh/id_ed25519"
```

该值只会通过 `GIT_SSH_COMMAND` 环境变量传递给 Git。

## 10. 常见错误

### 配置文件不存在

如果未传 `--config`，工具会读取：

```text
~/.gitbatch/config.yaml
```

可以使用 `--config` 指定路径：

```bash
gitbatch --config ./config.yaml list
```

### repo name 重复

每个 `repos[]` 的 `name` 必须唯一。

### 选择了不存在的 repo

如果运行：

```bash
gitbatch --repo missing list
```

但配置中没有 `missing`，命令会以退出码 `2` 失败。

### clone 目标目录不是 Git 仓库

如果目标目录已经存在但不是 Git 仓库，`clone` 会标记失败。请手动处理该目录后再执行。

### pull 被跳过

如果仓库工作区有未提交变更，`pull` 会跳过。请先提交、stash 或清理变更。

## 11. 退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有目标仓库成功或安全跳过 |
| `1` | 至少一个仓库操作失败 |
| `2` | 配置错误或命令参数错误 |
| `130` | 用户中断 |
