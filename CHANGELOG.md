# Changelog

本项目的所有重要变更都会记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Added

- 暂无。

## [0.5.2] - 2027-01-02

### Changed

- 文档自检：把「当前 PyPI 版本」的过期引用从 0.4.2 统一为 **0.5.2**，并标注「以 PyPI 页面为准」
  （根 README、`docs/01-快速开始.md`、`docs/09-构建与发布.md` 的安装示例与 §7 已发布版本表）。
- `docs/09-构建与发布.md`：构建 / twine 示例输出里的产物名改为 0.5.2；
  手动发版示例（版本号、commit/tag）更新为 0.5.1 → 0.5.2，修正「0.3.0 对应 v0.4.3」的笔误为 0.5.2 对应 v0.5.2；
  `check_release --expect-tag` 示例改为 v0.5.2。
- `docs/10-自动化任务.md`：版本规则示例更新到 0.5.x。

### Notes

- 本轮官方零变更（changelog/urls/urls-autogen 三份快照字节级一致，变更记录最新仍是 20261225）；
  以上均为文档自检结果，无代码逻辑改动。

## [0.5.1] - 2026-12-26

### Changed

- 对齐平台文档 2026-12-23：**频道日程相关接口全部下线**（获取日程列表 / 获取日程详情 / 创建日程 / 修改日程 / 删除日程）。
  SDK 的 `get_schedules` / `get_schedule` / `create_schedule` / `update_schedule` / `delete_schedule`
  保留仅为兼容旧代码，docstring 标注「已下线 2026-12-23」，新代码不要使用。
- `docs/04-功能指南.md` 第 8 节加下线提示，8.1–8.4 标题标【已下线】；补上缺失的 `get_schedule`（获取日程详情）说明。
- `docs/05-API参考.md` 5 个日程方法标注【已下线 2026-12-23】；README 特性列表加注。
- 2026-12-25 官方「优化错误码描述」为文案性改动，不涉及字段/取值，SDK 原样透传 `err_code`/`message`，无代码影响。

## [0.5.0] - 2026-12-19

### Added

- 对齐平台文档 2026-12-11 新增接口：`get_group_announces(group_openid, cursor=None, limit=None)`
  → `GET /v2/groups/{group_openid}/announces`（群公告 + 入群须知，游标分页，limit 默认 10 最大 50，30 QPS）。
- 类型提示新增 `GroupAnnouncement`、`GroupAnnouncementList`、`BotPermissionItem`、`SuggestPrompt`。
- 2026-12-11 新增 4 个群事件（模型 + dispatcher 解析 + 主包导出）：
  - `GROUP_BOT_PROACTIVE_MSG_CHANGE` → `GroupBotProactiveMsgChangeEvent`
  - `GROUP_BOT_RECV_SCOPE_CHANGE` → `GroupBotRecvScopeChangeEvent`
  - `GROUP_MEMBER_ROLE_CHANGE` → `GroupMemberRoleChangeEvent`
  - `GROUP_BOT_PERMISSION_CHANGE` → `GroupBotPermissionChangeEvent`
- 对齐平台文档 2026-12-18：`post_c2c_message(..., suggest_prompt=[...])` 支持自动建议
  （最多 3 条、每条 ≤20 汉字、非空，仅文本/Markdown 消息）；流式消息的状态 20 末片可通过 `**fields` 携带。
- `HTTPClient` 重试对齐官方「错误处理与重试策略」（2026-12-18）：
  - `err_code` 50000000–59999999（服务端错误）→ 指数退避 + 随机抖动后重试；
  - `err_code` 40011027（AccessToken 无效/过期）→ 刷新 token 后重试；
  - 最多 3 次尝试（初始 + 2 次重试），其它错误码立即抛 `APIError` 不重试。
- 新增 `tests/test_group_sync.py`（9 个）与 `tests/test_http_retry.py`（4 个）离线测试。

### Changed

- `docs/03-事件监听.md`：事件表新增 4 个新事件与字段说明；`GROUP_MSG_RECEIVE` / `GROUP_MSG_REJECT`
  标注**已于 2026-12-18 下线**（并入 `GROUP_BOT_RECV_SCOPE_CHANGE`），SDK 保留旧解析仅为兼容。
- `docs/04-功能指南.md`：
  - 3.6 单聊消息补充 `suggest_prompt` 示例与限制；
  - 10.1 群信息补充 `owner_openid` / `owner_union_openid` 与 30 QPS；
  - 10.2 机器人群内状态补充 `admin_permissions`；
  - 新增 10.13「查询群公告列表」；
  - 8.11 / 8.12 频道公告标注平台已下线（SDK 保留 `create_announce` / `delete_announce` 仅为兼容）。
