## 目的

为在此代码库中工作的自动化 AI 代理（Copilot / code assistants）提供一份可执行的、与仓库实际结构紧密相关的快速指南。目标是让代理在缺乏上下文时能进行安全、可验证的更改并快速找出需人工确认的边界。

## 快速探查（第一件要做的事 — 自动化步骤）

1. 确认语言/入口：查找以下任一文件以确定语言和运行命令：
   - `pyproject.toml`, `requirements.txt`, `setup.py` （Python）
   - `package.json` （Node）
   - `go.mod` （Go）
   - `pom.xml` / `build.gradle` （Java）
   - `Dockerfile`（容器化入口）
2. 查找代码入口和可运行脚本：
   - Python: 搜索 `if __name__ == "__main__"`, `uvicorn`, `gunicorn`, `app =`。
   - Node: 查找 `scripts.start`/`index.js`/`server.js`。
3. 查找测试和 CI：
   - `tests/`, `test_*.py`, `jest.config.js`, `.github/workflows/`。

## 发现到可运行命令的速查表（常用）

- Python (pytest): `python -m pytest -q`
- Node: `npm test` 或 `yarn test`
- Go: `go test ./...`
- Java (Maven): `mvn -q test`

如果仓库没有上述文件，先生成一个短清单并请求仓库所有者补充 `README.md` 或指明主分支的运行/测试步骤。

## 项目结构与约定（当仓库存在代码时，优先遵循这些模式）

- 源码目录通常为 `src/` 或 顶层包目录；优先在这些目录中进行改动。
- 测试放在 `tests/` 或与源码对等的 `*_test` 文件中；修改代码后务必运行相应测试命令。
- 配置优先读取 `config/`, `.env`, 或 `settings` 命名的文件；不要将凭据写入仓库。

示例（若存在）：
- 若找到 `pyproject.toml` 且其中包含 `tool.poetry.scripts` 或 `entry-points`，使用对应的入口脚本来运行或测试。

## 代码修改与 PR 提交约定（可自动化执行的最小安全策略）

1. 小改动优先：每次提交应只修改一类问题（bug 修复、单元测试、样式）。
2. 运行本地测试（若存在）且确保无失败。把测试命令及其输出摘入 PR 描述摘要。示例：`Ran: python -m pytest -q — 12 passed`。
3. 如果改动影响运行时配置或外部接口（数据库、队列、API），在 PR 中明确标注“需人工审批/验证”。

## 整合外部系统与集成点（代理发现流程）

当你发现以下关键词或文件，请做额外检查并在 PR 中记录：
- `DATABASE_URL`, `REDIS_URL`, `BROKER_URL`, `KUBECONFIG`（外部依赖）
- `Dockerfile`, `k8s/`, `.github/workflows/`（部署或 CI 改动需更谨慎）

## 若本仓库缺乏上下文（当前状态）

我没有在仓库中发现已有的 AI 指南或 README（未检测到 `README.md`、`.github/copilot-instructions.md` 等）。请人工提供：

- 项目语言/运行命令（或举例 Docker 镜像）
- 关键路径（如主模块、测试目录、构建脚本）

如果你不提供这些，我将：
1. 在 PR 中只提交非常小的、可回滚的改动（如文档或类型注释）。
2. 把需要手动确认的改动标记为 draft PR 并在描述里列出未决问题。

## 如何向我反馈或补充上下文

- 在本项目根目录添加或更新 `README.md` 来说明运行/测试命令，或直接在回话里告诉我主入口文件和测试命令。

---
请检查并告诉我是否要按此模板写入 `.github/copilot-instructions.md`（我已将该文件添加为初稿）。如果有项目特有的文件/命令，请把路径或示例粘贴给我，我会立刻把它们合并进指南。
