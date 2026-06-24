# gitbatch 使用文档

本文档说明如何配置和使用 `gitbatch` 批量管理多个 Git 仓库。

语言：[English](usage.md) | 中文

当前终端输出大多使用英文。部分 `sync` operation 消息仍为中文，这是当前实现行为。

## 1. 安装与验证

在项目根目录以 editable 模式安装：

```bash
python -m pip install -e .
```

确认命令可用：

```bash
gitbatch --help
```

安装测试依赖并运行测试套件：

```bash
python -m pip install -e '.[test]'
pytest
```

## 2. 配置文件解析

`gitbatch` 按以下精确顺序解析配置路径：

1. 如果提供了 `--config <path>`，使用该路径，并进行路径展开。
2. 当前工作目录下的 `./.gitbatch.yaml`（如果存在）。
3. `~/.gitbatch/config.yaml`。

只有 `.gitbatch.yaml` 会被本地自动发现。`gitbatch.yaml` 或 `.gitbatch.yml` 等文件会被忽略，除非通过 `--config` 显式传入。

如果本地 `.gitbatch.yaml` 存在但无法读取或 YAML 非法，`gitbatch` 会报告该错误，不会回退到全局默认配置。

使用 `--verbose` 可以查看实际加载的配置文件：

```bash
gitbatch --verbose list
```

## 3. 配置 Schema

### 3.1 完整示例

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

### 3.2 `settings`

`settings` 可选。省略时使用默认值。

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `base_dir` | string | `.` | 默认仓库父目录 |
| `default_remote` | string | `origin` | `pull` 和 `sync` 使用的 remote 名称 |
| `parallel` | integer | `4` | 默认并发仓库 worker 数，必须大于 0 |
| `timeout` | integer | `300` | 单个 Git 命令超时时间，单位秒，必须大于 0 |
| `git_ssh_command` | string | 未设置 | 可选命令，通过 `GIT_SSH_COMMAND` 传给 Git |

### 3.3 `groups`

`groups` 可选。它是以 group 名称为 key 的对象。当前支持的 group 设置是 `base_dir`。

```yaml
groups:
  work:
    base_dir: ~/work-projects
```

`group` 为 `work` 的 repo 会继承 `~/work-projects`，除非该 repo 自己定义了 `base_dir`。

### 3.4 `repos`

`repos` 必填，且必须是 list。每个 repo 条目必须是 object。

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 仓库唯一名称，供 `--repo` 使用 |
| `url` | string | 是 | Git remote URL |
| `group` | string | 否 | 仓库 group，供 `--group` 和 group 默认值使用 |
| `dir` | string | 否 | 本地目录名，默认使用 `name` |
| `branch` | string | 否 | `clone`、`pull` 和 `sync` 使用的目标 branch |
| `base_dir` | string | 否 | repo 级父目录覆盖项 |

repo name 必须唯一。缺失或重复 name 都是配置错误。

### 3.5 路径展开和 workdir 继承

路径字段支持展开 `~`、环境变量和相对路径。相对路径以进程当前工作目录为基准解析。

仓库 workdir 为：

```text
<resolved base_dir>/<dir>
```

`base_dir` 继承顺序为：

1. repo 级 `base_dir`。
2. 匹配 group 的 `base_dir`。
3. `settings.base_dir`。

如果省略 `dir`，默认使用 `name`。

## 4. 选择仓库

默认选择配置中的所有仓库。

选择一个 group：

```bash
gitbatch --group work list
```

选择一个 repo：

```bash
gitbatch --repo api status
```

选择多个 repo：

```bash
gitbatch --repo api --repo web status
```

组合 group 和 repo selector：

```bash
gitbatch --group work --repo api pull
```

同时使用两个 selector 时，最终选择必须同时满足两个条件。如果任何 `--repo` 名称在完整配置中不存在，命令以退出码 `2` 退出，并输出 `Repo not found: <name>`。

## 5. 全局参数

| 参数 | 说明 |
|------|------|
| `--config <path>` | 使用指定配置文件 |
| `--group <name>` | 选择某个 group 中的仓库 |
| `--repo <name>` | 按名称选择仓库，可重复指定 |
| `--parallel <n>` | 覆盖 `settings.parallel`，必须大于 0 |
| `--dry-run` | 报告计划执行的修改性操作，但不实际执行 |
| `--verbose` | 输出详细命令信息 |
| `--log-file <path>` | 将详细命令信息追加写入日志文件 |
| `-h`, `--help` | 显示帮助 |

