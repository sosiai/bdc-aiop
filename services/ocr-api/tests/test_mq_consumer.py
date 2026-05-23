import json
from unittest.mock import AsyncMock

import pytest

from app.core.mq_consumer import ResultConsumer


class _Msg:
    def __init__(self, body: bytes):
        self.body = body
        self.ack = AsyncMock()
        self.reject = AsyncMock()


@pytest.mark.asyncio
async def test_process_message_invalid_json_reject():
    consumer = ResultConsumer()
    msg = _Msg(b"{bad json")
    await consumer._process_message(msg)
    msg.reject.assert_awaited_once_with(requeue=False)
    msg.ack.assert_not_called()


@pytest.mark.asyncio
async def test_process_message_missing_required_fields_ack(monkeypatch):
    consumer = ResultConsumer()
    msg = _Msg(json.dumps({"payload": {"task_id": 1}}).encode())
    monkeypatch.setattr(consumer, "_handle_result", AsyncMock())
    await consumer._process_message(msg)
    msg.ack.assert_awaited_once()
    consumer._handle_result.assert_not_called()


@pytest.mark.asyncio
async def test_process_message_success_calls_handle_and_ack(monkeypatch):
    consumer = ResultConsumer()
    payload = {
        "payload": {
            "subtask_id": "12",
            "task_id": "34",
            "status": "SUCCESS",
            "ocr_result_json": {"a": 1},
            "processing_time_ms": 100,
            "error_message": None,
        }
    }
    msg = _Msg(json.dumps(payload).encode())
    handle = AsyncMock()
    monkeypatch.setattr(consumer, "_handle_result", handle)
    await consumer._process_message(msg)
    msg.ack.assert_awaited_once()
    handle.assert_awaited_once_with(
        subtask_id=12,
        task_id=34,
        status="SUCCESS",
        ocr_result_json={"a": 1},
        processing_time_ms=100,
        error_message=None,
    )


@pytest.mark.asyncio
async def test_process_message_handle_error_requeue(monkeypatch):
    consumer = ResultConsumer()
    payload = {
        "payload": {
            "subtask_id": "12",
            "task_id": "34",
            "status": "FAILED",
        }
    }
    msg = _Msg(json.dumps(payload).encode())
    monkeypatch.setattr(consumer, "_handle_result", AsyncMock(side_effect=RuntimeError("boom")))
    await consumer._process_message(msg)
    msg.reject.assert_awaited_once_with(requeue=True)
    msg.ack.assert_not_called()