- `docs/05-API参考.md` 补 `get_group_announces`、`suggest_prompt`、群信息/状态新字段；
  `docs/02-基础能力.md` 新增「错误处理与重试策略」小节与 4 个新类型；根 README 特性同步。

## [0.4.7] - 2026-12-12

### Added

- 新增 `AgentAgent.md`：固化九步修改/发布工作流、发布纪律（补丁版直发 / 功能版需用户同意）与 npm→PyPI 适配，防止漏读文档。
- 新增 `scripts/release_notes.py`：从 CHANGELOG.md 提取指定版本段落作为 GitHub Release 正文（CI 与本地 gh 共用）。
- `publish-pypi.yml` 新增 `release` job：PyPI 校验通过后从 CHANGELOG 提取正文 `gh release create`（已存在则跳过）。

### Changed

- `docs/04-功能指南.md` 富媒体章节新增「11.0 file_type 对照表」：1 图片 / 2 视频 / 3 语音 / 4 文件，
  补齐格式与软/硬限制（20/200 MB、30/200、20/200、200/200）、
  **超过软限制自动降级为文件**、单聊与群聊上传互不通用、`md5_10m` 秒传等规则（依据官方「富媒体使用说明」）。
- 修正 11.1 里漏写的 `file_type=4`（原来只写 1 图片 / 2 视频 / 3 语音，与本文档其他小节不一致）。
- 根 README 特性列表补齐近期能力：`at_user` / `cmd_enter` / `cmd_input`、`get_user_info`、
  事件模型的 `message_type` / `ark_data` / `msg_elements` / `union_group_openid`、`RECALL_ALREADY_GONE`。

### Notes

- 本轮官方零变更（变更记录最新仍是 20261127，字节级比对三个快照文件全部一致），
  文档部分为自检结果；另按用户要求固化工作流并补齐 GitHub Release 自动化。

## [0.4.6] - 2026-12-05

### Added

- 事件模型补齐接收侧字段（依据官方「消息类型」总览页与 GROUP_MESSAGE_CREATE /
  C2C_MESSAGE_CREATE 事件页）：
  - `GroupMessage` / `C2CMessage` 新增 `message_type`、`message_scene`、`ark_data`、`msg_elements`；
  - `message_type`：0 文本 / 3 结构化卡片 / 101 并行消息 / 102 聊天记录 / 103 引用消息。
- 新增 `tests/test_message_content.py`（5 个）：文本 / 卡片 / 引用 / 缺失字段默认值。
- 新增审计脚本 `reports/tools/audit_endpoints.py`：把官方 48 个 server 接口页与
  `api.py` 的路由做归一化比对（路径参数统一成 `*`），输出尚未封装的接口。

### Changed

- `docs/03-事件监听.md` 的 GroupMessage / C2CMessage 字段表补齐上述字段，
  并新增「message_type 速查」表。
- `docs/04-功能指南.md` 新增 3.12「接收侧：结构化卡片与引用消息」，说明按 `message_type`
  选择字段、附件走 `attachments`、`message_scene.ext` 的用途。

### Notes

- 本轮官方零变更（变更记录最新仍是 20261127），以上全部来自文档自检。

## [0.4.5] - 2026-11-28

### Added

- 对齐平台文档 2026-11-27：群消息撤回新增两个可区分的错误码
  （`40064009` 已被其他成员撤回、`40064010` 已被本机器人撤回），
  新增常量 `RECALL_ALREADY_GONE`（这两个码的集合），业务上可当「已撤回」处理。
- 新增 `tests/test_recall.py`：3 个离线测试，覆盖常量取值、撤回路由、以及
  `APIError.code` 可直接与该集合比较。

### Changed

- `docs/04-功能指南.md` 3.4「撤回群消息」补齐完整错误码表（含 40064004 超时不在已撤回集合内）、
  2 分钟时限、管理员/普通成员权限差异，以及 `RECALL_ALREADY_GONE` 用法示例。
- `docs/04-功能指南.md` 10.6「查询群禁言状态」补齐 `global_rule` 字段说明，并写明
  **全员禁言只能查不能设**（写接口只接受 members[]，频道才有 mute_all），
  附「单次 ≤20 个、最长 30 天、不能操作群主/管理员/机器人」的限制。
