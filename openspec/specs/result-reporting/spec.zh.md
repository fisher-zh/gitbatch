# result-reporting 规格

## 目的
定义结构化操作结果、退出码、终端输出和详细日志行为。

## Requirements

### Requirement: 结构化仓库结果
系统必须用结构化结果表示每个仓库操作，包含仓库名称、状态、命令、返回码、stdout、stderr 和面向用户的消息。

#### Scenario: 仓库结果失败
- **WHEN** 某个仓库的 Git 命令失败
- **THEN** 仓库结果状态为 `failed`，并包含失败命令、返回码、stderr 和中文面向用户消息

### Requirement: 命令汇总结果
系统必须将仓库结果聚合为 success、failed、skipped 计数和进程退出码。

#### Scenario: 混合操作结果
- **WHEN** 某次操作有一个成功、一个跳过和一个失败的仓库
- **THEN** 汇总报告 success 1、skipped 1、failed 1，并返回退出码 1

### Requirement: 退出码语义
系统必须为成功、操作失败、配置或参数错误以及用户中断使用稳定的进程退出码。

#### Scenario: 全部成功或安全跳过
- **WHEN** 所有选中的仓库都成功或被安全跳过
- **THEN** 命令以代码 0 退出

#### Scenario: 至少一个仓库失败
- **WHEN** 至少一个选中的仓库在操作执行期间失败
- **THEN** 命令以代码 1 退出

#### Scenario: 配置或参数错误
- **WHEN** 配置加载、校验或 CLI 参数解析失败
- **THEN** 命令以代码 2 退出

#### Scenario: 用户中断
- **WHEN** 用户通过 Ctrl-C 中断执行
- **THEN** 命令以代码 130 退出

### Requirement: 默认英文终端输出
系统默认必须对用户可见的终端提示、状态、汇总和错误使用英文。

#### Scenario: 打印操作汇总
- **WHEN** 批量操作完成
- **THEN** 终端输出包含英文汇总，例如 success、skipped 和 failed 计数

### Requirement: 并发输出不交错
系统必须避免在默认终端输出中交错显示并发运行的 Git 命令的原始 stdout 和 stderr。

#### Scenario: 并发操作完成
- **WHEN** 多个仓库并行完成
- **THEN** 默认输出一次打印一个仓库汇总，而不是混合原始 Git 流

### Requirement: verbose 和 log-file 详情
系统必须通过 `--verbose` 和 `--log-file` 支持详细执行输出。

#### Scenario: 写入详细日志文件
- **WHEN** 用户提供 `--log-file ./gitbatch.log`
- **THEN** 系统将每个仓库的命令、cwd、stdout、stderr、返回码和耗时详情写入日志文件

### Requirement: 人类可读的列表分组
系统必须让 `gitbatch list` 的终端输出能够在视觉上区分仓库分组，同时保留仓库身份信息。

#### Scenario: 打印分组列表标题
- **WHEN** `gitbatch list` 渲染来自多个分组的仓库
- **THEN** 终端输出包含每个分组块的清晰标题，并在每个标题下输出仓库行

#### Scenario: 在分组列表中保留仓库详情
- **WHEN** `gitbatch list` 渲染分组输出
- **THEN** 每个仓库行仍包含用于识别仓库的仓库名称和本地路径或目录信息
