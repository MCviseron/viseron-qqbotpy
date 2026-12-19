"""Offline tests for the 2026-12-11 / 2026-12-18 platform changes.

Covered:
- GET /v2/groups/{group_openid}/announces (get_group_announces)
- post_c2c_message suggest_prompt
- 4 new gateway events parsed into dataclasses
"""

from __future__ import annotations

import pytest

from viseron_qqbotpy import (
    GroupBotPermissionChangeEvent,
    GroupBotProactiveMsgChangeEvent,
    GroupBotRecvScopeChangeEvent,
    GroupMemberRoleChangeEvent,
)
from viseron_qqbotpy.api import BotAPI
from viseron_qqbotpy.dispatcher import EventDispatcher


class RecordingHTTP:
    def __init__(self) -> None:
        self.calls = []

    async def request(self, route, **kwargs):
        self.calls.append(
            {
                "method": route.method,
                "path": route.path,
                "path_params": dict(route.path_params),
                "url": route.url("https://api.bot.qq.com"),
                "kwargs": kwargs,
            }
        )
        return {}

    @property
    def last(self):
        assert self.calls, "no request was made"
        return self.calls[-1]


GROUP = "B2C3D4E5F6A1B2C3D4E5F6A1B2C3D4E5"


@pytest.mark.asyncio
async def test_get_group_announces_first_page():
    http = RecordingHTTP()
    api = BotAPI(http)

    await api.get_group_announces(GROUP)

    call = http.last
    assert call["method"] == "GET"
    assert call["path"] == "/v2/groups/{group_openid}/announces"
    assert call["url"] == f"https://api.bot.qq.com/v2/groups/{GROUP}/announces"
    assert call["path_params"] == {"group_openid": GROUP}
    assert call["kwargs"].get("params") is None


@pytest.mark.asyncio
async def test_get_group_announces_with_cursor_and_limit():
    http = RecordingHTTP()
    api = BotAPI(http)

    await api.get_group_announces(GROUP, cursor="CUR1", limit=50)

    params = http.last["kwargs"]["params"]
    assert params == {"cursor": "CUR1", "limit": 50}


@pytest.mark.asyncio
async def test_post_c2c_message_with_suggest_prompt():
    http = RecordingHTTP()
    api = BotAPI(http)
    prompt = [{"text": "今天适合做点什么？"}, {"text": "讲个冷笑话"}]

    await api.post_c2c_message(openid="U1", content="hi", suggest_prompt=prompt)

    body = http.last["kwargs"]["json"]
    assert http.last["path"] == "/v2/users/{openid}/messages"
    assert body["suggest_prompt"] == prompt


@pytest.mark.asyncio
async def test_post_c2c_message_without_suggest_prompt_omits_field():
    http = RecordingHTTP()
    api = BotAPI(http)

    await api.post_c2c_message(openid="U1", content="hi")

    assert "suggest_prompt" not in http.last["kwargs"]["json"]


def _dispatcher():
    seen = []
    d = EventDispatcher(lambda name, *args, **kwargs: seen.append((name, args)), api=None)
    return d, seen


def test_group_bot_proactive_msg_change_event():
    d, seen = _dispatcher()
    d.parsers["group_bot_proactive_msg_change"](
        {
            "id": "e1",
            "d": {
                "timestamp": 1796119332,
                "group_openid": GROUP,
                "bot_openid": "BOT",
                "op_member_openid": "OP",
                "allow_proactive_msg": False,
                "previous_allow_proactive_msg": True,
            },
        }
    )
    name, args = seen[-1]
    ev = args[0]
    assert name == "group_bot_proactive_msg_change"
    assert isinstance(ev, GroupBotProactiveMsgChangeEvent)
    assert ev.allow_proactive_msg is False
    assert ev.previous_allow_proactive_msg is True
    assert ev.bot_openid == "BOT"
    assert ev.op_member_openid == "OP"


def test_group_bot_recv_scope_change_event():
    d, seen = _dispatcher()
    d.parsers["group_bot_recv_scope_change"](
        {
            "d": {
                "timestamp": 1,
                "group_openid": GROUP,
                "bot_openid": "BOT",
                "op_member_openid": "OP",
                "recv_msg_setting": "all",
                "previous_recv_msg_setting": "only_mention",
            }
        }
    )
    name, args = seen[-1]
    ev = args[0]
    assert name == "group_bot_recv_scope_change"
    assert isinstance(ev, GroupBotRecvScopeChangeEvent)
    assert ev.recv_msg_setting == "all"
    assert ev.previous_recv_msg_setting == "only_mention"


def test_group_member_role_change_event():
    d, seen = _dispatcher()
    d.parsers["group_member_role_change"](
        {
            "d": {
                "timestamp": 1,
                "group_openid": GROUP,
                "member_openid": "M1",
                "op_member_openid": "OP",
                "member_role": "admin",
                "previous_member_role": "member",
                "admin_permissions": [
                    {"permission": "remove_member", "group_authorized": True},
                    {"permission": "at_all_members", "group_authorized": False},
                ],
            }
        }
    )
    name, args = seen[-1]
    ev = args[0]
    assert name == "group_member_role_change"
    assert isinstance(ev, GroupMemberRoleChangeEvent)
    assert ev.member_role == "admin"
    assert ev.previous_member_role == "member"
    assert len(ev.admin_permissions) == 2
    assert ev.admin_permissions[0]["permission"] == "remove_member"


def test_group_bot_permission_change_event():
    d, seen = _dispatcher()
    d.parsers["group_bot_permission_change"](
        {
            "d": {
                "timestamp": 1,
                "group_openid": GROUP,
                "bot_openid": "BOT",
                "op_member_openid": "OP",
                "changes": [{"permission": "recall_others_message", "enabled": True}],
            }
        }
    )
    name, args = seen[-1]
    ev = args[0]
    assert name == "group_bot_permission_change"
    assert isinstance(ev, GroupBotPermissionChangeEvent)
    assert ev.changes == [{"permission": "recall_others_message", "enabled": True}]
    assert ev.bot_openid == "BOT"


def test_new_event_models_exported_from_package():
    import viseron_qqbotpy

    for name in (
        "GroupBotProactiveMsgChangeEvent",
        "GroupBotRecvScopeChangeEvent",
        "GroupMemberRoleChangeEvent",
        "GroupBotPermissionChangeEvent",
    ):
        assert hasattr(viseron_qqbotpy, name)
        assert name in viseron_qqbotpy.__all__

    from viseron_qqbotpy.types import GroupAnnouncement, SuggestPrompt

    assert GroupAnnouncement is not None
    assert SuggestPrompt is not None
