## 1. Git 辅助函数

- [ ] 1.1 新增"读取 `origin` URL"辅助函数（`git remote get-url origin`，缺失时返回 `None`）
- [ ] 1.2 新增"读取当前分支"辅助函数（`git rev-parse --abbrev-ref HEAD`）
- [ ] 1.3 新增"检查本地分支存在"辅助函数（`git rev-parse --verify refs/heads/<branch>`）
- [ ] 1.4 新增"检查远端跟踪分支存在"辅助函数（`git rev-parse --verify refs/remotes/<remote>/<branch>`）
- [ ] 1.5 新增"判断工作区是否脏"辅助函数（`git status --porcelain`）

## 2. sync 操作

- [ ] 2.1 新建 `src/gitbatch/operations/sync.py`，实现 `SyncOperation` 并挂到 `run_for_repos`
- [ ] 2.2 实现目录分类步骤：`MISSING` 委托给 clone 命令，`NON_GIT` 直接失败
- [ ] 2.3 实现 remote URL 对齐步骤（变化时 `set-url`，缺失时 `add`）并记录动作
- [ ] 2.4 实现分支对齐步骤：优先本地分支，其次基于默认 remote 的远端跟踪分支创建本地分支，否则失败
- [ ] 2.5 切换分支前实现"脏工作区跳过"判断
- [ ] 2.6 实现最后的 fast-forward 拉取，失败时透传 Git stderr
- [ ] 2.7 实现 dry-run 计划：仅执行只读 Git 命令，并输出中文计划提示
- [ ] 2.8 为各终态（success/skipped/failed）拼装中文用户提示，概述实际动作

## 3. CLI 接入

- [ ] 3.1 在 `src/gitbatch/operations/__init__.py` 注册 `sync`
- [ ] 3.2 在 `src/gitbatch/cli.py` 增加 `sync` 子命令，并保证全局选项（`--group`、`--repo`、`--parallel`、`--dry-run`）生效

## 4. 测试

- [ ] 4.1 为新增 Git 辅助函数补充覆盖存在/缺失/错误情形的单元测试
- [ ] 4.2 新增 `tests/test_sync.py`，覆盖：缺失目录走 clone、非 Git 目录失败、URL 变更、本地分支切换、跟踪分支创建、远端分支缺失失败、脏工作区跳过、fast-forward 成功、non fast-forward 失败、已一致无动作
- [ ] 4.3 新增 dry-run 测试断言不会调用任何改写 Git 状态的命令
- [ ] 4.4 新增 CLI 测试断言 `gitbatch sync --group <g>` 按预期完成选择
- [ ] 4.5 关键 Git 操作（如 `set-url`、`switch`、跟踪分支创建）失败路径补充错误消息断言

## 5. 文档

- [ ] 5.1 在 `README.md` 与 `README.zh.md` 中新增 `sync` 章节，说明流水线与安全策略
- [ ] 5.2 在 `src/gitbatch/operations/README.md` 中提及 `sync`
- [ ] 5.3 运行 `openspec validate sync-command --strict` 通过校验
