## Why

`gitbatch list` 当前按单一列表输出所有仓库，配置规模变大后不容易快速看出仓库归属与组织关系。需要让列表输出按配置中的分组信息分块展示，提升可读性和日常浏览效率。

## What Changes

- `gitbatch list` 默认按仓库配置中的 `group` 字段分块展示仓库。
- 未配置 `group` 的仓库归入默认块，避免信息丢失。
- 保持现有仓库筛选能力；当用户使用 `--group` 或 `--repo` 筛选时，只展示筛选后的仓库，并按剩余仓库的分组分块。
- 每个块展示清晰的分组标题和该组内仓库条目。
- 不引入破坏性变更，不改变配置文件格式和现有执行类命令行为。

## Capabilities

### New Capabilities

- `grouped-list-output`: 定义 `gitbatch list` 根据配置分组展示仓库的终端输出行为。

### Modified Capabilities

- `result-reporting`: 补充 list 命令的用户可读终端输出要求，要求按分组避免单一平铺列表。

## Impact

- 影响 `gitbatch list` 命令的终端展示格式。
- 复用现有配置中的 `group` 字段和仓库选择逻辑。
- 可能涉及 list 命令实现、输出格式化逻辑和对应测试。
- 不新增运行时依赖，不改变 Git 操作执行流程。
