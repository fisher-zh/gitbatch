## 背景

`gitbatch` 已支持基于 YAML 配置批量执行 `clone`、`pull`、`status`、`list`。配置中每个仓库包含 `url`、可选 `branch`、可选 `workdir`、`group`。当前的生命周期是分裂的：`clone` 仅在工作目录缺失时触发，`pull` 仅在当前分支上做 fast-forward。没有任何命令负责"在用户改完配置后把工作目录重新对齐"。最常见的触发场景是用户切换了配置的 `branch`、修正了 `url` 拼写，或者在已有分组里追加了新仓库。

新操作必须复用现有的 `OperationContext` / `run_for_repos` 通道、Git executor (`context.executor.run`) 以及 reporter 聚合逻辑，并产出与其他操作风格一致、含中文用户提示的 `RepoResult`。

## 目标 / 非目标

**目标：**
- 新增 `gitbatch sync` 命令，把每个被选中的工作目录对齐到配置中的 `url` 与 `branch`。
- 复用已有原语（缺失即克隆、分支切换、fast-forward 拉取），编排成确定性的"逐仓库流水线"。
- 默认安全：不破坏未提交工作、不强写状态、不静默覆盖发散分支。
- 在每个仓库的报告中清晰呈现执行了什么（更新 URL / 切换分支 / 拉取 / 跳过及原因）。
- 兼容 `--dry-run`、`--group`、`--repo`、`--parallel`，与同级命令保持一致。

**非目标：**
- 第一版不提供 `--force`（proposal 已选择保守路线），后续版本再考虑。
- 不处理 `url` / `branch` 之外的配置同步（如 submodule、hooks、sparse-checkout）。
- 不会清理或删除配置中已不存在的本地分支或 remote。
- 不验证新旧 `url` 是否指向"历史相容"的仓库；只调用 `git remote set-url`，是否同源由用户负责。

## 决策

### 决策 1：新增 `sync` 操作，而不是扩展 `clone` / `pull`

新增 `src/gitbatch/operations/sync.py`，导出 `SyncOperation` 并注册为 `sync` 子命令。

**理由：** `clone`、`pull` 当前契约清晰，可能被脚本依赖。如果让 `clone` 隐式切换分支、`pull` 隐式重写 remote，会造成行为变更与误用风险。独立命令也更便于编写文档，并为未来的 `--force` 语义留出独立扩展点。

**已考虑的替代方案：** 给 `clone` 增加 `--sync` 标志。被否决，因为目录已存在时"克隆"这个动词与实际行为不匹配，并且会让 `batch-operations` 中现有 scenario 变复杂。

### 决策 2：逐仓库流水线，按固定顺序执行

每个仓库走如下流水线，任一阶段非成功则短路其余阶段：

1. **目录分类**（`classify_directory`）。
   - `MISSING` → 执行现有 clone 命令（`git clone [--branch X] URL DIR`）；若失败标记 `failed` 并停止；若成功标记 `success`，动作 `cloned`，无需后续步骤（新克隆已与配置一致）。
   - `NON_GIT` → 标记 `failed`，沿用 clone 的中文提示。
   - `GIT_REPO` → 进入下一步。
2. **对齐 remote URL。** 读取 `git remote get-url origin`。若与 `repo.url` 不同，执行 `git remote set-url origin <repo.url>`；若 `origin` 不存在，执行 `git remote add origin <repo.url>`。若有变化则记录动作 `remote-updated`。
3. **对齐分支。** 读取 `git rev-parse --abbrev-ref HEAD`。目标分支：
   - 若配置了 `repo.branch`，则 target = `repo.branch`；
   - 否则 target = 当前分支（不切换）。
   当前 ≠ target 时：
   - 要求工作区干净（`git status --porcelain` 为空）。否则 → `skipped`，消息 "工作区有未提交改动，跳过分支切换"。
   - 优先使用本地分支：`git rev-parse --verify refs/heads/<target>` 存在 → `git switch <target>`。
   - 否则查 `refs/remotes/<default_remote>/<target>`，存在 → `git switch -c <target> --track <default_remote>/<target>`。
   - 否则 → `failed`，消息 "远端不存在分支 <target>"。
   记录动作 `branch-switched`。
