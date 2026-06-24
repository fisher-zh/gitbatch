## 1. 文档盘点

- [ ] 1.1 审阅当前 CLI、config、operation、reporter 和测试行为，确认用户文档必须描述的内容
- [ ] 1.2 审阅现有 README、设计文档、使用文档、源码层 README、操作层 README 和测试层 README，找出过时或缺失行为

## 2. 用户文档更新

- [ ] 2.1 更新 `README.md` 作为英文项目入口，包含准确的功能、快速开始、命令概览、安全说明、退出码和详细使用文档链接
- [ ] 2.2 更新 `README.zh.md`，提供匹配的中文项目入口内容
- [ ] 2.3 创建或更新详细英文使用文档，覆盖安装、配置发现、配置 schema、继承、仓库选择、命令、dry-run、日志、退出码、工作流和故障排查
- [ ] 2.4 创建或更新匹配的中文使用文档，提供等价示例和安全行为说明

## 3. 维护者文档更新

- [ ] 3.1 更新 `DESIGN.md`，区分当前已实现行为和未来扩展想法，并修正过时的命令/输出表述
- [ ] 3.2 更新 `src/gitbatch/README.md`，反映当前 CLI 分发、配置解析、operation 注册和 `sync` 命令处理
- [ ] 3.3 更新 `src/gitbatch/operations/README.md`，反映当前 operation 集合、`sync` 行为、runner 使用、dry-run 约定和维护规则
- [ ] 3.4 更新 `tests/README.md`，使测试文件职责包含当前 CLI/config/sync 覆盖

## 4. 验证

- [ ] 4.1 检查最终文档 diff，确认英文/中文一致且没有无关运行时改动
- [ ] 4.2 运行现有测试套件，确认文档工作没有改变运行时行为
- [ ] 4.3 运行 `openspec status --change update-project-documentation`，确认变更已准备好 apply，或实现完成后可 archive
