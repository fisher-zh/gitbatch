## Context

`gitbatch` 当前通过 `src/gitbatch/config.py` 中的 `load_config(path)` 加载配置。CLI（`src/gitbatch/cli.py`）将 `--config` 的 `default` 设为 `None`，当未传入路径时，`load_config` 会回退到硬编码的 `DEFAULT_CONFIG_PATH = Path("~/.gitbatch/config.yaml")`。

用户维护多个工作目录，每个目录对应一组不同的仓库。今天每次切换目录都要显式 `--config ./config.yaml`（或软链/替换全局文件）。这种摩擦完全可以被工具吸收，沿用 `git`、`pre-commit`、`npm`、基于 `pyproject.toml` 的工具链所建立的惯例：当前工作目录中存在配置文件时优先使用它。

约束：
- 向后兼容：已经使用 `--config` 或 `~/.gitbatch/config.yaml` 的用户不应感知任何行为差异。
- 改动小且自洽——只触及配置解析与一处 CLI 默认值。本设计文档主要用于在编码前固定发现规则（文件名、优先级、错误语义）。

## Goals / Non-Goals

**Goals:**
- 用户在项目目录里运行 `gitbatch <cmd>`，当目录里存在 `./.gitbatch.yaml` 时自动使用它。
- 保持 `--config <path>` 作为明确的、跳过所有发现的覆盖入口。
- 保持全局默认值（`~/.gitbatch/config.yaml`）作为没有本地文件时的回退，使"无文件夹配置"的旧场景行为不变。
- 让用户能轻易看出*实际加载*的是哪个配置（verbose / 启动行），避免静默踩坑。
- 仅使用单一固定的本地文件名，行为可预测、易于文档化。

**Non-Goals:**
- 向上递归祖先目录寻找配置（`git` 风格）。本期不做，仅检查 CWD 本身；未来如有需求可再加。
- 把本地配置与全局默认合并。第一个解析到的配置即胜出，不进行分层合并。
- 在一次运行中按子目录分别发现配置。启动时解析一次，全程使用。
- 支持多种本地文件名变体（`gitbatch.yaml`、`.yml` 等）。只接受一个名字——见下。
- 改动配置文件本身的 schema、默认值或校验规则。

## Decisions

### 本地发现文件名
固定单一名字：**当前工作目录下的 `.gitbatch.yaml`**。

理由：用户明确要求"一个文件名"而非列表。单一名字消除歧义（"哪个胜出？"），spec 简短，并贴合"隐藏的工具配置 dotfile"惯例（`.eslintrc`、`.prettierrc`、`.editorconfig`、`.pre-commit-config.yaml`）——很适合放在用户项目文件旁边的工具专用配置。

考虑过的替代方案：
- 四个候选（`gitbatch.yaml`、`gitbatch.yml`、`.gitbatch.yaml`、`.gitbatch.yml`）：更宽容，但同时存在多个时会产生歧义；用户显式偏好一个名字。
- 显式可见的 `gitbatch.yaml`：与 `pyproject.toml` 风格一致，但用户选择了点开头形式，尊重该选择。

### 优先级
1. `--config <path>`（显式）—— 按原样使用，不发现、不回退。
2. CWD 中的 `./.gitbatch.yaml` —— 存在则使用。
3. 全局默认（`~/.gitbatch/config.yaml`）—— 仅在 CWD 未命中时使用。

理由：显式优先于隐式，本地优先于全局。这与用户表达的心智模型一致："我在这个文件夹里，就用这个文件夹的配置"。

### 错误语义
- `--config <显式路径>` 不存在：`ConfigError`，退出码 2（沿用现有行为）。
- CWD 没有 `./.gitbatch.yaml` 且默认路径不存在：`ConfigError` 且消息引用默认路径（沿用现有行为——为不破坏依赖 grep 的用户，错误信息保持不变）。
- `./.gitbatch.yaml` 存在但不可读 / YAML 非法：直接抛出*该文件*的错误，**不**静默回退到全局默认。否则会掩盖真实 bug——用户既然把文件放在那里，就是显式选择了它。

### 发现逻辑放在哪
在 `config.py` 中新增小工具 `resolve_config_path(explicit: Path | None, cwd: Path | None = None) -> Path`。`load_config` 调用它。CLI 传入 `cwd=Path.cwd()`（或依赖工具的默认值）。把发现逻辑放在 `config.py`（而不是 `cli.py`）意味着库调用方与测试都能享有相同行为，CLI 层保持薄。

CLI 中 `--config` 选项的 `default` 仍为 `None`（已经如此）；CLI 不再把 `~/.gitbatch/config.yaml` 作为字面默认值——这个字符串只出现在一处：`config.py`。在 `config.py` 中定义对应常量 `LOCAL_CONFIG_FILENAME = ".gitbatch.yaml"`。

### 可见性
`verbose` 打开时，`Reporter`（或在启动处的一行 `click.echo`）打印 `Loaded config: <resolved-path>`。几乎零成本，却把"为啥它选了*那个*文件？"变成一行可诊断的输出。安静模式保持安静。

## Risks / Trade-offs

- **风险**：用户在某个工作目录已经存在一个 `.gitbatch.yaml` 的无关文件（如测试 fixture、其他项目），结果被意外命中。→ **缓解**：dotfile 名字是 gitbatch 专属，意外冲突不太可能；verbose 模式打印解析后的路径；发布说明显著提示新发现行为，用户可按需重命名。
- **风险**：本地 `.gitbatch.yaml` 损坏会硬失败，而以前会落到全局配置上。→ **缓解**：这正是合理行为（文件存在即表达意图），与 `git` 处理损坏的本地 `.git/config` 一致。spec 场景已记录。
- **取舍**：我们不向上递归。若用户从项目子目录运行 `gitbatch`，仍需在项目根，或显式 `--config`。v1 可接受；后续若加上向上搜索也不会破坏现契约（CWD 命中仍会胜出）。
- **取舍**：单一文件名意味着如果用户不小心写成 `gitbatch.yaml`（没有点）会静默落到全局默认。可接受：规则就是一个名字、有文档；verbose 模式让解析过程可见。
