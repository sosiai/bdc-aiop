"""
档案管理 API 测试
"""
import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.systems.data_governance.archive.models import Archive, ArchiveBatch, ArchiveFile
from tests.conftest import create_test_archive, create_test_batch


def test_create_batch(client: TestClient, db: Session) -> None:
    """测试创建档案批次"""
    data = {
        "batch_name": "测试批次",
        "division_id": 1,
        "source_type": "1100",
        "total_count": 10,
    }
    response = client.post("/api/v1/dg/archive/batches", json=data)
    assert response.status_code == 201
    content = response.json()
    assert content["batch_name"] == data["batch_name"]
    assert content["division_id"] == data["division_id"]
    assert content["source_type"] == data["source_type"]
    assert "id" in content


def test_list_batches(client: TestClient, db: Session) -> None:
    """测试获取档案批次列表"""
    # 创建测试数据
    create_test_batch(db, batch_name="测试批次1", division_id=1)
    create_test_batch(db, batch_name="测试批次2", division_id=1)

    response = client.get("/api/v1/dg/archive/batches")
    assert response.status_code == 200
    content = response.json()
    assert "total" in content
    assert "total_pages" in content
    assert "items" in content
    assert content["total"] >= 2


def test_list_batches_filter_by_archive_type(client: TestClient, db: Session) -> None:
    """测试按档案类型筛选批次"""
    # 创建测试数据
    create_test_batch(db, batch_name="买卖合同批次", division_id=1, archive_type="买卖合同")
    create_test_batch(db, batch_name="产权证批次", division_id=1, archive_type="产权证")

    # 按档案类型筛选
    response = client.get("/api/v1/dg/archive/batches?archive_type=买卖合同")
    assert response.status_code == 200
    content = response.json()
    assert content["total"] >= 1
    for item in content["items"]:
        # 所有返回的批次 archive_type 必须为 "买卖合同"
        assert item.get("archive_type") == "买卖合同", f"Expected archive_type='买卖合同', got {item.get('archive_type')}"


def test_get_batch(client: TestClient, db: Session) -> None:
    """测试获取批次详情"""
    batch = create_test_batch(db, batch_name="详情测试批次")

    response = client.get(f"/api/v1/dg/archive/batches/{batch.id}")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == batch.id
    assert content["batch_name"] == batch.batch_name


def test_get_batch_not_found(client: TestClient) -> None:
    """测试获取不存在的批次"""
    response = client.get("/api/v1/dg/archive/batches/99999")
    assert response.status_code == 404


def test_create_archive(client: TestClient, db: Session) -> None:
    """测试创建档案"""
    batch = create_test_batch(db)

    data = {
        "business_id": "BIZ-001",
        "business_type": "登记申请",
        "division_id": 1,
        "archive_type": "买卖合同",
        "batch_id": batch.id,
        "datasource": "1100",
    }
    response = client.post("/api/v1/dg/archive", json=data)
    assert response.status_code == 201
    content = response.json()
    assert content["business_id"] == data["business_id"]
    assert content["archive_type"] == data["archive_type"]
    assert "id" in content


def test_list_archives(client: TestClient, db: Session) -> None:
    """测试获取档案列表"""
    batch = create_test_batch(db)
    create_test_archive(db, business_id="LIST-001", batch_id=batch.id)
    create_test_archive(db, business_id="LIST-002", batch_id=batch.id)

    response = client.get("/api/v1/dg/archive")
    assert response.status_code == 200
    content = response.json()
    assert "total" in content
    assert "total_pages" in content
    assert "items" in content
    assert content["total"] >= 2


def test_list_archives_filter_by_business_id(client: TestClient, db: Session) -> None:
    """测试按业务号精准筛选档案"""
    batch = create_test_batch(db)
    create_test_archive(db, business_id="FILTER-001", batch_id=batch.id)
    create_test_archive(db, business_id="FILTER-002", batch_id=batch.id)

    # 精准匹配
    response = client.get("/api/v1/dg/archive?business_id=FILTER-001")
    assert response.status_code == 200
    content = response.json()
    assert content["total"] >= 1
    for item in content["items"]:
        assert item["business_id"] == "FILTER-001"


def test_list_archives_filter_by_batch_id(client: TestClient, db: Session) -> None:
    """测试按批次ID筛选档案"""
    batch1 = create_test_batch(db)
    batch2 = create_test_batch(db)
    create_test_archive(db, business_id="BATCH-001", batch_id=batch1.id)
    create_test_archive(db, business_id="BATCH-002", batch_id=batch2.id)

    # 按批次筛选
    response = client.get(f"/api/v1/dg/archive?batch_id={batch1.id}")
    assert response.status_code == 200
    content = response.json()
    for item in content["items"]:
        assert item["batch_id"] == batch1.id


