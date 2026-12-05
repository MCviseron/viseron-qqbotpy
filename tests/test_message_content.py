"""Offline tests for message_type / ark_data / msg_elements on inbound events.

Source: 消息类型 overview page + the GROUP_MESSAGE_CREATE / C2C_MESSAGE_CREATE
event pages.  message_type tells the payload apart:
  0 text, 3 structured card (ark_data), 101 parallel, 102 chat record,
  103 quoted message (msg_elements).
"""

from __future__ import annotations

from viseron_qqbotpy.models import C2CMessage, GroupMessage


def test_group_message_text_type():
    msg = GroupMessage.from_payload(None, "e", {"id": "M", "message_type": 0, "content": "hi"})
    assert msg.message_type == 0
    assert msg.ark_data is None
    assert msg.msg_elements == []


def test_group_message_ark_card():
    msg = GroupMessage.from_payload(
        None,
        "e",
        {"id": "M", "message_type": 3, "ark_data": {"type": "ark", "kv": [{"key": "a"}]}},
    )
    assert msg.message_type == 3
    assert msg.ark_data["type"] == "ark"


def test_group_message_quoted():
    msg = GroupMessage.from_payload(
        None,
        "e",
        {
            "id": "M",
            "message_type": 103,
            "msg_elements": [{"content_type": "text", "content": "被引用的原文"}],
            "message_scene": {"source": "default", "ext": ["ref_msg_idx=REFIDX_x"]},
        },
    )
    assert msg.message_type == 103
    assert msg.msg_elements[0]["content"] == "被引用的原文"
    assert msg.message_scene["ext"] == ["ref_msg_idx=REFIDX_x"]


def test_c2c_message_types():
    text = C2CMessage.from_payload(None, "e", {"id": "C", "message_type": 0, "content": "hi"})
    assert text.message_type == 0

    card = C2CMessage.from_payload(None, "e", {"id": "C", "message_type": 3, "ark_data": {"k": "v"}})
    assert card.ark_data == {"k": "v"}

    quoted = C2CMessage.from_payload(
        None, "e", {"id": "C", "message_type": 103, "msg_elements": [{"content_type": "text"}]}
    )
    assert quoted.msg_elements == [{"content_type": "text"}]


def test_missing_fields_default_safely():
    msg = GroupMessage.from_payload(None, None, {})
    assert msg.message_type is None
    assert msg.msg_elements == []
    assert msg.message_scene is None