全局参数通常放在子命令之前：

```bash
gitbatch --group work --dry-run clone
```

`sync` 命令也接受命令局部的 `--group`、`--repo`、`--parallel` 和 `--dry-run` 参数：

```bash
gitbatch sync --group work --dry-run
```

## 6. `list`：列出配置仓库

从配置中列出所有选中仓库：

```bash
gitbatch list
```

使用指定配置文件：

```bash
gitbatch --config ./config.yaml list
```

当前输出会把每个选中 repo 报告为 success 结果。消息中包含 repo name、URL 和解析后的 workdir。

典型用途：

- 确认加载了哪个配置文件。
- 确认 selector 是否选中了预期仓库。
- 在运行 `clone`、`pull` 或 `sync` 前检查解析后的本地路径。

## 7. `clone`：克隆缺失工作目录

克隆所有 workdir 缺失的选中 repo：

```bash
gitbatch clone
```

克隆一个 group：

```bash
gitbatch --group work clone
```

预览 clone 动作：

```bash
gitbatch --dry-run --group work clone
```

行为：

- workdir 缺失：执行 `git clone <url> <workdir>`。
- workdir 缺失且配置了 `branch`：执行 `git clone --branch <branch> <url> <workdir>`。
- 已存在 Git 仓库：跳过，消息为 `Target directory already exists`。
- 已存在非 Git 目录：失败，消息为 `Target directory is not a Git repository`。
- dry-run：返回 skipped 结果，消息为 `dry-run: would run clone`，不会运行 `git clone`。

## 8. `status`：查看本地状态

查看所有选中仓库：

```bash
gitbatch status
```

查看指定仓库：

```bash
gitbatch --repo api --repo web status
```

行为：

- 不存在或非 Git workdir：失败，消息为 `Target directory is not a Git repository`。
- Git workdir：执行 `git rev-parse --abbrev-ref HEAD` 和 `git status --porcelain=v1 --branch`。
- 成功消息格式为 `branch <branch>,working tree clean` 或 `branch <branch>,has changes`。

如需底层 Git 命令的 stdout/stderr 详情，可使用 `--verbose` 或 `--log-file`。

## 9. `pull`：拉取更新

`pull` 默认使用 fast-forward-only：

```bash
gitbatch pull
```

对每个选中仓库执行：

```bash
git pull --ff-only <remote> <branch>
```

其中：

- `remote` 为 `settings.default_remote`，默认 `origin`。
- `branch` 为 repo 配置中的 `branch`。
- 如果未配置 `branch`，`gitbatch` 通过 `git rev-parse --abbrev-ref HEAD` 读取当前 branch。

使用 rebase 模式：

```bash
gitbatch --group work pull --rebase
```

会执行：

```bash
git pull --rebase <remote> <branch>
```

安全行为：

- 不存在或非 Git workdir：失败。
- `git status --porcelain` 检测到 dirty worktree：跳过，消息为 `Working tree has uncommitted changes`。
- dry-run：跳过，消息为 `dry-run: would run pull`，不会运行 `git pull`。

## 10. `sync`：把 workdir 对齐到配置

修改配置中的 repo URL 或目标 branch 后，可以使用 `sync`：

```bash
gitbatch sync --group work
```

等价的全局参数写法：

```bash
gitbatch --group work sync
```

预览计划变更：

```bash
gitbatch sync --group work --dry-run
```

对每个 repo，`sync` 执行以下流程：

1. 如果 workdir 缺失，使用配置 URL 和可选 branch 克隆。
2. 如果 workdir 存在但不是 Git 仓库，该 repo 失败。
3. 通过 `git remote get-url origin` 读取 `origin`。
4. 如果 `origin` 存在但与配置不同，执行 `git remote set-url origin <url>`。
5. 如果 `origin` 缺失，执行 `git remote add origin <url>`。
6. 通过 `git rev-parse --abbrev-ref HEAD` 读取当前 branch。
7. 目标 branch 来自 repo `branch`；如果省略，则使用当前 branch。
8. 如果当前 branch 与目标 branch 不同，先检查 dirty worktree。
9. 如果目标本地 branch 存在，执行 `git switch <branch>`。
10. 否则，如果 `<remote>/<branch>` 存在，执行 `git switch -c <branch> --track <remote>/<branch>`。
11. 拉取前再次检查 dirty worktree。
12. 执行 `git pull --ff-only <remote> <branch>`。

安全行为：

