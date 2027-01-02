# viseron-qqbotpy

一个基于 **asyncio + aiohttp** 的 QQ 机器人 Python SDK，针对
[QQ 机器人开放平台 API v2](https://bot.q.qq.com/wiki/develop/api-v2/) 重新设计。

它参考了旧版 qq-botpy 的 API 形状，但内部实现是重写的：共享 HTTP 会话、
无中断的 access_token 刷新、由 Hello 事件驱动的心跳、更清晰的错误与事件模型。

## 特性

- 使用 appid + secret 获取 access token，并支持 **过期前 60 秒无缝刷新**
- WebSocket 网关：Identify / Resume / Heartbeat / 分片 / 断线重连
- 覆盖频道、群聊、单聊、身份组、成员、消息、表情、日程、论坛、音频、公告、
  接口权限、富媒体上传、入群审批、指令面板、自定义菜单等 API
  （频道日程接口已于 2026-12-23 下线，SDK 保留方法仅为兼容）
- 本地文件分片上传一键封装：upload_group_media / upload_c2c_media
- 本地群聊状态管理：GroupStore 自动把机器人加入过的群记录到 groups.json
- 群成员管理：群成员列表/详情、批量移除、群黑名单查询与操作（平台 2026-09-03 新增，内邀能力）
- Markdown 素材管理：图片上传到平台并获取 qqbot-media:// 引用，一条 upload_markdown_image 搞定（平台 2026-10-21 新增）
- 图文卡片消息（msg_type=8）与群聊 @全部成员常量 AT_EVERYONE（平台 2026-10-26 / 10-28 新增）
- 文本标记工具：at_user()（@用户）、cmd_enter() / cmd_input()（子频道指令按钮），自动 urlencode
- 用户信息与接收侧字段：get_user_info()（平台 2026-11-16 新增）、User.member_nickname、
  事件模型的 message_type / ark_data / msg_elements / union_group_openid
- 群消息撤回错误码常量 RECALL_ALREADY_GONE（平台 2026-11-27 区分「已撤回」两种场景）
- 群公告与群状态：get_group_announces()（平台 2026-12-11 新增）、owner_openid / owner_union_openid、
  bot_state.admin_permissions；4 个新群事件（机器人主动消息开关 / 接收范围 / 成员角色 / 管理员权限变更）
- 单聊自动建议：post_c2c_message(..., suggest_prompt=[...])（平台 2026-12-18 新增，最多 3 条）
- 指令面板管理：Panel / PanelStore 用 panels/panels.json 配置并同步到平台
- 事件模型为 dataclass，同时保留完整原始 payload（raw 字段）
- 可选 Webhook Ed25519 签名验证

## 使用文档

完整使用文档见 docs/ 目录（文件名带序号，按名字排序即阅读顺序）：

- docs/01-快速开始.md：安装、快速开始、Intents、直接调用 API
- docs/02-基础能力.md：SDK 基础能力，如 Client、TokenManager、BotAPI、日志、异常等
- docs/03-事件监听.md：事件监听、事件表、事件对象字段
- docs/04-功能指南.md：常见功能实现示例（含目录，15 个场景）
- docs/05-API参考.md：API 方法参考
- docs/06-扩展工具.md：命令装饰器、颜色转换等扩展
- docs/07-面板与群管理.md：面板与群管理、本地配置同步
- docs/08-Webhook签名.md：Webhook 签名验证
- docs/09-构建与发布.md：构建、上架 PyPI、安装与下载方式
- docs/10-自动化任务.md：QQ 文档同步自动化任务与版本规则

## 安装

从 PyPI 安装（推荐）：

    pip install viseron-qqbotpy

需要扩展工具（YAML 配置 / APScheduler）或 Webhook 签名时：

    pip install "viseron-qqbotpy[ext]"
    pip install "viseron-qqbotpy[webhook]"

指定版本（当前为 0.5.2，以 PyPI 页面为准）：

    pip install "viseron-qqbotpy==0.5.2"

从源码安装（要改代码 / 跟着 main 走时）：

    git clone https://github.com/MCviseron/viseron-qqbotpy.git
    cd viseron-qqbotpy
    pip install -e ".[dev]"

国内镜像同步可能有延迟，装不到最新版时临时用官方源：

    pip install -i https://pypi.org/simple/ viseron-qqbotpy

## 快速开始

    import os
    from pathlib import Path

    from viseron_qqbotpy import Client, Intents, Message, configure_logging, load_env

    # 读取项目根目录的 .env
    load_env(Path(__file__).resolve().parents[1] / ".env")

    # 使用 SDK 默认日志格式，并写入 logs/viseron_qqbotpy.log
    configure_logging()

    APPID = os.getenv("APPID", "")
    APPSECRET = os.getenv("APPSECRET", "")


    class MyBot(Client):
        async def on_ready(self):
            print("机器人已上线")

        async def on_at_message_create(self, message: Message):
            await message.reply(content=f"收到: {message.content}")


    if __name__ == "__main__":
        bot = MyBot(intents=Intents.default())
        bot.run(appid=APPID, secret=APPSECRET)

更多事件与用法见 examples/ 和 docs/。

## 事件订阅

创建客户端时传入 Intents：

    intents = Intents.default()          # 公域事件
    intents = Intents.all()              # 全部事件（需私域权限）
    intents = Intents(guilds=True, public_guild_messages=True)

网关事件名会映射为 on_<event_type小写>，例如：

- AT_MESSAGE_CREATE -> on_at_message_create
- GROUP_AT_MESSAGE_CREATE -> on_group_at_message_create
- C2C_MESSAGE_CREATE -> on_c2c_message_create
- INTERACTION_CREATE -> on_interaction_create
- GROUP_MEMBER_ADD -> on_group_member_add
- READY / RESUMED -> on_ready / on_resumed（无参数）

## 本地面板与群聊状态

SDK 可以把群聊状态和指令面板配置保存在本地：

- groups.json：机器人加入过的群，由 Client 自动维护，无需手动调用。
- panels/panels.json：你自己维护的面板配置；panels/store.json 由 SDK 记录 panel_id 映射。

    from viseron_qqbotpy import Client, Intents, load_panels


    class MyBot(Client):
        async def on_ready(self):
            # 把 panels/panels.json 同步到平台
            store = await load_panels(self.api, root_dir="panels")
            await store.sync_from_config()


    if __name__ == "__main__":
        bot = MyBot(
            intents=Intents.default(),
            group_store_path="data/groups.json",
            group_store_retention_days=30,
        )
        bot.run(appid=APPID, secret=APPSECRET)

详细说明见 docs/07-面板与群管理.md。

## 直接调用 API

在 Client 子类中，可以直接使用 self.api：

    class MyBot(Client):
        async def on_ready(self):
            guilds = await self.api.me_guilds()
            print(guilds)

如果只需要 HTTP API，不连接 WebSocket：

    import asyncio

    from viseron_qqbotpy import BotAPI, HTTPClient, TokenManager


    async def main():
        token = TokenManager("你的 AppID", "你的 AppSecret")
        http = HTTPClient(token)
        api = BotAPI(http)

        me = await api.me()
        print(me)

        await http.close()
        await token.close()


    asyncio.run(main())

## Access Token 刷新机制

- 平台 access token 默认 7200 秒有效。
- 在 token 剩余有效期进入最后 60 秒时，SDK 会透明地获取新 token 并切换；
  此时新旧 token 都有效，因此不会中断正在执行的请求。
- 如果刷新失败但旧 token 尚未过期，SDK 会继续使用旧 token，并在下一次调用时重试。
- 可通过 TokenManager 单独使用该能力。

## Webhook 签名验证

    from viseron_qqbotpy.webhook import verify_signature, sign_validation

    ok = verify_signature(
        secret="AppSecret",
        timestamp=request.headers["X-Signature-Timestamp"],
        body=request.body.decode(),
        signature_hex=request.headers["X-Signature-Ed25519"],
    )

## 项目结构

    src/viseron_qqbotpy/
      client.py       # Client 入口
      api.py          # OpenAPI 封装
      gateway.py      # WebSocket 网关/分片/重连
      token.py        # access token 无缝刷新
      http.py         # HTTP 客户端
      env.py          # .env 文件加载
      logging.py      # 默认日志与 configure_logging
      dispatcher.py   # 事件解析与分发
      models.py       # 事件 dataclass
      types.py        # payload 类型提示
      flags.py        # Intents / Permission
      errors.py       # 异常体系
      panel.py        # 指令面板：Panel / PanelStore
      group_store.py  # 本地群聊状态：GroupStore
      webhook.py      # 可选 Webhook 签名
      ext/            # 命令、颜色、频道跳转等扩展

## License

MIT