- `docs/02-基础能力.md` 9.1 补充 `RECALL_ALREADY_GONE` 的说明。

## [0.4.4] - 2026-11-21

### Added

- 对齐平台文档 2026-11-16 新增接口：`get_user_info(openid)` → `GET /v2/users/{user_openid}/info`，
  返回 union_openid / username / avatar / allow_proactive_msg（10 QPS）。
- types 新增 `UserInfo` 类型提示。
- 事件模型补齐 2026-11-16 新字段：`User.member_nickname`（群内昵称）、
  `GroupMessage.union_group_openid` 与 `GroupMessage.member_nickname`（取自 author 的便捷字段）、
  `GroupManageEvent.union_group_openid`、`GroupMemberEvent.union_group_openid`。
- 新增 `tests/test_user_info.py`：6 个离线测试，覆盖新接口路径、User.member_nickname 解析、
  GroupMessage 的新字段与 member_nickname 优先级、两个群事件对象的 union_group_openid。
- 新增 `cmd_enter(text)` / `cmd_input(text, show=None, reference=False)`：生成平台「文本交互」页的
  指令嵌字 `<qqbot-cmd-enter />` / `<qqbot-cmd-input />`（仅文字子频道 markdown），自动 urlencode，
  text/show 为空或超过 100 字符时抛 `ValueError`。
- `tests/test_message_card.py` 补充指令嵌字用例（urlencode、show 默认值、reference 开关、长度校验）。

### Changed

- `docs/04-功能指南.md` 新增 3.10「私聊回复群消息」（用群消息 msg_id 走单聊接口）、
  3.11「指令嵌字（文本子频道）」与 16「用户信息」（`get_user_info` 用法 + 事件里新增的用户/群字段）；
  3.10 记录了 2026-11-17 的规则变化：被动回复有效期 5 分钟 → **60 分钟**、
  次数上限 5 次 → **50 次**（机器人账号管理员是群主/管理员时，群内与私聊回复共用）。
- `docs/05-API参考.md` 第 7 节新增 `get_user_info`。
- `docs/03-事件监听.md` 的 GroupMessage / C2CMessage / User / GroupMemberEvent 字段表补齐新字段。
- `docs/02-基础能力.md` 类型辅助章节补充 UserInfo 与 User.member_nickname。

## [0.4.3] - 2026-11-20

### Added

- 新增 `at_user(openid)`：生成平台「文本交互」要求的 `<qqbot-at-user id="..." />` @用户标签。
  - 群聊仅 markdown 消息可用，id 填 `member_openid`；
  - 文字子频道支持文本 / 图文 / markdown，id 填 `user_openid`；
  - 空 id 或含引号 / 尖括号 / 空白时抛 `ValueError`。
- 补充 `tests/test_message_card.py` 中 @用户 相关用例（标签形状、非法 id、群聊 markdown、子频道文本）。

### Changed

- 安装方式改为 **PyPI 优先**：README 与 `docs/01-快速开始.md` 现在第一步就是
  `pip install viseron-qqbotpy`，可选依赖写成 `pip install "viseron-qqbotpy[ext]"` /
  `"[webhook]"`，源码安装（`pip install -e ".[dev]"`）降为「要改代码时」的备选。
- 补充安装排错：国内镜像同步延迟时改用 `-i https://pypi.org/simple/`、
  装到旧版本时的清理步骤、以及用 `__version__` + `__file__` 确认装的是哪一份。
- `docs/09-构建与发布.md`：第 1 节三种安装方式改为「PyPI → 源码 → 本地产物」，
  第 7 节由「当前已构建的产物（0.3.0）」改为「已发布的版本」表（PyPI 0.4.2 / TestPyPI 0.4.3），
  并说明「推 main 只更新 TestPyPI、推 tag 才更新 PyPI」。
- `docs/02-基础能力.md`、`docs/06-扩展工具.md`、`docs/08-Webhook签名.md` 的可选依赖安装
  统一改为 PyPI 写法（保留源码写法作为备选）。
- 文档里示例版本号统一到 0.4.x（原为 0.2.0 / 0.3.0）。
- **docs 目录整体改名并加序号**，按文件名排序即为阅读顺序；`docs/README.md` 改为带说明的索引表。
  旧名 → 新名对照：

  | 旧 | 新 |
  |---|---|
  | getting-started.md | 01-快速开始.md |
  | core.md | 02-基础能力.md |
  | events.md | 03-事件监听.md |
  | features.md | 04-功能指南.md |
  | api-reference.md | 05-API参考.md |
  | ext.md | 06-扩展工具.md |
  | management.md | 07-面板与群管理.md |
  | webhook.md | 08-Webhook签名.md |
  | publish.md | 09-构建与发布.md |
  | automation.md | 10-自动化任务.md |