- 切换 branch 前发现 dirty worktree：跳过，不强制 checkout。
- 拉取前发现 dirty worktree：跳过。
- 缺失远端 branch：失败。
- pull 失败，包括非 fast-forward 失败：失败。
- dry-run 会记录计划执行的修改性命令，不执行 clone、remote add/set-url、switch 或 pull。

`sync` 不会强制 checkout，也不会丢弃本地改动。

## 11. 并发

逐仓库 operation 使用线程池执行。默认并发数来自 `settings.parallel`。

为单次命令覆盖并发数：

```bash
gitbatch --parallel 8 --group work pull
```

该值必须大于 0。单个仓库失败不会取消其他仓库。

## 12. 详细输出和日志

向终端输出详细命令信息：

```bash
gitbatch --verbose status
```

将详细命令信息写入日志文件：

```bash
gitbatch --log-file ./gitbatch.log pull
```

verbose/log 详情包含：

- Git 命令参数。
- return code。
- stdout。
- stderr。

输出或记录日志前，会对 URL 中嵌入的凭据做脱敏。

## 13. Dry Run

使用 `--dry-run` 预览修改性操作：

```bash
gitbatch --dry-run clone
gitbatch --dry-run pull
gitbatch sync --dry-run --group work
```

dry-run 会为计划执行的修改性动作返回 skipped 结果。它主要用于 `clone`、`pull` 和 `sync`；`list` 和 `status` 本身就是只读操作。

## 14. SSH 与凭据

`gitbatch` 不读取、不保存、不生成、不托管 SSH private key、token 或 password。认证由本机 Git 和 SSH 环境处理。

它会继承当前环境和 Git/SSH 配置，例如：

- `SSH_AUTH_SOCK`。
- `ssh-agent`。
- `~/.ssh/config`。
- 当前 shell 可见的 Git 配置。

如有需要，可以配置 SSH 命令：

```yaml
settings:
  git_ssh_command: "ssh -i ~/.ssh/id_ed25519"
```

该值只会通过 `GIT_SSH_COMMAND` 环境变量传递。

当前版本不暴露 `gitbatch exec`，也不运行任意 shell 命令。

## 15. 常见工作流

### 初始化工作区

```bash
gitbatch --config ./team.yaml list
gitbatch --config ./team.yaml --dry-run clone
gitbatch --config ./team.yaml clone
```

### 安全更新所有 work 仓库

```bash
gitbatch --group work status
gitbatch --group work pull
```

### 修改配置中的 remote 或目标 branch

1. 编辑 YAML 文件中的 repo `url` 或 `branch`。
2. 预览 sync：

   ```bash
   gitbatch sync --group work --dry-run
   ```

3. 执行 sync：

   ```bash
   gitbatch sync --group work
   ```

### 诊断失败命令

```bash
gitbatch --verbose --repo api pull
gitbatch --log-file ./gitbatch.log --repo api pull
```

## 16. 故障排查

### 配置文件不存在

如果既没有传 `--config`，也不存在本地 `.gitbatch.yaml`，`gitbatch` 会尝试读取 `~/.gitbatch/config.yaml`。请创建该文件，或传入 `--config`。

### 本地 `.gitbatch.yaml` 非法

本地 `.gitbatch.yaml` 优先级更高。如果它非法，请修复或移除；`gitbatch` 不会静默回退到全局文件。

### `Repo not found`

传给 `--repo` 的名称必须与某个 `repos[].name` 完全匹配。

### Target directory is not a Git repository

`clone`、`status`、`pull` 和 `sync` 会把已存在的非 Git 目录视为失败。请手动移动、删除或转换该目录后再重试。

### Pull 被跳过

`pull` 会跳过有 staged、unstaged 或 untracked changes 的仓库。请先 commit、stash 或清理 worktree。

### Sync 跳过 branch 切换或拉取

当 dirty worktree 可能使切换或拉取不安全时，`sync` 会跳过。请先清理或 stash 本地改动。

### 远端 branch 缺失

如果 `sync` 需要切换到配置 branch，但本地 branch 和 `<remote>/<branch>` 都不存在，该 repo 会失败。请先 fetch 或创建 branch 后重试。

## 17. 退出码

| 退出码 | 说明 |
|--------|------|
| `0` | 所有选中仓库成功或安全跳过 |
| `1` | 至少一个仓库操作失败 |
| `2` | 配置错误、选择错误或命令参数错误 |
| `130` | 用户中断 |
