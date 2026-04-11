"""
Mock Archive Server

模拟 Archive API，用于测试 OCR 任务创建
"""
import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Mock Archive Server")

# Mock 数据
MOCK_BATCHES = {
    1: {
        "id": 1,
        "batch_no": "BATCH-2024-001",
        "division_id": 1,
        "archive_type": "MAINTENANCE_CONTRACT",
        "status": "completed",
        "total_count": 50,
        "completed_count": 50,
    },
    2: {
        "id": 2,
        "batch_no": "BATCH-2024-002",
        "division_id": 1,
        "archive_type": "SALES_CONTRACT",
        "status": "processing",
        "total_count": 100,
        "completed_count": 45,
    },
}

MOCK_ARCHIVES = {
    140: {
        "id": 140,
        "business_id": "ARCH-2024-00140",
        "business_type": "MAINTENANCE",
        "division_id": 1,
        "archive_type": "MAINTENANCE_CONTRACT",
        "has_file": True,
    },
    141: {
        "id": 141,
        "business_id": "ARCH-2024-00141",
        "business_type": "MAINTENANCE",
        "division_id": 1,
        "archive_type": "MAINTENANCE_CONTRACT",
        "has_file": True,
    },
    142: {
        "id": 142,
        "business_id": "ARCH-2024-00142",
        "business_type": "MAINTENANCE",
        "division_id": 1,
        "archive_type": "MAINTENANCE_CONTRACT",
        "has_file": True,
    },
    143: {
        "id": 143,
        "business_id": "ARCH-2024-00143",
        "business_type": "SALES",
        "division_id": 1,
        "archive_type": "SALES_CONTRACT",
        "has_file": True,
    },
    144: {
        "id": 144,
        "business_id": "ARCH-2024-00144",
        "business_type": "IDENTITY",
        "division_id": 1,
        "archive_type": "ID_CARD",
        "has_file": True,
    },
}

MOCK_FILES = {
    140: [
        {"file_id": 1, "file_path": "archives/2024/01/140/page1.jpg", "page_no": 1},
        {"file_id": 2, "file_path": "archives/2024/01/140/page2.jpg", "page_no": 2},
    ],
    141: [
        {"file_id": 3, "file_path": "archives/2024/01/141/page1.jpg", "page_no": 1},
    ],
    142: [
        {"file_id": 4, "file_path": "archives/2024/01/142/page1.jpg", "page_no": 1},
    ],
    143: [
        {"file_id": 5, "file_path": "archives/2024/01/143/page1.jpg", "page_no": 1},
    ],
    144: [
        {"file_id": 6, "file_path": "archives/2024/01/144/page1.jpg", "page_no": 1},
    ],
}


@app.get("/api/v1/dg/archive/batches")
async def list_batches(
    page: int = 1,
    page_size: int = 20,
    division_id: int = None,
    status: str = None,
    archive_type: str = None,
) -> JSONResponse:
    """获取档案批次列表"""
    batches = list(MOCK_BATCHES.values())
    if division_id:
        batches = [b for b in batches if b.get("division_id") == division_id]
    if status:
        batches = [b for b in batches if b.get("status") == status]
    if archive_type:
        batches = [b for b in batches if b.get("archive_type") == archive_type]

    total = len(batches)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = batches[start:end]

    return JSONResponse(content={
        "success": True,
        "items": paginated,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total > 0 else 0,
    })


@app.get("/api/v1/dg/archive/batches/{batch_id}")
async def get_batch(batch_id: int) -> JSONResponse:
    """获取批次详情"""
    batch = MOCK_BATCHES.get(batch_id)
    if batch:
        return JSONResponse(content={"success": True, "data": batch})
    return JSONResponse(content={"success": False, "detail": "Batch not found"}, status_code=404)


@app.get("/api/v1/dg/archive/{archive_id}")
async def get_archive(archive_id: int) -> JSONResponse:
    """获取档案详情"""
    archive = MOCK_ARCHIVES.get(archive_id)
    if archive:
        return JSONResponse(content={"success": True, "data": archive})
    return JSONResponse(content={"success": False, "detail": "Archive not found"}, status_code=404)


