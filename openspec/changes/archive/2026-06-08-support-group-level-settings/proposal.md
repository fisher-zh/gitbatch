## Why

当前配置只支持全局 settings 和 repo 级别覆盖，多个项目分组需要不同默认配置时只能在每个 repo 重复填写，维护成本较高。支持 group 级别配置可以让同一分组共享 base_dir 等默认值，同时保留 repo 级别的精细覆盖能力。

## What Changes

- 新增 group 级别配置块，用于为特定 group 提供默认 `base_dir`。
- 配置解析采用三层优先级：repo 配置 > group 配置 > global settings。
- repo 未指定 group 或 group 未配置对应 settings 时，继续使用全局 settings。
- 保持现有配置兼容，不引入破坏性变更。

## Capabilities

### New Capabilities
- `configuration-inheritance`: 定义全局、group、repo 三层配置继承与覆盖行为。

### Modified Capabilities

## Impact

- 影响配置文件结构与配置解析逻辑。
- 影响 `Settings`、`Config`、`Repository` 等配置模型。
- 影响配置文档、示例和配置解析相关测试。
