## Requirements

### Requirement: 分组列表输出
系统必须按照每个仓库配置的 `group` 值，将 `gitbatch list` 的仓库输出渲染为分组块。

#### Scenario: 按配置分组列出仓库
- **WHEN** 配置中包含 `work` 和 `personal` 分组的仓库
- **THEN** `gitbatch list` 输出独立的 `work` 和 `personal` 块，并将每个仓库放在其配置分组下

#### Scenario: 保留配置顺序
- **WHEN** 配置以特定顺序列出分组和仓库
- **THEN** `gitbatch list` 按首次出现顺序输出分组块，并按配置顺序输出每个块内的仓库

### Requirement: 未分组仓库块
系统必须将没有配置 `group` 值的仓库放入一个稳定的默认块。

#### Scenario: 列出未分组仓库
- **WHEN** 一个或多个仓库省略 `group` 或定义空的 group 值
- **THEN** `gitbatch list` 将这些仓库输出到 `Ungrouped` 块下

### Requirement: 筛选后的分组输出
系统必须只对 list 命令选择器筛选后剩余的仓库进行分组。

#### Scenario: 只列出选中的分组
- **WHEN** 用户运行 `gitbatch list --group work`
- **THEN** 输出只包含 `work` 分组选中的仓库，并省略无关分组块

#### Scenario: 按名称列出选中的仓库
- **WHEN** 用户运行 `gitbatch list --repo repo1 --repo repo2`，且选中的仓库属于不同分组
- **THEN** 输出只包含这些被选中仓库对应的分组块
