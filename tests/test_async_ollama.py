"""Test async httpx Ollama call exactly like worker does, with 6 images."""
import asyncio
import base64
import json
import os
import sys
import httpx

async def test_ollama_async():
    img_dir = '/Users/chris/Downloads/档案文件'
    djsqs_files = [
        '不动产登记申请书-1.jpeg',
        '不动产登记申请书-2.jpeg',
        '不动产登记申请书-3.jpeg',
        '不动产登记申请书-4.jpeg',
        '不动产登记申请书-5.jpeg',
        '不动产登记申请书-6.jpeg',
    ]

    images = []
    for f in djsqs_files:
        path = os.path.join(img_dir, f)
        with open(path, 'rb') as fh:
            images.append(base64.b64encode(fh.read()).decode())
        print(f'  {f}: {len(images[-1])} chars')

    total = sum(len(img) for img in images)
    print(f'Total: {total} chars ({total/1024/1024:.1f} MB)')

    payload = {
        "model": "qwen2.5vl:7b",
        "messages": [
            {"role": "system", "content": "You are an OCR expert."},
            {"role": "user", "content": "Extract text fields.", "images": images},
        ],
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 200},
        "keep_alive": "30m",
    }

    try:
        async with httpx.AsyncClient(timeout=300) as client:
            print("Sending request to Ollama...")
            response = await client.post(
                "http://localhost:11434/api/chat",
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
            content = result.get("message", {}).get("content", "")[:300]
            print(f'SUCCESS: {content}')
    except httpx.TimeoutException:
        print('FAILED: Timeout')
        sys.exit(1)
    except httpx.HTTPError as e:
        print(f'FAILED: httpx error: {e}')
        sys.exit(1)
    except Exception as e:
        print(f'FAILED: {type(e).__name__}: {e}')
        sys.exit(1)

asyncio.run(test_ollama_async())
