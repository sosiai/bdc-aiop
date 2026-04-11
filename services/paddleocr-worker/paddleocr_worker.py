#!/usr/bin/env python3
"""
PaddleOCR Worker - 独立的 OCR Worker 服务

消费 RabbitMQ 队列，执行 PaddleOCR 识别，返回真实 bbox 坐标

启动方式:
    python paddleocr_worker.py
"""
import asyncio
import json
import os
import sys
import tempfile
import signal
from datetime import datetime, timezone
from typing import Any

import aio_pika
import asyncpg
from aio_pika import Message
from minio import Minio
from paddleocr import PaddleOCR


class PaddleOCRWorker:
    """PaddleOCR Worker"""

    def __init__(self):
        self.connection = None
        self.channel = None
        self.db_pool = None
        self.ocr = None
        self.running = False

        # 配置
        self.rabbitmq_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
        self.pg_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/bdc_aiop")
        self.minio_endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
        self.minio_access = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
        self.minio_secret = os.getenv("MINIO_SECRET_KEY", "minioadmin")
        self.minio_bucket = os.getenv("MINIO_BUCKET", "archive")
        self.ocr_queue = os.getenv("OCR_QUEUE", "ocr.paddle")
        self.result_queue = os.getenv("OCR_RESULT_QUEUE", "ocr.result")

    async def init_ocr(self):
        """初始化 PaddleOCR"""
        print("初始化 PaddleOCR...")
        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang="ch",
            use_gpu=False,
            show_log=False,
        )
        print("PaddleOCR 初始化完成")

    async def connect_rabbitmq(self):
        """连接 RabbitMQ"""
        print("连接 RabbitMQ...")
        self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self.channel = await self.connection.channel()
        await self.channel.set_qos(prefetch_count=1)
        print("RabbitMQ 连接成功")

    async def connect_db(self):
        """连接数据库"""
        print("连接数据库...")
        self.db_pool = await asyncpg.create_pool(
            self.pg_url,
            min_size=1,
            max_size=5,
        )
        print("数据库连接成功")

    async def process_message(self, message: aio_pika.IncomingMessage):
        """处理 OCR 任务"""
        async with message.process():
            try:
                body = json.loads(message.body.decode())
                payload = body.get("payload", {})

                subtask_id = int(payload.get("subtask_id", 0))
                task_id = int(payload.get("task_id", 0))
                file_paths = payload.get("file_paths", [])
                user_prompt = payload.get("user_prompt", "")

                print(f"处理任务: subtask_id={subtask_id}, task_id={task_id}, 文件数={len(file_paths)}")

                # 执行 OCR
                all_results = []
                for file_path in file_paths:
                    try:
                        # 下载图片
                        minio_client = Minio(
                            self.minio_endpoint,
                            access_key=self.minio_access,
                            secret_key=self.minio_secret,
                        )
                        response = minio_client.get_object(self.minio_bucket, file_path)
                        image_data = response.read()
                        response.close()
                        response.release_conn()

                        # 保存临时文件
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as f:
                            f.write(image_data)
                            tmp_path = f.name

                        try:
                            # 执行 OCR
                            result = self.ocr.ocr(tmp_path, cls=True)
                            if result and result[0]:
                                for line in result[0]:
                                    bbox = line[0]
                                    text = line[1][0]
                                    confidence = line[1][1]
                                    xs = [p[0] for p in bbox]
                                    ys = [p[1] for p in bbox]
                                    x_min, x_max = min(xs), max(xs)
                                    y_min, y_max = min(ys), max(ys)
                                    all_results.append({
                                        "text": text,
                                        "confidence": float(confidence),
                                        "bbox": {
                                            "x": float(x_min),
                                            "y": float(y_min),
                                            "width": float(x_max - x_min),
                                            "height": float(y_max - y_min),
                                            "page": 1,
                                        }
                                    })
                        finally:
                            os.unlink(tmp_path)
                    except Exception as e:
                        print(f"处理图片失败 {file_path}: {e}")

                # 匹配字段
                fields = self._match_fields(all_results, user_prompt)

                ocr_result = {
                    "fields": fields,
                    "raw_json": {"fields": fields, "all_detections": all_results},
                    "bboxes": [r["bbox"] for r in all_results],
                }

                # 发布结果
                await self.publish_result(
                    subtask_id=subtask_id,
                    task_id=task_id,
                    status="SUCCESS",
                    result_json=ocr_result,
                )

                # 更新数据库
                await self.update_subtask_status(subtask_id, "SUCCESS")

                print(f"任务完成: subtask_id={subtask_id}, 识别字段数={len(fields)}")

            except Exception as e:
                print(f"处理失败: {e}")
                await self.publish_result(
                    subtask_id=subtask_id if 'subtask_id' in dir() else 0,
                    task_id=task_id if 'task_id' in dir() else 0,
                    status="FAILED",
                    error_message=str(e),
                )

    def _match_fields(self, detections: list[dict], user_prompt: str) -> list[dict]:
        """根据 user_prompt 匹配字段"""
        import re

        fields = []
        # 解析目标字段
        pattern = r'- (\S+)：(.+)'
        matches = re.findall(pattern, user_prompt)

        if not matches:
            # 没有目标字段，返回所有检测
            for det in detections:
                fields.append({
                    "field_name": f"text_{len(fields)}",
                    "field_value": det["text"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                })
            return fields

        for field_name, description in matches:
            best_match = None
            best_score = 0

            for det in detections:
                text = det["text"].lower()
                desc_lower = description.lower()
                score = sum(len(kw) for kw in desc_lower.split() if kw in text)

                if score > best_score:
                    best_score = score
                    best_match = det

            if best_match:
                fields.append({
                    "field_name": field_name,
                    "field_value": best_match["text"],
                    "confidence": best_match["confidence"],
                    "bbox": best_match["bbox"],
                })
            else:
                fields.append({
                    "field_name": field_name,
                    "field_value": "",
                    "confidence": 0.0,
                    "bbox": None,
                })

        return fields

    async def publish_result(self, subtask_id: int, task_id: int, status: str,
                            result_json: dict = None, error_message: str = None):
        """发布 OCR 结果"""
        queue = await self.channel.declare_queue(self.result_queue, durable=True)
        await queue.bind(self.channel.default_exchange, routing_key=self.result_queue)

        message_body = {
            "message_id": f"{subtask_id}_{datetime.now(timezone.utc).timestamp()}",
            "message_type": "RESULT",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": {
                "subtask_id": subtask_id,
                "task_id": task_id,
                "status": status,
                "ocr_result_json": result_json,
                "error_message": error_message,
            }
        }

        await self.channel.default_exchange.publish(
            Message(body=json.dumps(message_body, ensure_ascii=False).encode()),
            routing_key=self.result_queue,
        )

    async def update_subtask_status(self, subtask_id: int, status: str):
        """更新子任务状态"""
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                "UPDATE bdc_ocr_subtask SET status = $1, completed_at = NOW() WHERE id = $2",
                status, subtask_id
            )

    async def start(self):
        """启动 Worker"""
        print("=" * 50)
        print("PaddleOCR Worker 启动中...")
        print("=" * 50)

        await self.init_ocr()
        await self.connect_rabbitmq()
        await self.connect_db()

        queue = await self.channel.declare_queue(self.ocr_queue, durable=True)
        await queue.consume(self.process_message)

        self.running = True
        print("=" * 50)
        print(f"PaddleOCR Worker 运行中，消费队列: {self.ocr_queue}")
        print("=" * 50)

        while self.running:
            await asyncio.sleep(1)

    async def stop(self):
        """停止 Worker"""
        print("收到停止信号...")
        self.running = False
        if self.connection:
            await self.connection.close()
        if self.db_pool:
            await self.db_pool.close()
        print("Worker 已停止")


async def main():
    worker = PaddleOCRWorker()

    loop = asyncio.get_event_loop()

    def signal_handler():
        asyncio.create_task(worker.stop())

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, signal_handler)

    try:
        await worker.start()
    except Exception as e:
        print(f"Worker 异常: {e}")
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(main())
