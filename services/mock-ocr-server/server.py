"""
Mock OCR Server

模拟 Ollama 的 /api/chat 接口，用于测试 OCR Worker
"""
import asyncio
import json
import logging
import random
import time
from datetime import datetime
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Mock OCR Server")


@app.post("/api/chat")
async def ocr_chat(request: Request) -> JSONResponse:
    """
    模拟 Ollama 的 OCR 接口

    接收图片和提示词，返回模拟的 OCR 结果
    """
    body = await request.json()
    model = body.get("model", "qwen2-vl")
    messages = body.get("messages", [])

    logger.info(f"收到 OCR 请求: model={model}")

    # 模拟处理延迟
    await asyncio.sleep(random.uniform(0.5, 2.0))

    # 提取 system 和 user prompt
    system_prompt = ""
    user_prompt = ""
    for msg in messages:
        role = msg.get("role", "")
        content = msg.get("content", "")
        if role == "system":
            system_prompt = content
        elif role == "user":
            user_prompt = content

    # 生成模拟 OCR 结果
    ocr_result = _generate_mock_result(system_prompt, user_prompt)

    return JSONResponse(content={
        "model": model,
        "message": {
            "role": "assistant",
            "content": json.dumps(ocr_result, ensure_ascii=False)
        },
        "done": True,
        "total_duration": int(time.time() * 1e9),
    })


def _generate_mock_result(system_prompt: str, user_prompt: str) -> dict[str, Any]:
    """根据提示词生成模拟 OCR 结果"""
    # 判断档案类型
    if "合同" in system_prompt or "合同" in user_prompt:
        return _generate_contract_result()
    elif "登记" in system_prompt or "登记" in user_prompt:
        return _generate_registration_result()
    elif "身份证" in system_prompt or "身份证" in user_prompt:
        return _generate_id_card_result()
    else:
        return _generate_default_result()


def _generate_contract_result() -> dict[str, Any]:
    """生成买卖合同模拟结果"""
    return {
        "fields": [
            {
                "field_name": "合同编号",
                "field_value": f"HTR{random.randint(100000, 999999)}",
                "field_bbox": {"x": 100, "y": 50, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "contract_no"
            },
            {
                "field_name": "合同日期",
                "field_value": f"{datetime.now().year}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                "field_bbox": {"x": 100, "y": 90, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "contract_date"
            },
            {
                "field_name": "交易价格",
                "field_value": f"{random.randint(50, 500)}.{random.randint(0, 99):02d}",
                "field_bbox": {"x": 100, "y": 130, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.80, 0.95), 4),
                "source_field_id": "transaction_price"
            },
            {
                "field_name": "买方姓名",
                "field_value": f"张{random.choice(['伟', '敏', '强', '丽', '军'])}",
                "field_bbox": {"x": 100, "y": 170, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "buyer_name"
            },
            {
                "field_name": "卖方姓名",
                "field_value": f"李{random.choice(['伟', '敏', '强', '丽', '军'])}",
                "field_bbox": {"x": 100, "y": 210, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "seller_name"
            },
        ],
        "bboxes": [
            {"field": "合同编号", "x": 100, "y": 50, "width": 200, "height": 30},
            {"field": "合同日期", "x": 100, "y": 90, "width": 200, "height": 30},
            {"field": "交易价格", "x": 100, "y": 130, "width": 200, "height": 30},
            {"field": "买方姓名", "x": 100, "y": 170, "width": 200, "height": 30},
            {"field": "卖方姓名", "x": 100, "y": 210, "width": 200, "height": 30},
        ],
        "raw_json": {
            "success": True,
            "message": "OCR识别成功"
        }
    }


def _generate_registration_result() -> dict[str, Any]:
    """生成登记申请模拟结果"""
    return {
        "fields": [
            {
                "field_name": "登记时间",
                "field_value": f"{datetime.now().year}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                "field_bbox": {"x": 100, "y": 50, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "registration_date"
            },
            {
                "field_name": "登记类型",
                "field_value": random.choice(["首次登记", "转移登记", "变更登记"]),
                "field_bbox": {"x": 100, "y": 90, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.80, 0.95), 4),
                "source_field_id": "registration_type"
            },
            {
                "field_name": "不动产单元号",
                "field_value": f"{random.randint(100000, 999999)}{random.randint(100000, 999999)}{random.randint(1000, 9999)}",
                "field_bbox": {"x": 100, "y": 130, "width": 300, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "property_unit_no"
            },
        ],
        "bboxes": [],
        "raw_json": {"success": True}
    }


def _generate_id_card_result() -> dict[str, Any]:
    """生成身份证模拟结果"""
    return {
        "fields": [
            {
                "field_name": "姓名",
                "field_value": f"张{random.choice(['伟', '敏', '强', '丽', '军'])}",
                "field_bbox": {"x": 100, "y": 50, "width": 100, "height": 30},
                "confidence": round(random.uniform(0.90, 0.99), 4),
                "source_field_id": "name"
            },
            {
                "field_name": "身份证号",
                "field_value": f"{random.randint(110000, 659000)}{datetime.now().year}{random.randint(100, 999)}{random.randint(1000, 9999)}{random.randint(100, 999)}X",
                "field_bbox": {"x": 100, "y": 90, "width": 300, "height": 30},
                "confidence": round(random.uniform(0.85, 0.99), 4),
                "source_field_id": "id_card_no"
            },
        ],
        "bboxes": [],
        "raw_json": {"success": True}
    }


def _generate_default_result() -> dict[str, Any]:
    """生成默认模拟结果"""
    return {
        "fields": [
            {
                "field_name": "field_1",
                "field_value": f"value_{random.randint(1000, 9999)}",
                "field_bbox": {"x": 100, "y": 50, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.80, 0.95), 4),
                "source_field_id": "field_1"
            },
            {
                "field_name": "field_2",
                "field_value": f"value_{random.randint(1000, 9999)}",
                "field_bbox": {"x": 100, "y": 90, "width": 200, "height": 30},
                "confidence": round(random.uniform(0.80, 0.95), 4),
                "source_field_id": "field_2"
            },
        ],
        "bboxes": [],
        "raw_json": {"success": True}
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """健康检查"""
    return {"status": "healthy", "service": "mock-ocr-server"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=11435, log_level="info")
