"""Test full flow: MinIO read + async Ollama, exactly like worker."""
import asyncio
import base64
import json
import sys
import httpx
from minio import Minio

MINIO_ENDPOINT = "localhost:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"
MINIO_BUCKET = "archive"

async def test_full_flow():
    minio_client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )

    # File paths for archive 256 (djsqs) from earlier test
    file_paths = [
        "archives/256/d0b9ffe4d14b41b7a0d7976d0b0adb09.jpeg",
        "archives/256/ff607d4be28a4cb8a298b8ac5b0f5403.jpeg",
        "archives/256/29f5a09cb32a4212ab7c7a3e022c9e20.jpeg",
        "archives/256/82b52e8fb1c24a51ad44b1f211b2ac41.jpeg",
        "archives/256/7701840f2e9f4b21a9d8f0c3e5a7b9d2.jpeg",  # guess
        "archives/256/abcdef0123456789abcdef0123456789.jpeg",  # guess
    ]

    # Actually, let's just get the real file paths from the archive API
    import urllib.request
    resp = urllib.request.urlopen("http://localhost:8002/api/v1/dg/archive/256/files")
    data = json.loads(resp.read())
    real_paths = [item["file_path"] for item in data.get("items", [])]
    print(f"Got {len(real_paths)} file paths from archive API")

    images = []
    for path in real_paths:
        try:
            response = minio_client.get_object(MINIO_BUCKET, path)
            image_data = response.read()
            response.close()
            response.release_conn()
            img_b64 = base64.b64encode(image_data).decode()
            images.append(img_b64)
            print(f"  Read {path}: {len(image_data)} bytes -> {len(img_b64)} chars b64")
        except Exception as e:
            print(f"  FAILED reading {path}: {e}")
            sys.exit(1)

    total = sum(len(img) for img in images)
    print(f"Total: {total} chars ({total/1024/1024:.1f} MB)")

    payload = {
        "model": "qwen2.5vl:7b",
        "messages": [
            {"role": "system", "content": "You are an OCR expert."},
            {"role": "user", "content": "Extract text fields from these document images.", "images": images},
        ],
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 200},
        "keep_alive": "30m",
    }

    try:
        async with httpx.AsyncClient(timeout=300) as client:
            print("Sending to Ollama...")
            response = await client.post("http://localhost:11434/api/chat", json=payload)
            response.raise_for_status()
            result = response.json()
            content = result.get("message", {}).get("content", "")[:300]
            print(f'SUCCESS: {content}')
    except Exception as e:
        print(f'FAILED: {type(e).__name__}: {e}')
        sys.exit(1)

asyncio.run(test_full_flow())