@app.get("/api/v1/dg/archive/{archive_id}/files")
async def get_archive_files(archive_id: int) -> JSONResponse:
    """获取档案文件列表"""
    files = MOCK_FILES.get(archive_id, [])
    # 转换为前端期望的格式：file_id -> id, page_no -> page_number
    formatted_files = [
        {
            "id": f["file_id"],
            "archive_id": archive_id,
            "file_uuid": f"uuid-{f['file_id']}",
            "file_name": f"page_{f['page_no']}.jpg",
            "file_path": f.get("file_path"),
            "file_size": 1024,
            "file_type": "jpg",
            "page_number": f["page_no"],
        }
        for f in files
    ]
    return JSONResponse(content={"success": True, "data": formatted_files})


@app.get("/api/v1/dg/archive")
async def list_archives(
    page: int = 1,
    page_size: int = 20,
    batch_id: int = None,
    division_id: int = None,
    archive_type: str = None,
    business_id: str = None,
    has_file: bool = None,
) -> JSONResponse:
    """获取档案列表（支持分页）"""
    archives = list(MOCK_ARCHIVES.values())

    # 筛选条件
    if batch_id:
        archives = [a for a in archives if a.get("batch_id") == batch_id]
    if division_id:
        archives = [a for a in archives if a.get("division_id") == division_id]
    if archive_type:
        archives = [a for a in archives if a.get("archive_type") == archive_type]
    if business_id:
        archives = [a for a in archives if business_id.lower() in a.get("business_id", "").lower()]
    if has_file is not None:
        archives = [a for a in archives if a.get("has_file") == has_file]

    # 分页
    total = len(archives)
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    start = (page - 1) * page_size
    end = start + page_size
    paginated = archives[start:end]

    return JSONResponse(content={
        "success": True,
        "data": {
            "items": paginated,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        },
    })


# 下一个可用的档案 ID
_next_archive_id = 145

# 下一个可用的文件 ID
_next_file_id = 100


@app.post("/api/v1/dg/archive")
async def create_archive(request: dict) -> JSONResponse:
    """创建档案"""
    global _next_archive_id
    archive_id = _next_archive_id
    _next_archive_id += 1

    business_id = request.get("business_id", f"ARCH-TMP-{archive_id}")
    business_type = request.get("business_type", "")
    division_id = request.get("division_id", 1)
    archive_type = request.get("archive_type", "")
    datasource = request.get("datasource", "")

    new_archive = {
        "id": archive_id,
        "business_id": business_id,
        "business_type": business_type,
        "division_id": division_id,
        "archive_type": archive_type,
        "has_file": False,
    }
    MOCK_ARCHIVES[archive_id] = new_archive
    MOCK_FILES[archive_id] = []

    return JSONResponse(
        content={"success": True, "data": {"id": archive_id, "business_id": business_id}},
        status_code=201,
    )


@app.post("/api/v1/dg/archive/upload")
async def upload_archive_file(archive_id: int, file=None) -> JSONResponse:
    """上传档案文件"""
    global _next_file_id

    # 验证档案存在
    if archive_id not in MOCK_ARCHIVES:
        return JSONResponse(content={"detail": "Archive not found"}, status_code=404)

    # 创建mock文件记录
    file_id = _next_file_id
    _next_file_id += 1

    new_file = {
        "file_id": file_id,
        "file_path": f"archives/{archive_id}/file_{file_id}.jpg",
        "page_no": len(MOCK_FILES.get(archive_id, [])) + 1,
    }

    if archive_id not in MOCK_FILES:
        MOCK_FILES[archive_id] = []
    MOCK_FILES[archive_id].append(new_file)

    # 更新档案的 has_file 状态
    MOCK_ARCHIVES[archive_id]["has_file"] = True

    return JSONResponse(
        content={
            "success": True,
            "data": {
                "id": file_id,
                "archive_id": archive_id,
                "file_uuid": f"uuid-{file_id}",
                "file_name": f"file_{file_id}.jpg",
                "file_path": new_file["file_path"],
                "file_size": 1024,
                "file_type": "jpg",
                "page_number": new_file["page_no"],
                "storage_location": "minio",
            },
        },
        status_code=201,
    )


@app.get("/health")
async def health_check() -> dict:
    """健康检查"""
    return {"status": "healthy", "service": "mock-archive-server"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")
