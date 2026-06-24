# user-documentation Specification

## Purpose
定义面向用户文档的要求，说明安装、配置、仓库选择、命令行为、执行控制、故障排查和安全边界。

## Requirements

### Requirement: 用户文档说明安装和配置
项目必须提供面向用户的文档，说明如何以开发模式安装工具、安装测试依赖、运行测试，以及创建有效的 YAML 配置文件。

#### Scenario: 用户阅读设置说明
- **WHEN** 用户打开主要使用文档
- **THEN** 文档说明 editable 安装、测试依赖安装和测试命令

#### Scenario: 用户阅读配置说明
- **WHEN** 用户阅读配置章节
- **THEN** 文档说明 `settings`、`groups` 和 `repos` 字段、必填字段、默认值以及路径展开行为

### Requirement: 用户文档说明配置发现和继承
项目必须记录精确的配置路径解析顺序，以及用于计算每个仓库工作目录的继承顺序。

#### Scenario: 用户依赖本地配置发现
- **WHEN** 用户阅读配置发现章节
- **THEN** 文档说明 `--config <path>` 优先，其次是 `./.gitbatch.yaml`，最后是 `~/.gitbatch/config.yaml`

#### Scenario: 用户依赖 base_dir 继承
- **WHEN** 用户阅读仓库路径章节
- **THEN** 文档说明 repo 级 `base_dir` 覆盖 group 级 `base_dir`，后者覆盖 `settings.base_dir`，且 `dir` 默认使用 `name`

### Requirement: 用户文档说明仓库选择
项目必须记录用户如何通过 `--group` 和可重复的 `--repo` 选项选择仓库，以及缺失 selector 如何报告。

#### Scenario: 用户按分组过滤
- **WHEN** 用户阅读命令示例
- **THEN** 文档包含对批量命令应用 `--group <name>` 的示例

#### Scenario: 用户按仓库名过滤
- **WHEN** 用户阅读命令示例
- **THEN** 文档包含应用一个或多个 `--repo <name>` selector 的示例

### Requirement: 用户文档说明命令行为
项目必须记录 `list`、`clone`、`status`、`pull` 和 `sync` 的行为、关键选项、安全检查和示例。

#### Scenario: 用户阅读 list 文档
- **WHEN** 用户阅读 `list` 命令章节
- **THEN** 文档说明会从配置中列出选中仓库的名称、分组、URL 和 workdir

#### Scenario: 用户阅读 clone 文档
- **WHEN** 用户阅读 `clone` 命令章节
- **THEN** 文档说明缺失目录会被克隆，已有 Git 仓库会被跳过，已有非 Git 目录会失败

#### Scenario: 用户阅读 status 文档
- **WHEN** 用户阅读 `status` 命令章节
- **THEN** 文档说明如何报告缺失目录、非 Git 目录、当前分支、dirty 状态和 status 输出

#### Scenario: 用户阅读 pull 文档
- **WHEN** 用户阅读 `pull` 命令章节
- **THEN** 文档说明默认 fast-forward-only pull、`--rebase`、分支选择和 dirty worktree 跳过行为

#### Scenario: 用户阅读 sync 文档
- **WHEN** 用户阅读 `sync` 命令章节
- **THEN** 文档说明克隆缺失仓库、对齐 `origin`、在安全时切换或创建 tracking branch、执行 fast-forward-only pull，并跳过 dirty worktree

### Requirement: 用户文档说明执行控制和结果
项目必须记录 dry-run、verbose 输出、log-file 输出、并发覆盖、退出码和故障排查指导。

#### Scenario: 用户预览命令
- **WHEN** 用户阅读 dry-run 文档
- **THEN** 文档说明 `--dry-run` 会报告计划动作而不执行会修改状态的 Git 命令

#### Scenario: 用户排查失败
- **WHEN** 用户阅读故障排查文档
- **THEN** 文档说明如何使用 `--verbose`、`--log-file`、退出码和常见失败消息诊断问题

### Requirement: 用户文档保留安全和语言约束
项目必须记录安全边界，并在存在英文和中文用户文档时保持成对维护。

#### Scenario: 用户阅读安全说明
- **WHEN** 用户阅读安全文档
- **THEN** 文档说明 gitbatch 不管理凭据、不暴露 `exec`、使用参数列表执行 Git 命令，并依赖用户自己的 Git 和 SSH 环境

#### Scenario: 用户审阅双语文档
- **WHEN** 某份用户文档同时存在英文和中文版本
- **THEN** 两个版本描述相同的命令、选项、示例和安全行为
