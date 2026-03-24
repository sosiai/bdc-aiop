"""MQ 拓扑定义

TODO: 定义队列和交换机拓扑：
- OCR 优先级队列: ocr.priority.{high,normal,low}
- 结果队列: ocr.result
- 死信队列: ocr.dlq
- Worker 健康队列: ocr.worker.health
"""

from enum import Enum

class ExchangeType(str, Enum):
    DIRECT = "direct"
    TOPIC = "topic"
    FANOUT = "fanout"

# TODO: Define queue topology constants
