# layer-readme-documentation Specification

## Purpose
定义维护层级 README 文件的要求，用于说明源码职责、扩展规则和测试归属，并且不改变运行时行为。

## Requirements
### Requirement: 业务逻辑目录具备层级 README
项目必须在每个包含业务逻辑、扩展规则、编排逻辑或测试策略的目录中提供 `README.md` 文件。

#### Scenario: 源码包文档存在
- **WHEN** 维护者查看负责 CLI 行为、配置、仓库发现、Git 执行、报告或操作分发的源码包目录
- **THEN** 该目录包含 `README.md`，说明该层职责和维护规则

#### Scenario: 操作层文档存在
- **WHEN** 维护者查看定义或实现批量操作的目录
- **THEN** 该目录包含 `README.md`，说明 operation 抽象、runner 协调方式和具体操作职责

#### Scenario: 测试层文档存在
- **WHEN** 维护者查看测试目录
- **THEN** 该目录包含 `README.md`，说明测试文件职责、覆盖意图以及未来测试应放置的位置

### Requirement: 层级 README 使用一致结构
每份层级 `README.md` 必须使用一致的章节结构，便于读者横向比较不同目录的职责。

#### Scenario: 包含必要章节
- **WHEN** 新增或更新层级 `README.md`
- **THEN** 文档包含层级职责、不负责范围、关键文件、核心流程、扩展和维护规则、阅读建议等章节

#### Scenario: 不强制填充低价值章节
- **WHEN** 某个必要章节对特定层级没有有意义的内容
- **THEN** 文档可以省略该章节，或用简短文字说明不存在相关内容，不添加填充性内容

### Requirement: 层级 README 内容可维护
层级 README 必须描述当前源码行为和维护边界，避免重复应直接从代码阅读的实现细节。当命令注册、operation 实现、配置发现或测试职责发生变化时，最近的层级 README 必须同步更新以匹配当前源码树。

#### Scenario: 文档反映当前行为
- **WHEN** 维护者阅读层级 `README.md`
- **THEN** 其中描述的职责、文件角色、命令注册、operation 列表和扩展规则与当前源码树一致

#### Scenario: 文档不改变运行时行为
- **WHEN** 新增或更新层级 README 文件
- **THEN** 不改变 CLI 行为、配置格式、运行时依赖或 Git 执行行为

#### Scenario: 新 operation 记录在操作层文档中
- **WHEN** 内置 operation 被新增、移除或行为发生实质变化
- **THEN** `src/gitbatch/operations/README.md` 说明该 operation 的职责、安全行为和维护指导

#### Scenario: CLI 分发变化记录在核心层文档中
- **WHEN** 全局选项、命令局部选项、配置路径解析或 operation 注册发生变化
- **THEN** `src/gitbatch/README.md` 说明更新后的 CLI 分发和上下文构建职责

#### Scenario: 测试归属变化记录在测试层文档中
- **WHEN** 新增测试文件或主要测试职责
- **THEN** `tests/README.md` 说明该行为由哪里覆盖，以及未来相关测试应放置的位置

### Requirement: 层级 README 遵循项目语言规则
层级 README 必须使用简体中文编写正文，同时保留英文代码标识符、文件路径、命令、模块名、警告和错误信息。

#### Scenario: 应用中英混排约定
- **WHEN** 层级 `README.md` 描述模块、命令、函数、类、警告或错误信息
- **THEN** 正文使用简体中文，技术标识符保持英文
