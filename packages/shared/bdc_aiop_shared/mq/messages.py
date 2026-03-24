"""MQ 消息体定义

TODO: 定义标准消息格式：
- BaseMessage: message_id, timestamp, payload
- OCRTaskMessage: task_id, archive_id, file_path, template_type, priority
- OCRResultMessage: task_id, status, extracted_data, error_msg
- HealthReportMessage: worker_id, timestamp, status, queue_stats
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

# TODO: Implement message schemas
