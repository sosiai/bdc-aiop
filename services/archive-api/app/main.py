"""
Archive API 主应用
负责档案上传、预处理、发布 MQ 任务
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings
from app.core.database import init_db
from app.core.mq_producer import mq_producer
from app.core.stats_consumer import start_stats_consumer, stop_stats_consumer


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    init_db()
    await mq_producer.connect()

    # 按配置启动统计消息消费者（实时更新批次统计）
    stats_task = None
    if settings.ENABLE_STATS_CONSUMER:
        stats_task = asyncio.create_task(start_stats_consumer())

    yield

    # 关闭时
    if stats_task is not None:
        await stop_stats_consumer()
        stats_task.cancel()
        try:
            await stats_task
        except asyncio.CancelledError:
            pass

    await mq_producer.close()


app = FastAPI(
    title=settings.PROJECT_NAME or "Archive API",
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
    return {"status": "healthy", "service": "archive-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8002, reload=True)