4. **fast-forward 拉取。** 在工作区干净的前提下执行 `git pull --ff-only <default_remote> <target>`。非零退出 → `failed` 并透出 stderr；常见情况是 non-fast-forward，会自然呈现为清晰的 Git 错误。

**理由：** 从"目录形态 → remote → 分支 → tip"的顺序贴合人脑直觉，并能避免不必要的工作（如分支没切就先拉）。短路语义也让 reporter 清爽，不会级联报错。

**已考虑的替代方案：** 先计算"差异计划"再统一应用。被否决，因为这些 Git 命令本身就不原子，线性流水线更易测试与推理。

### 决策 3：Skip 与 Fail 的语义

- **skipped** — 前置条件不满足但工作目录处于可被用户修复的合理状态（脏工作区、dry-run、无事可做）。
- **failed** — 配置或远端状态有误（非 Git 目录、远端分支缺失、non-fast-forward、executor 错误）。会按现有 `aggregate_results` 让批次返回非零退出码。
- **success** — 至少执行了一个对齐动作，或工作目录原本即与配置一致。消息会描述实际动作（`已克隆`、`已更新 origin URL 并切换到 <branch>`、`已是最新` …）。

### 决策 4：dry-run 输出预期流水线

`--dry-run` 下允许执行只读 Git 命令（`remote get-url`、`rev-parse`、`status --porcelain`、`for-each-ref`），但不执行任何写入命令。结果中的 `RepoResult.command` 记录预期命令，并以中文 "dry-run: 计划执行 <动作>" 呈现。

**理由：** 与现有 `clone`/`pull` 的 dry-run 风格一致；只读探测是必要的，否则无法预览哪些仓库会被改动。

### 决策 5：所有 Git 调用走 `context.executor.run`

所有 Git 调用都通过 `context.executor.run([...], cwd=repo.workdir)`，与 `pull`/`status` 一致。新的低层助手以小函数形式放在 `sync.py`（如 `read_origin_url`、`read_current_branch`）；若明显可复用，可上提到 `git.py`。不引入任何新依赖。

## 风险 / 取舍

- **风险：** `git remote set-url` 会静默把工作目录指向无关仓库，后续 `pull --ff-only` 会因 non-fast-forward 报错，给用户造成困惑。
  **缓解：** 在 README / spec 中明确说明，并在结果中输出"已更新 URL"的中文提示让用户知情。后续可加"祖先校验"，本期不做。
- **风险：** `git status` 检查与后续 checkout/pull 之间存在写文件竞态。
  **缓解：** 接受竞态——Git 自身会拒绝覆盖未保存改动，呈现为 `failed` 并透出 Git 原始错误，不会丢数据。
- **风险：** 同一工作目录上的并发 `sync`（parallel > 1 且配置交叠）。
  **缓解：** 不做新的特殊处理；现有命令同样并行按仓库切分，本特性不引入新风险。
- **取舍：** 不提供 `--force` 意味着用户若有意保留发散分支，需手动解决。v1 可接受；后续 change 可加显式开启的 force 语义。
- **取舍：** `sync` 不会基于非默认 remote 创建跟踪分支。若用户有多个 remote 且配置分支仅存在于非 `origin` 上，会失败。可接受，因为现有配置即假定单一默认 remote。

## 迁移计划

无数据或 schema 迁移，纯增量：

1. 实现并测试 `sync`，无需 feature flag。
2. 更新 README / 文档。
3. 发布。现有调用 `clone`/`pull` 的脚本不受影响。

回滚：撤回该 change 即可；磁盘上无需清理，因为 `sync` 仅调用标准 Git 命令。