def test_list_archives_filter_by_archive_type(client: TestClient, db: Session) -> None:
    """测试按档案类型筛选档案"""
    batch = create_test_batch(db)
    create_test_archive(db, business_id="TYPE-001", archive_type="买卖合同", batch_id=batch.id)
    create_test_archive(db, business_id="TYPE-002", archive_type="产权证", batch_id=batch.id)

    # 按档案类型筛选
    response = client.get("/api/v1/dg/archive?archive_type=买卖合同")
    assert response.status_code == 200
    content = response.json()
    for item in content["items"]:
        assert item["archive_type"] == "买卖合同"


def test_list_archives_pagination(client: TestClient, db: Session) -> None:
    """测试档案列表分页"""
    batch = create_test_batch(db)
    for i in range(5):
        create_test_archive(db, business_id=f"PAGE-{i:03d}", batch_id=batch.id)

    # 第一页
    response = client.get("/api/v1/dg/archive?page=1&page_size=2")
    assert response.status_code == 200
    content = response.json()
    assert content["page"] == 1
    assert content["page_size"] == 2
    assert content["total_pages"] >= 3  # 5条记录分3页
    assert len(content["items"]) <= 2


def test_get_archive(client: TestClient, db: Session) -> None:
    """测试获取档案详情"""
    batch = create_test_batch(db)
    archive = create_test_archive(db, business_id="DETAIL-001", batch_id=batch.id)

    response = client.get(f"/api/v1/dg/archive/{archive.id}")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == archive.id
    assert content["business_id"] == "DETAIL-001"


def test_get_archive_not_found(client: TestClient) -> None:
    """测试获取不存在的档案"""
    response = client.get("/api/v1/dg/archive/99999")
    assert response.status_code == 404


def test_delete_archive(client: TestClient, db: Session) -> None:
    """测试软删除档案"""
    batch = create_test_batch(db)
    archive = create_test_archive(db, business_id="DELETE-001", batch_id=batch.id)
    file_record = ArchiveFile(
        archive_id=archive.id,
        file_uuid=f"DELETE-FILE-{uuid.uuid4().hex}",
        file_name="delete-file.pdf",
        page_number=1,
    )
    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    response = client.delete(f"/api/v1/dg/archive/{archive.id}")
    assert response.status_code == 200
    content = response.json()
    assert content["success"] is True

    # API 层隐藏已软删除记录
    response = client.get(f"/api/v1/dg/archive/{archive.id}")
    assert response.status_code == 404

    # 数据库记录必须保留，仅标记删除
    db.expire_all()
    deleted_archive = db.get(Archive, archive.id)
    deleted_file = db.get(ArchiveFile, file_record.id)
    assert deleted_archive is not None
    assert deleted_archive.is_deleted is True
    assert deleted_archive.deleted_at is not None
    assert deleted_file is not None
    assert deleted_file.is_deleted is True
    assert deleted_file.deleted_at is not None


def test_delete_batch(client: TestClient, db: Session) -> None:
    """测试软删除批次"""
    batch = create_test_batch(db, batch_name="删除测试批次")
    archive = create_test_archive(db, business_id="BATCH-DELETE-001", batch_id=batch.id)

    response = client.delete(f"/api/v1/dg/archive/batches/{batch.id}")
    assert response.status_code == 200
    content = response.json()
    assert content["success"] is True

    # API 层隐藏已软删除记录
    response = client.get(f"/api/v1/dg/archive/batches/{batch.id}")
    assert response.status_code == 404
    response = client.get(f"/api/v1/dg/archive/{archive.id}")
    assert response.status_code == 404

    # 数据库记录必须保留，仅标记删除
    db.expire_all()
    deleted_batch = db.get(ArchiveBatch, batch.id)
    deleted_archive = db.get(Archive, archive.id)
    assert deleted_batch is not None
    assert deleted_batch.is_deleted is True
    assert deleted_batch.deleted_at is not None
    assert deleted_archive is not None
    assert deleted_archive.is_deleted is True
    assert deleted_archive.deleted_at is not None


def test_update_batch(client: TestClient, db: Session) -> None:
    """测试更新批次"""
    batch = create_test_batch(db, batch_name="更新前批次名称")

    data = {"batch_name": "更新后批次名称", "total_count": 100}
    response = client.put(f"/api/v1/dg/archive/batches/{batch.id}", json=data)
    assert response.status_code == 200
    content = response.json()
    assert content["batch_name"] == "更新后批次名称"
    assert content["total_count"] == 100


def test_update_archive(client: TestClient, db: Session) -> None:
    """测试更新档案"""
    batch = create_test_batch(db)
    archive = create_test_archive(db, business_id="UPDATE-001", batch_id=batch.id)

    data = {"archive_type": "更新后的档案类型", "page_count": 5}
    response = client.put(f"/api/v1/dg/archive/{archive.id}", json=data)
    assert response.status_code == 200
    content = response.json()
    assert content["archive_type"] == "更新后的档案类型"
    assert content["page_count"] == 5
