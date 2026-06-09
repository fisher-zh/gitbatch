## Why

当前项目已有顶层 README 和使用文档，但源码中承载业务逻辑的各层缺少就近说明，阅读者需要在多个文件之间跳转才能建立模块职责和调用关系的整体认知。

为每个包含业务逻辑的层级补充统一格式的 README，可以降低项目理解、功能扩展和维护排错成本，并为后续文档更新建立一致规则。

## What Changes

- 在项目中每个包含业务逻辑的目录补充 `README.md`，说明该层的职责边界、核心文件、数据流、扩展点和维护注意事项。
- 制定统一的层级 README 编写规则和内容格式，确保不同目录文档结构一致、信息密度适中。
- 将文档覆盖范围限定为有业务逻辑的源码目录和测试目录；缓存、构建产物、工具生成目录不新增文档。
- 文档内容使用中文，代码标识符、命令、错误信息和模块名保持英文。
- 不改变运行时行为、CLI API、配置格式或依赖。

## Capabilities

### New Capabilities
- `layer-readme-documentation`: 约束业务逻辑目录 README 的覆盖范围、统一格式、内容要求和维护规则。

### Modified Capabilities

## Impact

- Affected code: `src/gitbatch/`、`src/gitbatch/operations/`、`tests/` 等包含业务逻辑或验证逻辑的目录将新增或更新 README 文档。
- Affected docs: 根目录 `README.md` 或 `docs/usage.md` 可根据需要补充指向层级 README 的阅读入口。
- APIs/dependencies: 无运行时 API、CLI 参数、配置格式或依赖变更。
- Systems: 无外部系统影响。
