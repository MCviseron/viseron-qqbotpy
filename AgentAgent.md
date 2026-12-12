# AgentAgent.md — 修改与发布工作流（必读）

> 本文件是 viseron-qqbotpy 的固定工作流。**收到任何修改指令后，先读本文件，再按九步执行。**
> 位置：仓库根目录 `viseron-botpy/AgentAgent.md`（随代码版本控制）。
> 工作区根 `D:\Program\QQ-Bot-Class\qqbotpy-source-code` 只是容器，不是 git 仓库；所有 git 操作都在 `viseron-botpy\` 内。

## 工作流程（九步，逐条固定，保留原意与括注，不得删减）

1. 收到修改指令，开始修改。
2. 修改完成后，代码级别检测。
3. 若要求了实机测试则进行实机测试。
4. 根据发布纪律。执行发布分级。（仅分级）
5. 梳理所有文档
6. 根据分级的发布级别。进行发布（推送+tag）或本地暂存。（明确npm发布是随tag的trustpublish）
7. GitHub Release 由 CI 自动补全（publish.yml 在 npm 校验通过后按 CHANGELOG 生成；已存在则跳过）。需要镜像同步时可 npm PUT；断网或补录历史版本时用 gh 兜底。
8. 等待检测npm发布成功。
9. 输出。

## 发布纪律（分级）

- 修复类补丁版（0.1.x）：可直接发布，无需询问。
- 新增功能的大版本（0.2.0 等）：必须先征得用户同意才能发布。

## 配套约定

- npm 发布随 tag 触发（GitHub Actions 的 trusted publishing，OIDC，无 token）。
- GitHub Release 由 CI 自动创建（tag → publish.yml → 校验 npm 成功 → 从 CHANGELOG 提取正文 → gh release create，已存在则跳过）；本地 gh 仅作兜底。
- 每个已发布版本都应有对应的 GitHub Release（用 gh 补全）；release 正文从 CHANGELOG.md 对应版本段落提取，不再放桌面文件；历史上已放到桌面的 release 文件在发布完成后可删除。

---

## 本项目适配（npm → PyPI）

上面的模板以 npm 为例；本仓库是 **Python 包，发布到 PyPI**，一一对应如下：

| 模板里的 npm | 本项目实际 |
|---|---|
| npm 发布 | **PyPI 发布**（包名 `viseron-qqbotpy`） |
| publish.yml | `.github/workflows/publish-pypi.yml`（推 `v*` tag 触发） |
| npm 校验通过 | PyPI JSON API 出现该版本：`https://pypi.org/pypi/viseron-qqbotpy/<ver>/json` |
| trusted publishing / OIDC / 无 token | 同：`pypa/gh-action-pypi-publish`，`id-token: write`，environment `pypi` |
| 镜像同步 npm PUT | PyPI 无此操作；预发布走 TestPyPI（`publish-testpypi.yml`，推 main 触发） |
| gh 兜底 | 同：本地 `gh release create`（已登录 MCviseron，repo 权限） |

### 版本号规则（vX.Y.Z）

- 小改动（bug 修复、字段修正、少量补充、文档整理）→ **Z+1**（补丁版，可直接发）
- 成批新增接口 / 较大重构 / 不兼容改动 → **Y+1 且 Z 归零**（功能版，需用户同意）
- DSH（DeepSeek Harness）本身升级 → **X+1 且 Y/Z 归零**
- `pyproject.toml` 与 `src/viseron_qqbotpy/__init__.py` 版本必须一致；发版前跑 `python scripts/check_release.py`

### 九步在本项目的落点

1. 改 `src/` + `docs/` + `tests/`（代码与文档同批，不允许只改一边）。
2. 代码级检测：`python -m pytest -q -rs`、`python -m build`、`python -m twine check dist/*`、`python scripts/check_release.py`。
3. 仅当用户要求实机测试且 `.env` 凭据有效时跑 `tests/test_live.py`；凭据失效（`100016`）则 skip，并在输出注明「真机未验证」。
4. 按发布纪律分级：补丁版可直接发；功能版先征得用户同意。（此步只分级，不发布）
5. 梳理所有文档：根 README 特性、`docs/05-API参考.md` 方法清单、`docs/04-功能指南.md`、`docs/02-基础能力.md`、`CHANGELOG.md`；涉及发布/CI 的还要更新 `docs/09-构建与发布.md`。
6. 补丁版：`git commit` + `git tag -a vX.Y.Z` + `git push origin main` + `git push origin vX.Y.Z`；功能版未获同意则只 commit 到 `[Unreleased]` 本地暂存，不打 tag。
7. GitHub Release 由 CI 的 `release` job 在 PyPI 校验通过后从 CHANGELOG 提取正文 `gh release create`（已存在则跳过）；补录历史版本用本地 `gh` + `scripts/release_notes.py`。
8. 轮询 PyPI JSON 直到该版本出现（wheel + sdist）。
9. 输出：报告路径、测试结果、版本号、commit 与 tag、push 复核、GitHub Release 链接、未验证项与限制。

### 关键事实（避免踩坑）

- origin = `https://github.com/MCviseron/viseron-qqbotpy.git`（与 `viseron-botpy.git` 是同一仓库）。
- Python = `C:\Users\25639\.conda\envs\ChatClone-BotPy\python.exe`（pytest / build / twine 已装）。
- 推 **main** → TestPyPI；推 **v\* tag** → 正式 PyPI + GitHub Release。
- 报告 / 日志 / 快照在 `reports\`（仓库外，不 commit）；`reports/doc-snapshots/<日期>/` 是跨轮基线，**绝不删**。
- 官方文档抓取走 `reports/tools/qq_doc_snapshot.py`（本机 fake-ip，`web_fetch` 抓 `bot.q.qq.com` 会被拒，用 Python urllib）。
- 控制台是 GBK，中文会乱码；判断内容一律写 UTF-8 文件再用 read 工具看。
- GitHub 推送偶发 `Connection reset / TLS error`，重试 5~8 次是正常的。
- `pwsh` 报 `auto review failed: schema missing/ambiguous` 是 harness 故障，换 `win_bash`。
- 上游 `botpy\` 与工作区 `summary.md` 只读，不改不提交。
