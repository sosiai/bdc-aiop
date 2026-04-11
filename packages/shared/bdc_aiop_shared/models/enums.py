"""共享枚举定义

跨服务共享的枚举定义
"""

from enum import Enum


# ===== 基础枚举 =====


class Priority(str, Enum):
    """优先级枚举"""

    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


# ===== 档案相关枚举 =====


class ArchiveType(str, Enum):
    """档案类型枚举"""

    CERTIFICATE = "certificate"  # 产权证
    CONTRACT = "contract"  # 买卖合同
    LAND = "land"  # 土地证
    MORTGAGE = "mortgage"  # 抵押合同
    OTHER = "other"  # 其他


class ArchiveStatus(str, Enum):
    """档案状态枚举"""

    PENDING = "pending"  # 待处理
    PREPROCESSING = "preprocessing"  # 预处理中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 失败


class FileType(str, Enum):
    """文件类型枚举"""

    PDF = "pdf"
    JPG = "jpg"
    PNG = "png"


# ===== OCR 相关枚举 =====


class TaskType(str, Enum):
    """OCR任务类型"""

    VALIDATION = "validation"  # 模板验证
    BATCH = "batch"  # 批量任务


class TaskStatus(str, Enum):
    """OCR任务状态"""

    PENDING = "pending"  # 待处理
    PROCESSING = "processing"  # 处理中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 失败
    PAUSED = "paused"  # 暂停
    CANCELLED = "cancelled"  # 已取消


class SubtaskStatus(str, Enum):
    """OCR子任务状态"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TemplateStatus(str, Enum):
    """模板状态"""

    DRAFT = "draft"  # 草稿
    OFFICIAL = "official"  # 正式发布
    DEPRECATED = "deprecated"  # 已废弃


class VersionChangeType(str, Enum):
    """模板版本变更类型"""

    MAJOR = "major"  # 字段增删
    MINOR = "minor"  # 配置调整
    PATCH = "patch"  # 参数微调


class SatisfactionRating(str, Enum):
    """满意度评分"""

    SATISFIED = "satisfied"  # 满意
    NEUTRAL = "neutral"  # 基本满意
    UNSATISFIED = "unsatisfied"  # 不满意


# ===== 业务字段类型 =====


class FieldType(str, Enum):
    """业务字段类型"""

    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    ENUM = "enum"
    BOOLEAN = "boolean"


# ===== 用户角色枚举 =====


class UserRole(str, Enum):
    """用户角色"""

    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"


# ===== MQ 队列枚举 =====


class QueueType(str, Enum):
    """消息队列类型"""

    HIGH_PRIORITY = "ocr.priority.high"
    NORMAL_PRIORITY = "ocr.priority.normal"
    LOW_PRIORITY = "ocr.priority.low"
    RESULT = "ocr.result"
    WORKER_HEALTH = "ocr.worker.health"
    DLQ = "ocr.dlq"
