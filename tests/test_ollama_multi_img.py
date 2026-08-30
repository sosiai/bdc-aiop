"""Test Ollama with multiple images to diagnose disconnect issue."""
import base64
import json
import os
import sys
import urllib.request

img_dir = '/Users/chris/Downloads/档案文件'
test_files = [
    '不动产登记申请书-1.jpeg',
    '不动产登记申请书-2.jpeg',
    '不动产登记申请书-3.jpeg',
]

images = []
for f in test_files:
    path = os.path.join(img_dir, f)
    with open(path, 'rb') as fh:
        images.append(base64.b64encode(fh.read()).decode())
    print(f'  {f}: {len(images[-1])} chars base64')

total = sum(len(img) for img in images)
print(f'Total: {total} chars ({total/1024/1024:.1f} MB base64)')

data = json.dumps({
    'model': 'qwen2.5vl:7b',
    'messages': [{
        'role': 'user',
        'content': 'Extract text from these document images. Output as JSON.',
        'images': images
    }],
    'stream': False,
    'options': {'num_predict': 100, 'temperature': 0.1}
}).encode()

req = urllib.request.Request('http://localhost:11434/api/chat', data=data,
                             headers={'Content-Type': 'application/json'})
try:
    resp = urllib.request.urlopen(req, timeout=180)
    result = json.loads(resp.read())
    content = result.get('message', {}).get('content', '')[:300]
    print(f'SUCCESS: {content}')
except Exception as e:
    print(f'FAILED: {e}')
    sys.exit(1)
