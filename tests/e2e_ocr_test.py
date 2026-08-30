#!/usr/bin/env python3
"""
OCR 端到端测试脚本

测试流程:
1. 创建测试批次
2. 为每种档案类型创建档案并上传文件
3. 创建/确认 OCR 模板
4. 提交 OCR 任务
5. 等待 Worker 处理
6. 验证结果（field_value_result、角色映射、审阅工作台）
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

# === 配置 ===
ARCHIVE_API = "http://localhost:8002/api/v1/dg/archive"
OCR_API = "http://localhost:8001/api/v1/dg/ocr"
FILE_DIR = Path("/Users/chris/Downloads/档案文件")

# 档案类型到文件的映射
ARCHIVE_TYPE_FILES = {
    "djsqs": {
        "name": "不动产登记申请书",
        "files": [
            "不动产登记申请书-1.jpeg",
            "不动产登记申请书-2.jpeg",
            "不动产登记申请书-3.jpeg",
            "不动产登记申请书-4.jpeg",
            "不动产登记申请书-5.jpeg",
            "不动产登记申请书-6.jpeg",
        ],
    },
    "djdcb": {
        "name": "房屋登记表",
        "files": [
            "房屋登记表-1.jpeg",
            "房屋登记表-2.jpeg",
            "房屋登记表-3.jpeg",
            "房屋登记表-4.jpeg",
        ],
    },
    "mmht": {
        "name": "买卖合同",
        "files": ["买卖合同-1.png", "买卖合同-2.png"],
    },
    "yfwqz": {
        "name": "原权证",
        "files": ["原权证-1.png"],
    },
    "slpz": {
        "name": "受理凭证",
        "files": ["受理凭证-1.png"],
    },
    "sltzs": {
        "name": "受理通知书",
        "files": ["受理通知书-1.png", "受理通知书-2.png"],
    },
    "sps": {
        "name": "审批书",
        "files": ["审批书.png"],
    },
    "lzpz": {
        "name": "领证凭证",
        "files": ["领证凭证-1.png", "领证凭证-2.png"],
    },
}


class TestResults:
    """测试结果收集器"""

    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0

    def record(self, name: str, passed: bool, detail: str = ""):
        status = "PASS" if passed else "FAIL"
        self.results.append({"name": name, "status": status, "detail": detail})
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        print(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))

    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"测试结果: {self.passed}/{total} 通过, {self.failed} 失败")
        print(f"{'='*60}")
        for r in self.results:
            marker = "✓" if r["status"] == "PASS" else "✗"
            print(f"  {marker} {r['name']}" + (f" — {r['detail']}" if r["detail"] else ""))
        return self.failed == 0


T = TestResults()


def api_get(url, params=None):
    resp = requests.get(url, params=params, timeout=30)
    return resp


def api_post(url, json_data=None, files=None, params=None):
    if files:
        resp = requests.post(url, files=files, params=params, timeout=60)
    else:
        resp = requests.post(url, json=json_data, params=params, timeout=30)
    return resp


# ============================================================
# Phase 1: 基础设施检查
# ============================================================
def phase1_infrastructure():
    print("\n" + "=" * 60)
    print("Phase 1: 基础设施检查")
    print("=" * 60)

    # archive-api
    try:
        r = api_get(f"{ARCHIVE_API}?page=1&page_size=1")
        ok = r.status_code == 200
        T.record("archive-api 可达", ok, f"status={r.status_code}")
    except Exception as e:
        T.record("archive-api 可达", False, str(e))

    # ocr-api
    try:
        r = api_get(f"{OCR_API}/templates?page=1&page_size=1")
        ok = r.status_code == 200
        T.record("ocr-api 可达", ok, f"status={r.status_code}")
    except Exception as e:
        T.record("ocr-api 可达", False, str(e))

    # MinIO
    try:
        r = requests.get("http://localhost:9001/minio/health/live", timeout=5)
        ok = r.status_code == 200
        T.record("MinIO 可达", ok, f"status={r.status_code}")
    except Exception as e:
        T.record("MinIO 可达", False, str(e))

    # Ollama
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=5)
        ok = r.status_code == 200
        models = [m["name"] for m in r.json().get("models", [])]
        T.record("Ollama 可达", ok, f"models={models}")
    except Exception as e:
        T.record("Ollama 可达", False, str(e))


# ============================================================
# Phase 2: 创建测试批次和档案
# ============================================================
def phase2_create_archives():
    print("\n" + "=" * 60)
    print("Phase 2: 创建测试批次和档案")
    print("=" * 60)

    # 创建测试批次
    batch_resp = api_post(
        f"{ARCHIVE_API}/batches",
        json_data={
            "batch_name": "E2E测试批次-OCR全流程",
            "division_id": 1,
            "source_type": "1100",
            "description": "端到端测试：档案上传→OCR识别→结果解析→审阅",
            "archive_type": "djsqs",
        },
    )
    if batch_resp.status_code != 201:
        T.record("创建测试批次", False, f"status={batch_resp.status_code}, body={batch_resp.text[:200]}")
        return None, {}

    batch_data = batch_resp.json()
    batch_id = batch_data["id"]
    T.record("创建测试批次", True, f"batch_id={batch_id}")

    # 为每种档案类型创建档案并上传文件
    archive_ids = {}

    for archive_type, config in ARCHIVE_TYPE_FILES.items():
        type_name = config["name"]
        files = config["files"]

        # 创建档案
        biz_id = f"E2E-{archive_type.upper()}-{int(time.time())}"
        create_resp = api_post(
            ARCHIVE_API,
            json_data={
                "business_id": biz_id,
                "business_type": "E2E测试",
                "division_id": 1,
                "archive_type": archive_type,
                "archive_type_name": type_name,
                "batch_id": batch_id,
                "archive_code": f"ARC-E2E-{archive_type.upper()}",
                "archive_title": f"E2E测试-{type_name}",
                "datasource": "1100",
            },
        )

        if create_resp.status_code != 201:
            T.record(f"创建档案 [{archive_type}]", False, f"status={create_resp.status_code}")
            continue

        archive_data = create_resp.json()
        archive_id = archive_data["id"]
        archive_ids[archive_type] = archive_id
        T.record(f"创建档案 [{archive_type}]", True, f"archive_id={archive_id}")

        # 上传文件
        upload_ok = 0
        upload_fail = 0
        for fname in files:
            fpath = FILE_DIR / fname
            if not fpath.exists():
                upload_fail += 1
                continue

            with open(fpath, "rb") as f:
                upload_resp = api_post(
                    f"{ARCHIVE_API}/upload",
                    files={"file": (fname, f, "image/jpeg" if fname.endswith((".jpg", ".jpeg")) else "image/png")},
                    params={"archive_id": archive_id},
                )

            if upload_resp.status_code == 201:
                upload_ok += 1
            else:
                upload_fail += 1

        T.record(
            f"上传文件 [{archive_type}]",
            upload_fail == 0,
            f"成功={upload_ok}, 失败={upload_fail}, 总计={len(files)}",
        )

    return batch_id, archive_ids


# ============================================================
# Phase 3: OCR 模板验证
# ============================================================
def phase3_verify_templates(archive_ids):
    print("\n" + "=" * 60)
    print("Phase 3: OCR 模板验证与创建")
    print("=" * 60)

    template_ids = {}

    # 获取所有现有模板
    r = api_get(f"{OCR_API}/templates", params={"page": 1, "page_size": 100})
    if r.status_code != 200:
        for archive_type in archive_ids:
            T.record(f"查询模板 [{archive_type}]", False, f"status={r.status_code}")
        return template_ids

    templates = r.json().get("data", [])

    # 获取 djsqs 模板（id=12）的 schema 作为克隆源
    djsqs_schema = None
    djsqs_system_prompt = None
    djsqs_user_prompt = None
    for t in templates:
        if t.get("id") == 12 and t.get("archive_type") == "djsqs":
            detail_r = api_get(f"{OCR_API}/templates/12")
            if detail_r.status_code == 200:
                detail = detail_r.json()
                djsqs_schema = detail.get("output_schema")
                djsqs_system_prompt = detail.get("system_prompt")
                djsqs_user_prompt = detail.get("user_prompt")
            break

    if not djsqs_schema:
        # fallback: use a minimal generic schema
        djsqs_schema = {
            "type": "object",
            "properties": {
                "fields": {
                    "type": "array",
                    "description": "提取的字段信息",
                    "items": {"type": "object", "properties": {"field_name": {"type": "string"}, "field_value": {"type": "string"}}},
                }
            },
        }
        djsqs_system_prompt = "你是一位OCR识别专家。按JSON SCHEMA要求输出结果。"
        djsqs_user_prompt = "严格按JSON Schema的字段定义提取信息，输出符合Schema的JSON结果。"

    for archive_type in archive_ids:
        matching = [t for t in templates if t.get("archive_type") == archive_type]
        official = [t for t in matching if t.get("status") in ("official", "OFFICIAL")]
        draft = [t for t in matching if t.get("status") in ("draft", "DRAFT")]

        if official:
            template_ids[archive_type] = official[0]["id"]
            T.record(f"模板存在 [{archive_type}]", True, f"template_id={official[0]['id']}")
        elif draft:
            tid = draft[0]["id"]
            # 检查是否有可用版本（有 output_schema 的版本）
            detail_r = api_get(f"{OCR_API}/templates/{tid}")
            has_schema = False
            if detail_r.status_code == 200:
                detail = detail_r.json()
                has_schema = detail.get("output_schema") is not None
            if has_schema:
                template_ids[archive_type] = tid
                T.record(f"模板存在(DRAFT) [{archive_type}]", True, f"template_id={tid}")
            else:
                # draft 但没有 schema，需要创建版本
                type_name = ARCHIVE_TYPE_FILES.get(archive_type, {}).get("name", archive_type)
                update_resp = requests.put(
                    f"{OCR_API}/templates/{tid}",
                    json={
                        "name": f"{type_name} OCR 模板 v1.0-E2E",
                        "archive_type": archive_type,
                        "model_name": "qwen2.5vl:7b",
                        "model_provider": "ollama",
                        "description": f"E2E测试自动创建 - {type_name}",
                        "system_prompt": djsqs_system_prompt,
                        "user_prompt": djsqs_user_prompt,
                        "output_schema": djsqs_schema,
                        "change_description": "E2E测试：初始化模板Schema",
                    },
                    timeout=30,
                )
                if update_resp.status_code == 200:
                    template_ids[archive_type] = tid
                    T.record(f"更新模板Schema [{archive_type}]", True, f"template_id={tid}")
                else:
                    T.record(
                        f"更新模板Schema [{archive_type}]",
                        False,
                        f"status={update_resp.status_code}, body={update_resp.text[:200]}",
                    )
        else:
            # 自动创建模板并初始化 schema
            type_name = ARCHIVE_TYPE_FILES.get(archive_type, {}).get("name", archive_type)
            create_resp = api_post(
                f"{OCR_API}/templates",
                json_data={
                    "name": f"{type_name} OCR 模板 v1.0-E2E",
                    "archive_type": archive_type,
                    "model_name": "qwen2.5vl:7b",
                    "model_provider": "ollama",
                    "description": f"E2E测试自动创建 - {type_name}",
                },
            )

            if create_resp.status_code in (200, 201):
                data = create_resp.json()
                tid = data.get("data", {}).get("template_id") if "data" in data else data.get("template_id")
                if tid:
                    tid = int(tid)
                    # 立即更新以创建版本
                    update_resp = requests.put(
                        f"{OCR_API}/templates/{tid}",
                        json={
                            "system_prompt": djsqs_system_prompt,
                            "user_prompt": djsqs_user_prompt,
                            "output_schema": djsqs_schema,
                            "change_description": "E2E测试：初始化模板Schema",
                        },
                        timeout=30,
                    )
                    if update_resp.status_code == 200:
                        template_ids[archive_type] = tid
                        T.record(f"创建+初始化模板 [{archive_type}]", True, f"template_id={tid}")
                    else:
                        # 即使更新失败，也记录模板 ID 以便后续尝试
                        template_ids[archive_type] = tid
                        T.record(
                            f"创建模板(无版本) [{archive_type}]",
                            False,
                            f"template_id={tid}, update_failed: {update_resp.status_code}",
                        )
                else:
                    T.record(f"创建模板 [{archive_type}]", False, f"no template_id in response: {create_resp.text[:100]}")
            else:
                T.record(
                    f"创建模板 [{archive_type}]",
                    False,
                    f"status={create_resp.status_code}, body={create_resp.text[:200]}",
                )

    return template_ids


# ============================================================
# Phase 4: 提交 OCR 任务
# ============================================================
def phase4_submit_tasks(archive_ids, template_ids):
    print("\n" + "=" * 60)
    print("Phase 4: 提交 OCR 任务")
    print("=" * 60)

    task_ids = {}

    for archive_type, archive_id in archive_ids.items():
        if archive_type not in template_ids:
            T.record(f"跳过任务 [{archive_type}]", False, "无对应模板")
            continue

        template_id = template_ids[archive_type]

        # 提交 OCR 任务
        task_resp = api_post(
            f"{OCR_API}/tasks",
            json_data={
                "task_type": "batch",
                "priority": "NORMAL",
                "template_id": template_id,
                "archive_ids": [archive_id],
                "description": f"E2E测试-{archive_type}",
                "division_id": 1,
            },
        )

        if task_resp.status_code in (200, 201):
            task_data = task_resp.json()
            # 响应可能直接返回任务或包含 data 字段
            if isinstance(task_data, dict) and "data" in task_data:
                task_id = task_data["data"].get("id") or task_data["data"].get("task_id")
            else:
                task_id = task_data.get("id") or task_data.get("task_id")
            task_ids[archive_type] = task_id
            T.record(f"提交任务 [{archive_type}]", True, f"task_id={task_id}")
        else:
            T.record(
                f"提交任务 [{archive_type}]",
                False,
                f"status={task_resp.status_code}, body={task_resp.text[:200]}",
            )

    return task_ids


# ============================================================
# Phase 5: 等待 Worker 处理
# ============================================================
def phase5_wait_processing(task_ids):
    print("\n" + "=" * 60)
    print("Phase 5: 等待 Worker 处理")
    print("=" * 60)

    max_wait = 600  # 最多等 10 分钟（6张图片分片处理需要 ~230s）
    poll_interval = 10
    elapsed = 0

    completed_tasks = {}

    while elapsed < max_wait:
        all_done = True
        for archive_type, task_id in task_ids.items():
            if archive_type in completed_tasks:
                continue

            r = api_get(f"{OCR_API}/tasks/{task_id}")
            if r.status_code != 200:
                continue

            task_data = r.json()
            if isinstance(task_data, dict) and "data" in task_data:
                task_data = task_data["data"]

            status = task_data.get("status", "")
            total = task_data.get("total_count", 0)
            completed = task_data.get("completed_count", 0)
            failed = task_data.get("failed_count", 0)

            if status.upper() in ("COMPLETED", "FAILED", "CANCELLED"):
                completed_tasks[archive_type] = {
                    "status": status,
                    "total": total,
                    "completed": completed,
                    "failed": failed,
                }
                T.record(
                    f"任务完成 [{archive_type}]",
                    status == "COMPLETED",
                    f"status={status}, completed={completed}/{total}, failed={failed}",
                )
            else:
                all_done = False
                print(f"  [WAIT] {archive_type}: status={status}, progress={completed}/{total}")

        if all_done and completed_tasks:
            break

        time.sleep(poll_interval)
        elapsed += poll_interval

    # 超时的任务
    for archive_type in task_ids:
        if archive_type not in completed_tasks:
            T.record(f"任务超时 [{archive_type}]", False, f"等待超过 {max_wait}s")

    return completed_tasks


# ============================================================
# Phase 6: 验证 OCR 结果
# ============================================================
def phase6_verify_results(task_ids, archive_ids):
    print("\n" + "=" * 60)
    print("Phase 6: 验证 OCR 结果")
    print("=" * 60)

    for archive_type, task_id in task_ids.items():
        archive_id = archive_ids.get(archive_type)

        # 获取任务详情（含子任务）
        r = api_get(f"{OCR_API}/tasks/{task_id}")
        if r.status_code != 200:
            T.record(f"获取任务详情 [{archive_type}]", False, f"status={r.status_code}")
            continue

        task_data = r.json()
        if isinstance(task_data, dict) and "data" in task_data:
            task_data = task_data["data"]

        subtasks = task_data.get("subtasks", [])
        if not subtasks:
            T.record(f"子任务为空 [{archive_type}]", False, "无子任务数据")
            continue

        T.record(f"子任务数量 [{archive_type}]", True, f"count={len(subtasks)}")

        # 检查每个子任务的结果
        has_completed = False
        for st in subtasks:
            st_id = st.get("id")
            st_status = st.get("status")

            if st_status.upper() not in ("COMPLETED",):
                T.record(
                    f"子任务状态 [{archive_type}][{st_id}]",
                    False,
                    f"status={st_status}, error={st.get('error_message', '')}",
                )
                continue

            has_completed = True
            T.record(
                f"子任务状态 [{archive_type}][{st_id}]",
                True,
                f"status={st_status}",
            )

        if not has_completed:
            T.record(f"子任务全部未完成 [{archive_type}]", False, f"subtasks={len(subtasks)}")


# ============================================================
# Phase 7: 验证审阅工作台
# ============================================================
def phase7_verify_review_workbench():
    print("\n" + "=" * 60)
    print("Phase 7: 验证审阅工作台")
    print("=" * 60)

    # 获取审阅选项
    r = api_get(f"{OCR_API}/review-workbench/options")
    if r.status_code == 200:
        data = r.json()
        if isinstance(data, dict) and "data" in data:
            data = data["data"]
        T.record("审阅选项 API", True, f"keys={list(data.keys()) if isinstance(data, dict) else 'list'}")
    else:
        T.record("审阅选项 API", False, f"status={r.status_code}")

    # 获取审阅列表
    r = api_get(f"{OCR_API}/review-workbench/businesses", params={"page": 1, "page_size": 5})
    if r.status_code == 200:
        data = r.json()
        if isinstance(data, dict) and "data" in data:
            items = data["data"]
        else:
            items = data if isinstance(data, list) else []
        total = len(items) if isinstance(items, list) else 0
        T.record("审阅列表 API", True, f"items={total}")
    else:
        T.record("审阅列表 API", False, f"status={r.status_code}")


# ============================================================
# Phase 8: 验证 field_value_result 和角色映射
# ============================================================
def phase8_verify_field_features():
    print("\n" + "=" * 60)
    print("Phase 8: 验证字段特性 (field_value_result / 角色映射)")
    print("=" * 60)

    # 先获取审阅列表，拿到 result_id
    r = api_get(f"{OCR_API}/review-workbench/businesses", params={"page": 1, "page_size": 1})
    if r.status_code != 200:
        T.record("查询审阅列表", False, f"status={r.status_code}")
        return

    data = r.json()
    if isinstance(data, dict) and "data" in data:
        items = data["data"]
    else:
        items = data if isinstance(data, list) else []

    if not items:
        T.record("审阅数据为空", False, "无数据可验证")
        return

    # 使用详情 API 获取包含 fields 的完整数据
    first = items[0] if isinstance(items, list) else items
    result_id = first.get("result_id")
    if not result_id:
        T.record("获取 result_id", False, "result_id 为空")
        return

    # 调用详情接口（该接口会加载 OcrResultField 含 field_value_result）
    detail_r = api_get(f"{OCR_API}/review-workbench/businesses/{result_id}")
    if detail_r.status_code != 200:
        T.record("查询审阅详情", False, f"status={detail_r.status_code}")
        return

    detail = detail_r.json()
    if isinstance(detail, dict) and "data" in detail:
        detail = detail["data"]
    fields = detail.get("fields", []) if isinstance(detail, dict) else []

    if fields:
        T.record("审阅字段加载", True, f"fields_count={len(fields)}")

        # 检查 field_value_result
        has_fvr = any(f.get("field_value_result") is not None for f in fields)
        fvr_count = sum(1 for f in fields if f.get("field_value_result"))
        T.record(
            "field_value_result 字段存在",
            has_fvr,
            f"{fvr_count}/{len(fields)} 字段已标准化",
        )

        # 展示标准化示例
        fvr_examples = [
            (f.get("field_key"), f.get("field_value"), f.get("field_value_result"))
            for f in fields
            if f.get("field_value_result") and f.get("field_value") != f.get("field_value_result")
        ][:3]
        if fvr_examples:
            for fk, fv, fvr in fvr_examples:
                T.record(f"标准化示例: {fk}", True, f"{fv} → {fvr}")
    else:
        T.record("字段数据为空", False, f"result_id={result_id}")


# ============================================================
# Main
# ============================================================
def main():
    print("=" * 60)
    print("BDC-AIOP OCR 端到端测试")
    print(f"档案文件目录: {FILE_DIR}")
    print(f"档案类型: {list(ARCHIVE_TYPE_FILES.keys())}")
    print("=" * 60)

    # Phase 1: 基础设施检查
    phase1_infrastructure()

    # Phase 2: 创建档案
    batch_id, archive_ids = phase2_create_archives()
    if not archive_ids:
        print("\n档案创建失败，无法继续测试")
        T.summary()
        return False

    # Phase 3: 模板验证
    template_ids = phase3_verify_templates(archive_ids)

    # Phase 4: 提交任务
    task_ids = phase4_submit_tasks(archive_ids, template_ids)

    if task_ids:
        # Phase 5: 等待处理
        phase5_wait_processing(task_ids)

        # Phase 6: 验证结果
        phase6_verify_results(task_ids, archive_ids)
    else:
        print("\n无任务可处理，跳过 Phase 5-6")

    # Phase 7: 审阅工作台
    phase7_verify_review_workbench()

    # Phase 8: 字段特性验证
    phase8_verify_field_features()

    # 总结
    return T.summary()


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
