## 为什么

当前 `gitbatch clone` 只在目标目录缺失时才动作，`gitbatch pull` 也只会在当前分支上做 fast-forward。当用户修改了配置（比如调整某个仓库的 `branch`、改正 `url` 拼写、或者新增了一个仓库），没有任何单一命令可以把每个选中的工作目录"对齐"到配置——用户只能手动 `git checkout`、`git remote set-url` 或者干脆删除目录重新克隆。我们需要一个"把工作目录同步到配置"的一等公民命令。

## 变更内容

- 新增 `gitbatch sync` 子命令，遍历被选中的仓库，把每个工作目录与配置中的 `url`、`branch` 对齐。
- 工作目录缺失时，`sync` 会执行克隆（沿用配置中的 branch），与现有 clone 操作保持一致。
- 已存在 Git 仓库但 `origin` URL 与配置的 `url` 不一致时，`sync` 先执行 `git remote set-url origin <url>`，再进行其他对齐。
- 已存在 Git 仓库但当前分支与配置 `branch` 不一致时，`sync` 切换到配置分支（必要时基于远端创建本地跟踪分支）。
- URL/分支对齐成功后，`sync` 在配置分支上执行 fast-forward `git pull`，让工作目录与远端 tip 保持一致。
- `sync` 采取保守策略：工作区有未提交改动、配置分支无法 fast-forward、或任何前置条件不安全（已存在非 Git 目录、远端分支不存在、detached HEAD 含本地提交等）时，对应仓库标记为 `skipped` 或 `failed` 并输出中文用户提示——绝不强制 checkout，绝不丢弃本地工作。
- `sync` 支持全局的 `--dry-run`、`--group`、`--repo`、`--parallel`，并通过现有 reporter 输出每个仓库的结果。

## 能力

### 新增能力
- `sync-operation`：`gitbatch sync` 命令，把每个选中工作目录对齐到配置中的 URL/branch（缺失时克隆、更新 remote URL、切换分支、fast-forward 拉取），并遵循保守的安全策略。

### 修改能力
- `cli-dispatch`：把 `sync` 注册为内置子命令，与 `list`、`clone`、`status`、`pull` 并列。

## 影响

- 新增 `src/gitbatch/operations/sync.py` 实现该操作，并在 `src/gitbatch/cli.py` 与 `src/gitbatch/operations/__init__.py` 中注册。
- 复用 `repo.classify_directory`、runner、executor；在 `src/gitbatch/git.py` 或 `src/gitbatch/repo.py` 中新增若干底层 Git 辅助函数（读取 `origin` URL、读取当前分支、列出本地/远端分支、判断 ahead/behind）。
- 在 `tests/` 下新增覆盖 dry-run 计划、缺失目录克隆、URL 更新、分支切换、脏工作区跳过、非 fast-forward 跳过等路径的测试。
- 在 `README.md`、`README.zh.md` 及 operations 层的 `README.md` 中补充新命令说明。
- 不破坏现有命令或配置结构。
