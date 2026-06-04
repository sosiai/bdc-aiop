"""
OCR API 主应用
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings
from app.core.db import init_db
from app.core.mq import mq_producer
from app.core.mq_consumer import (
    start_result_consumer,
    stop_result_consumer,
    start_topic_result_consumer,
    stop_topic_result_consumer,
)
from app.core.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    await init_db()
    await mq_producer.connect()

    # 启动标准 Result 消费者
    consumer_task = asyncio.create_task(start_result_consumer())

    # 按配置启动 topic exchange 消费者（兼容 bdc_ocr_v1.7 外部 OCR Flow 结果）
    topic_task = None
    if settings.ENABLE_TOPIC_EXCHANGE_CONSUMER:
        topic_task = asyncio.create_task(start_topic_result_consumer())

    # 按配置启动定时调度（lookup、ori_fill、stale_check）
    if settings.ENABLE_SCHEDULER:
        start_scheduler()

    yield

    # 关闭时
    if settings.ENABLE_SCHEDULER:
        stop_scheduler()

    await stop_result_consumer()
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass

    if topic_task is not None:
        await stop_topic_result_consumer()
        topic_task.cancel()
        try:
            await topic_task
        except asyncio.CancelledError:
            pass

    await mq_producer.disconnect()


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# CORS 配置
if settings.all_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.all_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# 包含 API 路由
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "ocr-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)
