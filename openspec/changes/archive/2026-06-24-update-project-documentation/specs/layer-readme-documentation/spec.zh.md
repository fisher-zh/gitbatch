## MODIFIED Requirements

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
