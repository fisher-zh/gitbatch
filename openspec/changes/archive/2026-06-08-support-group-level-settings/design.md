## Context

当前配置解析从全局 `settings` 生成默认配置，再在每个 repo 上允许单独覆盖 `base_dir`。`group` 字段目前只用于筛选 repo，不参与配置解析。用户希望不同项目分组可以拥有各自的默认配置，并且 repo 级别仍然可以覆盖 group 和 global 默认值。

## Goals / Non-Goals

**Goals:**

- 支持在配置文件中声明 group 级别 settings。
- 明确定义配置优先级为 repo 配置 > group 配置 > global settings。
- 保持现有配置文件继续可用。
- 复用现有字段语义，支持当前 repo 级已有覆盖字段 `base_dir`。

**Non-Goals:**

- 不改变 `group` 作为筛选条件的现有行为。
- 不支持多 group 继承或 group 嵌套继承。
- 不新增外部依赖。
- 不改变 clone、pull、status 等 Git 操作的执行语义。

## Decisions

- 新增顶层 `groups` 配置块，以 group 名称为 key，每个 value 是可继承 settings 对象。
  - 选择该结构是因为配置可读性高，能自然表达“某个 group 的默认值”。
  - 相比在 repo 列表中使用特殊条目，顶层 `groups` 不会混淆 repo 数据和默认配置。

- group settings 先支持 `base_dir` 字段，字段可选。
  - 这是当前 repo 级别已经支持覆盖并会影响每个仓库落盘位置的字段。
  - 其他执行级字段仍保持全局语义，避免同一次批量操作内混用不同 executor 配置。

- repo 解析时按 global settings 初始化，再应用匹配 group settings，最后应用 repo 自身覆盖字段。
  - 这直接实现三层优先级，并且现有 repo 级 `base_dir` 行为保持不变。
  - 如果 repo 没有 group，或 group 没有在 `groups` 中定义，则跳过 group 层。

- 对未知 group 配置不强制要求 repo 使用。
  - 允许先定义 group 默认值，再逐步迁移 repo。
  - 不把未引用 group 视为错误，避免配置组织方式过于严格。

## Risks / Trade-offs

- 未定义 group 的 repo 会静默回退到 global settings → 在文档中明确说明该行为，并通过测试覆盖。
- group settings 字段可选会引入合并逻辑 → 保持合并函数简单，只在配置解析边界处理。
- 顶层 `groups` 名称与 repo `group` 字段需要精确匹配 → 文档和示例中使用一致命名，避免隐式转换。