- `04-功能指南.md` 顶部新增目录表，15 个章节可直接跳转。
- `04-功能指南.md` 的「3.9 @全部成员」扩写为「3.9 @ 能力（@用户 / @全部成员）」，
  补上平台支持矩阵（群聊 @用户仅 markdown、子频道 id 用 user_openid）与旧协议弃用说明。
- `02-基础能力.md` 新增「9.1 @ 标记」小节，说明 `AT_EVERYONE` 与 `at_user` 的差异与限制。
- 仓库 README 与各文档内的交叉链接全部指向新的中文文件名。
- `tests/test_docs_coverage.py` 的文档路径跟随改名更新。

## [0.4.2] - 2026-11-13

### Added

- 新增 docs/automation.md：QQ 文档同步自动化任务定义、任务卡字段、版本规则和验收标准。
- docs/publish.md 增加完整手动发布流程，覆盖 ChatClone-BotPy 环境、测试、构建、twine 检查、TestPyPI、PyPI、发布后验证和 tag 推送。
- README 与 docs/README.md 增加自动化任务文档入口。
- 新增 GitHub Actions 自动发布（Trusted Publishing / OIDC，无需在仓库保存任何 API Token）：
  `.github/workflows/publish-testpypi.yml`（推 main 或手动触发发 TestPyPI）与
  `.github/workflows/publish-pypi.yml`（推 `v*` tag 自动发正式 PyPI），
  两者都先跑 pytest、版本一致性检查、build、twine check，再交给 pypa/gh-action-pypi-publish 上传。
- 新增 `scripts/check_release.py`：校验 pyproject 与 __init__ 版本一致、版本号无本地标记、
  tag 必须等于 `v<version>`；CI 与本地共用。
- docs/publish.md 新增第 9 节，说明 Trusted Publishing 原理、两个 workflow、
  PyPI / TestPyPI 的 pending publisher 四个字段、推荐发布流程与常见失败。

## [0.4.1] - 2026-10-31

### Added

- 对齐平台文档 2026-10-28 新增的图文卡片消息：post_group_message / post_c2c_message 新增 card 参数，配合 msg_type=8 使用；卡片结构为 {"type": "tuwen", "content": {title, description, url, pic_url}}。
- 对齐平台文档 2026-10-26 新增的群聊 @全部成员：新增常量 AT_EVERYONE（值 `<qqbot-at-everyone />`），放进文本消息的 content 或 Markdown 消息的 markdown.content 即可 @全部成员。
- types 新增 MessageCard、MessageCardContent 类型提示，并从主包导出 AT_EVERYONE。
- 新增 tests/test_message_card.py：6 个离线测试，覆盖群聊/单聊卡片请求体、card 缺省时不发送、AT_EVERYONE 常量值，以及文本与 Markdown 中的 @全部成员透传。

### Changed

- docs/api-reference.md 第 8、9 节补充 msg_type 取值（新增 8=图文卡片）与 card 参数。
- docs/features.md 新增 3.8 发送图文卡片、3.9 @全部成员。
- docs/core.md 类型辅助章节补充 MessageCard / MessageCardContent / AT_EVERYONE。
- README 特性列表补充图文卡片与 @全部成员一行。
- 版本号提升到 0.4.1（pyproject.toml 与 __init__.py）。

## [0.4.0] - 2026-10-24

### Added

- 对齐平台文档 2026-10-21 新增的素材管理接口：prepare_media_image（申请上传，返回 upload_id / presigned_url / expires_in）、complete_media_image（完成上传，返回 image_id / url / ttl / preview_url）、get_media_images（分页查询有效图片）、delete_media_image（删除图片并释放配额）。
- 新增 put_presigned_image：向预签名地址直传图片二进制并返回 ETag，Content-Type 与 prepare 声明保持一致。
- 新增 upload_markdown_image：一步完成 prepare → PUT → complete，直接返回 complete 结果（含 qqbot-media:// 引用）。
- 新增 guess_image_content_type：按扩展名推断 png / jpeg / gif / webp 的 MIME 类型，未知扩展名抛 ValueError。
- types 新增 MediaImagePrepare、MediaImageComplete、MediaImage、MediaImageList 类型提示。
- 新增 tests/test_media_api.py：14 个离线测试，覆盖四个接口的路径与请求体、MIME 推断、以及 upload_markdown_image 的三步流程（PUT 用桩替换，不联网）。

