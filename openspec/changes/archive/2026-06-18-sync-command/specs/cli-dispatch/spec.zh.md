## MODIFIED Requirements

### 需求：内置命令注册
系统 SHALL 把 `list`、`clone`、`status`、`pull`、`sync` 作为第一版内置子命令对外暴露。

#### 场景：执行已知内置命令
- **WHEN** 用户执行 `gitbatch clone --group work`
- **THEN** 系统把 clone 操作分派到 group 为 `work` 的仓库

#### 场景：执行 sync 内置命令
- **WHEN** 用户执行 `gitbatch sync --group work`
- **THEN** 系统把 sync 操作分派到 group 为 `work` 的仓库
