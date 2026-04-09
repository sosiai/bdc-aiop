FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 先安装共享包
COPY packages/shared /app/packages/shared
RUN pip install /app/packages/shared

# 安装 worker 依赖
RUN pip install \
    aio-pika>=9.0 \
    aiohttp>=3.9.0 \
    httpx>=0.25.0 \
    asyncpg>=0.29.0 \
    minio>=7.0.0 \
    pydantic>=2.0 \
    pydantic-settings>=2.0 \
    pillow>=10.0 \
    pdf2image>=1.17.0 \
    "paddlepaddle<3.0.0" \
    "paddleocr<2.9.0"

# 复制代码
COPY services/ocr-worker/worker /app/worker

# 设置 Python 路径
ENV PYTHONPATH=/app

# 入口命令
CMD ["python", "-c", "import asyncio; from worker import main; asyncio.run(main())"]