# sync-operation Specification

## Purpose
定义 `gitbatch sync` 命令：使用保守、非破坏性的流程，把本地仓库工作目录与配置中的 URL 和分支对齐。

## Requirements

### 需求：sync 命令把工作目录对齐到配置
系统 SHALL 提供 `gitbatch sync`，把每个被选中的仓库的工作目录与配置中的 `url` 和 `branch` 对齐。每个仓库都 SHALL 走一条"逐仓库流水线"，遇到非成功步骤即短路：目录分类、remote URL 对齐、分支对齐、fast-forward 拉取。每个仓库都 SHALL 输出一条 `RepoResult`，附带描述实际动作的中文用户提示。

#### 场景：已经一致
- **WHEN** 工作目录是 Git 仓库、`origin` URL 与 `repo.url` 一致、当前分支与 `repo.branch` 一致、工作区干净，且 `git pull --ff-only` 报告无更新
- **THEN** 操作把仓库标记为 `success`，并输出"已是最新"等中文提示

### 需求：sync 对缺失工作目录执行克隆
当目标目录不存在时，系统 SHALL 像 `gitbatch clone` 一样按配置 branch 执行克隆，并 SHALL NOT 在克隆成功后继续执行其余流水线步骤。

#### 场景：克隆缺失目录（无 branch 配置）
- **WHEN** 选中仓库的目标目录不存在且未配置 branch
- **THEN** 系统执行 `git clone <url> <dir>`，并把仓库标记为 `success`

#### 场景：克隆缺失目录（含 branch 配置）
- **WHEN** 选中仓库的目标目录不存在，且配置了 branch `main`
- **THEN** 系统执行 `git clone --branch main <url> <dir>`，并把仓库标记为 `success`

### 需求：sync 在已存在非 Git 目录上失败
当目标目录已存在但不是 Git 仓库时，系统 SHALL 把该仓库标记为 `failed`。

#### 场景：目标目录非 Git 仓库
- **WHEN** 选中仓库的目标目录已存在且不是 Git 仓库
- **THEN** sync 操作把仓库标记为 `failed`，并输出"目标目录不是 Git 仓库"等中文提示

### 需求：sync 对齐 origin 远端 URL
对已存在的 Git 仓库，系统 SHALL 保证 `origin` 指向 `repo.url`。若 `origin` 缺失，系统 SHALL 执行 `git remote add origin <url>`；若 `origin` 已存在但 URL 不同，系统 SHALL 执行 `git remote set-url origin <url>`。系统 SHALL NOT 校验新旧 URL 之间历史是否相容。

#### 场景：origin URL 与配置不一致
- **WHEN** 已存在仓库的 `origin` 指向 `https://example.com/old.git`，配置 `url` 为 `https://example.com/new.git`
- **THEN** 操作执行 `git remote set-url origin https://example.com/new.git`，并在结果中标注 URL 已更新

#### 场景：origin 远端缺失
- **WHEN** 已存在仓库没有 `origin` 远端，配置 `url` 为 `https://example.com/new.git`
- **THEN** 操作执行 `git remote add origin https://example.com/new.git`，并在结果中标注已新增 origin

### 需求：sync 在安全前提下切换到配置分支
当当前分支与 `repo.branch` 不一致时，系统 SHALL 仅在工作区干净时切换分支。系统 SHALL 优先使用本地已有分支 `git switch <branch>`；若不存在但配置默认 remote 上存在远端跟踪分支，则 SHALL 通过 `git switch -c <branch> --track <default_remote>/<branch>` 创建跟踪分支；两者都不存在则 SHALL 把该仓库标记为 `failed` 并提示"远端不存在该分支"。

#### 场景：切换到已存在的本地分支
- **WHEN** 当前分支为 `main`，`repo.branch` 为 `dev`，工作区干净，且本地存在 `dev` 分支
- **THEN** 操作执行 `git switch dev`，并在结果中标注分支已切换

#### 场景：基于远端创建跟踪分支
- **WHEN** 当前分支为 `main`，`repo.branch` 为 `feature-x`，工作区干净，本地不存在 `feature-x`，但 `origin/feature-x` 存在
- **THEN** 操作执行 `git switch -c feature-x --track origin/feature-x`，并在结果中标注分支已切换

#### 场景：远端不存在配置分支
- **WHEN** 当前分支为 `main`，`repo.branch` 为 `does-not-exist`，工作区干净，本地无该分支，远端也无对应分支
- **THEN** 操作把仓库标记为 `failed`，并输出"远端不存在该分支"等中文提示

#### 场景：脏工作区跳过分支切换
- **WHEN** 当前分支与 `repo.branch` 不一致，且工作区有未提交改动
- **THEN** 操作把仓库标记为 `skipped`，并输出"工作区有未提交改动，跳过分支切换"等中文提示

### 需求：sync 对配置分支执行 fast-forward
URL 与分支对齐成功后，系统 SHALL 在配置分支上执行 `git pull --ff-only <default_remote> <branch>`。当无法 fast-forward 时，系统 SHALL 把该仓库标记为 `failed`，并把 Git 的 stderr 透传到 `RepoResult`。

#### 场景：fast-forward 成功
- **WHEN** 工作区干净，已在配置分支上，且远端干净领先若干提交
- **THEN** 操作执行 `git pull --ff-only origin <branch>`，并把仓库标记为 `success`

#### 场景：non fast-forward 发散
- **WHEN** 配置分支与本地分支已发散
- **THEN** 操作把仓库标记为 `failed`，结果中包含 Git stderr

### 需求：sync 在拉取前跳过脏工作区
当 URL/分支对齐之后工作区仍有未提交改动时，系统 SHALL 拒绝执行 `git pull`，并把仓库标记为 `skipped`，避免破坏性命令。

#### 场景：拉取前的脏工作区
- **WHEN** 工作区有暂存/未暂存/未跟踪改动，且当前已在配置分支
- **THEN** 操作把仓库标记为 `skipped`，并输出"工作区有未提交改动"等中文提示

### 需求：sync dry-run 仅做计划不做改动
系统 SHALL 支持 `sync` 的 `--dry-run`。在 dry-run 模式下，系统 SHALL 仅执行决定计划所需的只读 Git 命令（如读取 `origin` URL、当前分支、工作区状态、可用分支），且 SHALL NOT 执行任何改写 Git 状态的命令。每个仓库的结果 SHALL 用中文描述计划动作。

#### 场景：dry-run 计划分支切换与拉取
- **WHEN** 用户在工作区干净、当前分支与配置分支不一致的仓库上运行 `gitbatch --dry-run sync`
- **THEN** 操作输出描述"计划切换分支并拉取"的中文 dry-run 消息，且不执行任何改写命令

### 需求：sync 兼容标准批处理选项
系统 SHALL 在调度 `sync` 时应用全局 `--group`、`--repo`、`--parallel`，与同级批处理命令保持一致。

#### 场景：按 group 过滤的 sync
- **WHEN** 用户运行 `gitbatch --group work sync`
- **THEN** 操作仅作用于 group 为 `work` 的仓库
