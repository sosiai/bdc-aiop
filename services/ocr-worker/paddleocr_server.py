#!/usr/bin/env python3
"""
PaddleOCR HTTP Server

启动方式:
    python paddleocr_server.py --port 8860

API 端点:
    POST /ocr - 接收图片文件，返回 OCR 结果（包含 bbox）
    POST /ocr/url - 接收图片 URL，返回 OCR 结果
"""
import argparse
import json
import base64
import tempfile
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from paddleocr import PaddleOCR

app = FastAPI(title="PaddleOCR Server")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局 OCR 实例
ocr: Optional[PaddleOCR] = None


def init_ocr():
    """初始化 PaddleOCR"""
    global ocr
    if ocr is None:
        ocr = PaddleOCR(
            use_angle_cls=True,
            lang="ch",
            use_gpu=False,
            show_log=False,
        )
        print("PaddleOCR 初始化完成")


@app.on_event("startup")
async def startup():
    init_ocr()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ocr")
async def ocr_file(file: UploadFile = File(...)):
    """
    接收图片文件，返回 OCR 结果

    返回格式:
    {
        "success": true,
        "results": [
            {
                "text": "识别的文本",
                "confidence": 0.95,
                "bbox": {
                    "x": 100,
                    "y": 50,
                    "width": 200,
                    "height": 30,
                    "page": 1
                }
            }
        ]
    }
    """
    if ocr is None:
        raise HTTPException(status_code=500, detail="OCR 未初始化")

    try:
        # 读取图片内容
        content = await file.read()

        # 保存到临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as f:
            f.write(content)
            tmp_path = f.name

        try:
            # 执行 OCR
            result = ocr.ocr(tmp_path, cls=True)

            # 解析结果
            results = []
            if result and result[0]:
                for line in result[0]:
                    bbox = line[0]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                    text = line[1][0]  # 识别的文本
                    confidence = line[1][1]  # 置信度

                    # 计算 bbox 的宽高
                    xs = [p[0] for p in bbox]
                    ys = [p[1] for p in bbox]
                    x_min, x_max = min(xs), max(xs)
                    y_min, y_max = min(ys), max(ys)

                    results.append({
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

            return JSONResponse({
                "success": True,
                "results": results,
            })
        finally:
            os.unlink(tmp_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ocr/url")
async def ocr_url(url: str = Form(...)):
    """
    接收图片 URL，返回 OCR 结果
    """
    if ocr is None:
        raise HTTPException(status_code=500, detail="OCR 未初始化")

    try:
        import httpx

        # 下载图片
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30)
            content = response.content

        # 保存到临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as f:
            f.write(content)
            tmp_path = f.name

        try:
            # 执行 OCR
            result = ocr.ocr(tmp_path, cls=True)

            # 解析结果
            results = []
            if result and result[0]:
                for line in result[0]:
                    bbox = line[0]
                    text = line[1][0]
                    confidence = line[1][1]

                    xs = [p[0] for p in bbox]
                    ys = [p[1] for p in bbox]
                    x_min, x_max = min(xs), max(xs)
                    y_min, y_max = min(ys), max(ys)

                    results.append({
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

            return JSONResponse({
                "success": True,
                "results": results,
            })
        finally:
            os.unlink(tmp_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PaddleOCR HTTP Server")
    parser.add_argument("--port", type=int, default=8860, help="服务端口")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="服务地址")
    args = parser.parse_args()

    print(f"启动 PaddleOCR Server: {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)