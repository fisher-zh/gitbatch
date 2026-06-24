## Why

目前 gitbatch 始终从一个固定路径加载配置（默认 `~/.gitbatch/config.yaml`，或由 `--config` 指定）。当用户维护多个工作目录、每个目录需要各自的仓库集合时，每次都得记得带上 `--config ./config.yaml`。更自然的工作流是：`cd` 进入某个项目文件夹后直接运行 `gitbatch list` / `gitbatch pull`，由它自动发现该文件夹下的配置——就像 `git`、`npm`、`pre-commit` 发现本地配置文件一样。

## What Changes

- 当未提供 `--config` 时，gitbatch SHALL 先在当前工作目录中查找 `./.gitbatch.yaml`，存在则使用它。
- 若 CWD 中未找到 `./.gitbatch.yaml`，行为与现状一致：使用全局默认路径 `~/.gitbatch/config.yaml`。
- 显式提供 `--config <path>` SHALL 仍然具有最高优先级，跳过发现流程（保持现有行为）。
- `gitbatch list` / verbose 输出 SHOULD 明确显示实际加载的是哪个配置文件，方便用户排查意外。

最终优先级：`--config <path>` > `./.gitbatch.yaml` > `~/.gitbatch/config.yaml`。

## Capabilities

### New Capabilities
<!-- 无 -->

### Modified Capabilities
- `config-management`：在回退到默认路径之前，新增"先查 CWD 中的 `./.gitbatch.yaml`"的发现步骤。
- `cli-dispatch`：`--config` 的默认值不再硬编码为某个具体路径，CLI 将路径解析委托给 config-management 层。

## Impact

- 受影响代码：`src/gitbatch/config.py`（`load_config`、默认路径处理）、`src/gitbatch/cli.py`（`--config` 默认值接线）。
- 受影响文档：`README.md`、`README.zh.md`、`DESIGN.md`，以及 `config-management` / `cli-dispatch` 的 spec（按项目规则需同时更新 `.zh.md` 翻译）。
- 受影响测试：`tests/` 中与配置加载相关的测试需新增 CWD 发现、优先级、回退三类用例。
- 不引入新依赖。对已使用 `--config` 或依赖 `~/.gitbatch/config.yaml` 的用户无破坏性变更；若用户碰巧在某个 CWD 下放了名为 `.gitbatch.yaml` 的文件，会出现新的命中行为——在发布说明中明确告知。
