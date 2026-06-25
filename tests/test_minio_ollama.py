"""Test Ollama with images from MinIO."""
import base64, json, os, sys, urllib.request
from minio import Minio

minio_client = Minio(
    "localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False,
)

# Test reading a single file from MinIO
file_path = "archives/256/d0b9ffe4d14b41b7a0d7976d0b0adb09.jpeg"
print(f"Reading from MinIO: {file_path}")

try:
    response = minio_client.get_object("bdc-aiop", file_path)
    image_data = response.read()
    response.close()
    response.release_conn()
    print(f"Read {len(image_data)} bytes from MinIO")

    img_b64 = base64.b64encode(image_data).decode()
    print(f"Base64 length: {len(img_b64)} chars")

    # Now test Ollama with this image
    data = json.dumps({
        'model': 'qwen2.5vl:7b',
        'messages': [{
            'role': 'user',
            'content': 'Describe this image briefly.',
            'images': [img_b64]
        }],
        'stream': False,
        'options': {'num_predict': 50, 'temperature': 0.1}
    }).encode()

    req = urllib.request.Request('http://localhost:11434/api/chat', data=data,
                                 headers={'Content-Type': 'application/json'})
    resp = urllib.request.urlopen(req, timeout=120)
    result = json.loads(resp.read())
    content = result.get('message', {}).get('content', '')
    print(f'SUCCESS: {content[:200]}')
except Exception as e:
    print(f'FAILED: {e}')
