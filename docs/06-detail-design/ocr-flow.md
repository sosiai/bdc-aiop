# OCR 处理流程

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-22 |

---

## 1. 完整处理链路

```
档案数据源 → Archive-API → Main-API → RabbitMQ → OCR-Worker → Ollama → 结果回传
```

---

## 2. 详细流程

### 2.1 档案获取阶段

```
1. Archive-API 通过配置的 SQL 从数据源获取档案数据
2. 创建档案批次 (bdc_archive_batch)
3. 执行文件预处理：
   - PDF 转图片
   - 图片压缩
4. 上传到对象存储，保存文件 UUID
5. 更新档案文件状态
```

### 2.2 任务创建阶段

```
1. 用户在 Main-API 创建 OCR 任务
2. 系统按档案类型生成子任务：
   - 每个档案文件对应一个子任务
   - 档案超过10页时拆分为多个子任务
3. 将任务信息存入数据库 (bdc_ocr_task, bdc_ocr_subtask)
4. 将子任务信息放入消息队列
```

### 2.3 异步处理阶段

```
1. OCR-Worker 定时从 RabbitMQ 拉取任务
2. Worker 调用配置的 OCR 模型进行识别：
   - GLM-OCR: http://localhost:8003/v1/ocr
   - PaddleOCR-VL1.5: http://localhost:8860/ocr
   - 测绘院大模型: http://ceyuan-ocr.internal/api/v1/recognize
3. 按字段映射规则处理识别结果
4. 将结果回传到 RabbitMQ
```

### 2.4 结果处理阶段

```
1. Main-API 消费结果消息
2. 更新子任务状态 (bdc_ocr_subtask)
3. 存储识别结果 (bdc_ocr_result)
4. 更新主任务进度 (bdc_ocr_task)
5. 触发人工校验（如需要）
```

---

## 3. 预处理流程

### 3.1 图片处理

```python
def preprocess_image(image_path, params):
    """
    图片预处理

    Params:
        - quality: 压缩质量 (默认 85)
        - max_width: 最大宽度 (默认 2048)
        - max_height: 最大高度 (默认 2048)
        - format: 输出格式 (默认 JPEG)
    """
    # 1. 读取图片
    # 2. 调整尺寸
    # 3. 压缩质量
    # 4. 转换格式
    # 5. 上传到对象存储
    # 6. 返回文件 UUID
```

### 3.2 PDF 处理

```python
def preprocess_pdf(pdf_path, params):
    """
    PDF 预处理

    Params:
        - dpi: 输出 DPI (默认 200)
        - format: 输出格式 (默认 JPEG)
        - page_range: 页面范围 (默认全部)
    """
    # 1. 读取 PDF
    # 2. 逐页转换
    # 3. 合并多页（如需要）
    # 4. 上传到对象存储
    # 5. 返回文件 UUID 列表
```

---

## 4. OCR 识别流程

### 4.1 调用 OCR 模型

```python
def call_ocr_model(image_path, prompt, model_provider, endpoint_url):
    """
    调用 OCR 模型进行识别

    Args:
        image_path: 图片路径或 URL
        prompt: 提示词
        model_provider: 模型提供者 (glm-ocr/paddleocr/ceyuan)
        endpoint_url: API 端点

    Returns:
        OCR 识别结果 (JSON)
    """
    # 1. 读取图片为 base64
    # 2. 根据 provider 构建请求
    # 3. 调用对应 API
    # 4. 解析响应
    # 5. 返回 JSON 结果
```

### 4.2 支持的 OCR 模型

| 模型 | Provider | Endpoint | 用途 |
|------|----------|----------|------|
| GLM-OCR-v1.0 | custom | http://localhost:8003/v1/ocr | 通用 OCR |
| PaddleOCR-VL1.5 | paddleocr | http://localhost:8860/ocr | 表格/票据 |
| 测绘院大模型 | ceyuan | http://ceyuan-ocr.internal/api/v1/recognize | 高精度识别 |

### 4.2 提示词构建

```python
def build_prompt(template, json_schema):
    """
    构建 OCR 提示词

    Args:
        template: 模板配置
        json_schema: JSON Schema 定义

    Returns:
        完整的提示词
    """
    system_prompt = template.system_prompt
    user_prompt = f"""
任务：提取{', '.join(json_schema['fields'])}

要求：
- 严格遵守 json schema 规范输出 json
- 找不到时直接输出空字符串
- 不要编造不存在的值

JSON Schema：
{json.dumps(json_schema, ensure_ascii=False)}
    """
    return system_prompt, user_prompt
```

---

## 5. 状态机

### 5.1 档案文件状态

```
PENDING → PROCESSING → COMPLETED
              ↓
           FAILED
```

### 5.2 OCR 任务状态

```
PENDING → RUNNING → COMPLETED
              ↓
            PAUSED → RUNNING
              ↓
            FAILED → (重试) → PENDING
              ↓
            CANCELLED
```

### 5.3 OCR 子任务状态

```
PENDING → QUEUED → PROCESSING → SUCCESS
              ↓          ↓
            CANCELLED   FAILED → (重试) → PENDING
```

---

## 6. 相关文档

| 文档 | 路径 |
|------|------|
| MQ 消息体设计 | `docs/06-detail-design/mq-message-schema.md` |
| 字段映射引擎 | `docs/06-detail-design/field-mapping-engine.md` |
| 系统架构 | `docs/03-architecture/system-architecture.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