### Changed

- docs/api-reference.md 新增第 13 节「素材管理（Markdown 图片）」，原错误类型章节顺延为第 14 节。
- docs/features.md 新增第 15 节素材管理，含一键上传、Markdown 引用、分步调用、查询与删除。
- docs/core.md 的类型辅助章节补充 4 个素材管理 TypedDict。
- README 特性列表补充 Markdown 素材管理一行。
- 版本号统一提升到 0.4.0（pyproject.toml 与 __init__.py）。

## [0.3.0] - 2026-10-01

### Added

- 新增 upload_group_media：封装群聊富媒体分片上传完整流程，依次完成预上传、分片 PUT、分片完成和文件合并，调用后直接返回 files 接口结果。
- 新增 upload_c2c_media：封装单聊富媒体分片上传完整流程，调用后直接返回 files 接口结果。
- 新增 Panel / PanelItem：面向对象的指令面板封装，支持创建、查询、增删指令与链接、保存、关联对象增删、刷新和删除。
- 新增 PanelStore / load_panels：以本地 panels/panels.json 为配置源把面板同步到平台，并用 panels/store.json 记录 scope:key 与 panel_id 的映射。
- 新增 GroupStore / load_group_store：本地群聊状态管理，把机器人加入过的群记录到 groups.json，并在启动时清理超期记录。
- Client 新增 group_store_path 和 group_store_retention_days 参数，用于自动管理 groups.json。
- Client 自动记录群事件：GROUP_ADD_ROBOT、GROUP_DEL_ROBOT、GROUP_AT_MESSAGE_CREATE、GROUP_MESSAGE_CREATE 会在回调触发前写入 groups.json。
- Client 在群记录缺少群名称等资料时，自动调用 get_group_info 补全群信息。
- 新增 docs/management.md，说明面板与群管理、本地配置同步。
- 新增 tests/test_panel.py 和 tests/test_group_store.py。
- post_group_file / post_c2c_file 的 url 参数改为可选，支持分片上传合并场景。
- 对齐平台文档 2026-09-03 新增的群成员管理接口：get_group_members（获取群成员列表，每页最多 30 条）、get_group_member（获取群成员信息）、batch_remove_group_members（群成员批量移除，单次最多 20 个）、get_group_member_blacklist（群黑名单查询）、update_group_member_blacklist（群黑名单操作，op 取 add / del）。
- types 新增 GroupMember、GroupMemberList、GroupBlacklistUser、GroupMemberBlacklist、GroupMuteRule、GroupMuteScheduleRule、GroupMuteRecurringRule、GroupMemberMuteState、GroupRestrictChatSetting 类型提示。
- 新增 tests/test_group_api.py：离线校验群成员管理与分享链接接口的路径、方法、参数与请求体。

### Changed

- upload_group_media 参数简化为只传 group_openid，upload_c2c_media 参数简化为只传 user_openid。
- get_panels 改为必传 scope，按场景查询指令面板列表。
- load_panels 只加载本地状态，不再自动同步平台；需要创建或更新平台面板时必须显式调用 sync_from_config。
- GroupStore.update_group_info 直接保存平台返回的完整群信息，不再额外生成重复的别名字段。
- groups.json 的时间字段统一使用 UTC+8 时区。
- docs/features.md 补充本地文件分片上传封装和面板高层用法，并修正指令面板示例的 target_type 与 items.type 取值，与 Panel 高层 API 保持一致。
- 对齐平台文档 2026-09-16 的字段修正：create_url_link 的请求字段由 url_link 改为 callback_data（最长 32 字符），响应结构为 {"data": {"url": ...}}；url_link 保留为已废弃的兼容别名。
- docs/features.md 新增 10.8-10.12 群成员管理与群黑名单用法，并重写第 13 节分享链接。
- docs/api-reference.md 第 10 节补充群成员管理接口，第 11 节更新 create_url_link 签名。

### Fixed

- 修复 get_panels 不传 scope 时查询结果不符合预期的问题，现在缺少 scope 会直接报错。
- 修复 groups.json 中群信息存在重复别名字段的问题。
- 修复 create_url_link 发送了平台不存在的 url_link 字段的问题，现在按文档发送 callback_data。
- 修复 pyproject.toml 版本号停留在 0.2.0、与 viseron_qqbotpy.__version__ 不一致的问题，两者统一为 0.3.0。

