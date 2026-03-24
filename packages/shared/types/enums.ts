/**
 * BDC-AIOP 跨服务共享枚举类型
 * 与 packages/shared/bdc_aiop_shared/models/enums.py 保持同步
 */

// ===== 基础枚举 =====

/** 优先级枚举 */
export enum Priority {
  HIGH = "high",
  NORMAL = "normal",
  LOW = "low",
}

// ===== 档案相关枚举 =====

/** 档案类型枚举 */
export enum ArchiveType {
  CERTIFICATE = "certificate", // 产权证
  CONTRACT = "contract", // 买卖合同
  LAND = "land", // 土地证
  MORTGAGE = "mortgage", // 抵押合同
  OTHER = "other", // 其他
}

/** 档案状态枚举 */
export enum ArchiveStatus {
  PENDING = "pending", // 待处理
  PREPROCESSING = "preprocessing", // 预处理中
  COMPLETED = "completed", // 已完成
  FAILED = "failed", // 失败
}

/** 文件类型枚举 */
export enum FileType {
  PDF = "pdf",
  JPG = "jpg",
  PNG = "png",
}

// ===== OCR 相关枚举 =====

/** OCR任务类型 */
export enum TaskType {
  VALIDATION = "validation", // 模板验证
  BATCH = "batch", // 批量任务
}

/** OCR任务状态 */
export enum TaskStatus {
  PENDING = "pending", // 待处理
  PROCESSING = "processing", // 处理中
  COMPLETED = "completed", // 已完成
  FAILED = "failed", // 失败
  PAUSED = "paused", // 暂停
  CANCELLED = "cancelled", // 已取消
}

/** OCR子任务状态 */
export enum SubtaskStatus {
  PENDING = "pending",
  PROCESSING = "processing",
  COMPLETED = "completed",
  FAILED = "failed",
  CANCELLED = "cancelled",
}

/** 模板状态 */
export enum TemplateStatus {
  DRAFT = "draft", // 草稿
  OFFICIAL = "official", // 正式发布
  DEPRECATED = "deprecated", // 已废弃
}

/** 模板版本变更类型 */
export enum VersionChangeType {
  MAJOR = "major", // 字段增删
  MINOR = "minor", // 配置调整
  PATCH = "patch", // 参数微调
}

/** 满意度评分 */
export enum SatisfactionRating {
  SATISFIED = "satisfied", // 满意
  NEUTRAL = "neutral", // 基本满意
  UNSATISFIED = "unsatisfied", // 不满意
}

// ===== 业务字段类型 =====

/** 业务字段类型 */
export enum FieldType {
  TEXT = "text",
  NUMBER = "number",
  DATE = "date",
  ENUM = "enum",
  BOOLEAN = "boolean",
}

// ===== 用户角色枚举 =====

/** 用户角色 */
export enum UserRole {
  ADMIN = "admin",
  OPERATOR = "operator",
  VIEWER = "viewer",
}

// ===== MQ 队列枚举 =====

/** 消息队列类型 */
export enum QueueType {
  HIGH_PRIORITY = "ocr.priority.high",
  NORMAL_PRIORITY = "ocr.priority.normal",
  LOW_PRIORITY = "ocr.priority.low",
  RESULT = "ocr.result",
  WORKER_HEALTH = "ocr.worker.health",
  DLQ = "ocr.dlq",
}
