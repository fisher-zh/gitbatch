## 1. 配置解析

- [x] 1.1 在 `src/gitbatch/config.py` 中定义模块级常量 `LOCAL_CONFIG_FILENAME = ".gitbatch.yaml"`。
- [x] 1.2 新增 `resolve_config_path(explicit: Path | None, cwd: Path | None = None) -> Path`：若提供 `explicit` 则原样返回；否则若 `<cwd>/.gitbatch.yaml` 存在则返回它；都没有则返回 `DEFAULT_CONFIG_PATH`。`cwd` 默认 `Path.cwd()`。
- [x] 1.3 修改 `load_config(path: str | Path | None = None)`：调用 `resolve_config_path`，替换原本内联的 `path or DEFAULT_CONFIG_PATH`。
- [x] 1.4 校验错误语义：CWD 命中的 `.gitbatch.yaml` 若 YAML 非法或不可读，抛出引用该本地路径的 `ConfigError`（不向默认路径回退）。仅在行为对未来读者非显然时才加注释。

## 2. CLI 接线

- [x] 2.1 确认 `src/gitbatch/cli.py` 中 `--config` 仍保持 `default=None`（不内嵌字面默认路径）。
- [x] 2.2 确保 `build_context` 仍把 `options["config_path"]` 直接传给 `load_config`，CLI 不重复实现解析。
- [x] 2.3 `verbose` 打开时，输出一行已解析的配置路径（通过 `Reporter` 或启动处的 `click.echo`）。安静模式保持安静。

## 3. 测试

- [x] 3.1 为 `resolve_config_path` 加单测：即使 `./.gitbatch.yaml` 存在，显式路径仍胜出。
- [x] 3.2 加单测：CWD 中的 `./.gitbatch.yaml` 能被发现并返回。
- [x] 3.3 加单测：`./gitbatch.yaml`（没有点开头）等变体**不**会被发现——回退到 `DEFAULT_CONFIG_PATH`。
- [x] 3.4 加单测：本地无命中时回退到 `DEFAULT_CONFIG_PATH`。
- [x] 3.5 为 `load_config` 加集成式测试：在临时 CWD 中放一份合法的 `.gitbatch.yaml`，确认它被加载且 repos 正确。
- [x] 3.6 加集成式测试：CWD 中存在格式错误的 `.gitbatch.yaml` 时，抛出引用该本地路径的 `ConfigError`，且全局默认路径**不**被读取（通过 mock 或让默认路径以不同方式失败来断言）。
- [x] 3.7 运行 `pytest`，确认现有的默认路径测试仍通过（测试 CWD 中没有 `.gitbatch.yaml`）。

## 4. 文档与翻译

- [x] 4.1 更新 `README.md` 的"配置"/使用章节，描述本地发现（`./.gitbatch.yaml`）与优先级规则。
- [x] 4.2 同步更新 `README.zh.md`。
- [x] 4.3 若 `DESIGN.md` 提及旧的单路径解析逻辑，相应更新。
- [x] 4.4 按项目规则（`.claude/rules/spec-translation.md`），归档时同步在 `openspec/specs/config-management/spec.zh.md` 与 `openspec/specs/cli-dispatch/spec.zh.md` 的英文版旁更新中文翻译。
- [x] 4.5 若仓库中存在 CHANGELOG/发布说明，添加一行"本地配置发现"说明。

## 5. 验证

- [x] 5.1 在仅含 `.gitbatch.yaml` 的临时目录中手动运行 `gitbatch list`，确认加载该文件（用 `--verbose` 看解析路径）。
- [x] 5.2 在不含 `.gitbatch.yaml` 的临时目录中手动运行 `gitbatch list`，确认回退到 `~/.gitbatch/config.yaml`（或如不存在则给出现有错误信息）。
- [x] 5.3 同时存在 `./other.yaml` 与 `./.gitbatch.yaml` 时，手动运行 `gitbatch --config ./other.yaml list`，确认使用的是 `./other.yaml`。
- [x] 5.4 归档前运行 `openspec validate local-config-discovery --strict`。