## [0.2.0] - 2026-08-30

### Added

- 新增 configure_logging，可配置 SDK 日志级别、控制台格式、文件路径、是否输出控制台/写入磁盘。
- 新增 SDK 默认日志配置：控制台使用彩色格式，并自动写入 logs/viseron_qqbotpy.log。
- 新增 load_env，用于读取 .env 文件。
- 新增 env.py 模块，并在主包导出 load_env。
- 新增 TokenManager 无缝刷新单元测试：窗口内刷新、刷新失败回退旧 token、并发只刷新一次。
- 新增 docs/core.md，说明 SDK 基础能力。
- 新增 docs/publish.md，说明构建、上架 PyPI 与安装方式。
- 新增 .gitignore 对 logs/、.pypirc、*.pem、*.key 等敏感或生成文件的忽略。
- 新增 CHANGELOG.md，建立版本记录。

### Changed

- 日志消息前缀统一为 [viseron_qqbotpy]。
- 默认日志文件从 logs/viseron-botpy.log 改为 logs/viseron_qqbotpy.log。
- 控制台日志格式调整为 [LEVEL] (filename:lineno)funcName 黄色，消息白色。
- README 快速开始示例改为使用 load_env 和 configure_logging。
- README 直接调用 API 示例改为完整可运行示例。
- docs/features.md 每个功能示例补充功能说明、参数来源、返回内容和注意事项。
- docs/events.md 事件表新增事件说明列。
- docs 目录结构新增 core.md 和 publish.md。
- HTTPClient.close 仅关闭自身创建的 session。
- GatewayShard 改为显式关闭 WebSocket session。

### Fixed

- 修复日程创建/修改接口 payload 字段名错误：reminder_id 改为 remind_type。
- 修复文档中群成员禁言示例：op 和 mute_expire_at 格式错误。
- 修复 README 中直接调用 API 示例 bot 未定义的问题。

### Removed

- 移除旧日志前缀 [viseron-botpy]。
- 移除 README 中旧版 logging.basicConfig 示例。

## [0.1.0] - 2026-08-29

### Added

- 新增现代 asyncio + aiohttp 架构的 QQ 机器人 Python SDK。
- 新增 Client 入口，支持 run、start、async with 三种启动方式。
- 新增 TokenManager，支持 access_token 自动获取、缓存与过期前 60 秒无缝刷新。
- 新增 HTTPClient，统一 Authorization 头、响应解析和错误归一化。
- 新增 BotAPI，覆盖频道、子频道、身份组、成员、消息、私信、群聊、单聊、表情表态、日程、论坛、音频、公告、接口权限、富媒体上传、入群审批、指令面板、自定义菜单等接口。
- 新增 WebSocket 网关，支持 Identify、Resume、Heartbeat、分片、断线重连。
- 新增 EventDispatcher 与事件 dataclass 模型，所有模型保留 raw 原始 payload。
- 新增 Intents 与 Permission 位掩码。
- 新增 Webhook Ed25519 签名验证工具。
- 新增 ext 扩展：命令装饰器、颜色转换、频道跳转、YAML 配置读取、APScheduler 调度器。
- 新增使用文档 docs/，包含快速开始、基础能力、事件、功能指南、API 参考、扩展、Webhook、构建发布。
- 新增 README.md、pyproject.toml、examples 和 tests。
- 新增 PyPI 构建配置，支持生成 wheel 与 sdist。

### Changed

- access_token 请求地址更新为 https://api.bot.qq.com/app/getAppAccessToken。
- Authorization 头格式统一为 QQBot {access_token}。
- 网关心跳间隔改为使用 Hello 事件下发的 heartbeat_interval。
- 事件分发统一按小写事件名映射到 on_xxx 回调。

### Fixed

- 修复 AppID / AppSecret 为 None、数字或空字符串时直接请求导致 appid invalid 的问题，现在入口会提前抛出 TypeError。
- 修复运行中按 Ctrl+C 抛出长串 KeyboardInterrupt 的问题，现在会打印退出信息。
- 修复外部调用 close 时 start 可能抛出 CancelledError 的问题。
- 修复 WebSocket 会话在关闭时可能未及时清理的问题。
- 修复 os.getenv 不会自动读取 .env 导致的 None 凭据问题，新增 load_env。
- 修复并校准事件表、Intents 位和 API 路径，使其对齐最新 API v2 文档。
