from __future__ import annotations

from io import BytesIO

from fastapi import FastAPI
from fastapi.testclient import TestClient
from openpyxl import Workbook

from app.api.router import build_api_router
from app.core.config import Settings


def test_safe_profile_exposes_only_allow_listed_product_routes() -> None:
    app = FastAPI()
    app.include_router(build_api_router(Settings(product_profile="safe_lead_tracker")), prefix="/api")

    with TestClient(app) as safe_client:
        paths = set(safe_client.get("/openapi.json").json()["paths"])

    assert "/api/v1/health" in paths
    assert "/api/v1/local-leads" in paths
    assert "/api/v1/local-leads/import" in paths
    assert "/api/v1/local-leads/export" in paths
    assert not any("warmup" in path for path in paths)
    assert not any("fission" in path for path in paths)
    assert not any("social-accounts" in path for path in paths)
    assert not any("local-tasks" in path for path in paths)
    assert not any("system/monitor" in path for path in paths)


def test_manual_lead_can_be_created_without_platform_account(client) -> None:
    response = client.post(
        "/api/v1/local-leads",
        json={
            "lead_nickname": "测试客户",
            "contact_details": "脱敏联系方式",
            "conversion_status": "following_up",
            "owner_name": "小李",
            "next_follow_up_at": "2026-07-15T10:00:00",
            "message_content": "等待确认需求",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["account_id"] is None
    assert payload["source_platform"] == "manual"
    assert payload["contact_details"] == "脱敏联系方式"

    stats = client.get("/api/v1/local-leads/stats")
    assert stats.status_code == 200
    assert stats.json()["total"] == 1
    assert stats.json()["following_up"] == 1


def test_csv_import_search_and_export(client) -> None:
    content = (
        "客户名称,联系方式,来源,跟进状态,负责人,下次跟进时间,最近沟通,备注\n"
        "客户甲,138****0000,闲鱼,新线索,小王,2026-07-16 09:30,咨询过报价,优先跟进\n"
        ",,Upwork,跟进中,,,,缺少客户名称\n"
    ).encode("utf-8-sig")

    response = client.post(
        "/api/v1/local-leads/import",
        files={"file": ("leads.csv", content, "text/csv")},
    )
    assert response.status_code == 200
    assert response.json()["imported"] == 1
    assert response.json()["skipped"] == 1

    search = client.get("/api/v1/local-leads?q=138")
    assert search.status_code == 200
    assert [lead["lead_nickname"] for lead in search.json()] == ["客户甲"]

    csv_export = client.get("/api/v1/local-leads/export?format=csv")
    assert csv_export.status_code == 200
    assert "客户甲" in csv_export.content.decode("utf-8-sig")

    xlsx_export = client.get("/api/v1/local-leads/export?format=xlsx")
    assert xlsx_export.status_code == 200
    assert xlsx_export.content.startswith(b"PK")


def test_xlsx_import(client) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["客户名称", "来源", "跟进状态", "备注"])
    sheet.append(["客户乙", "Upwork", "已联系", "等待回复"])
    output = BytesIO()
    workbook.save(output)

    response = client.post(
        "/api/v1/local-leads/import",
        files={
            "file": (
                "leads.xlsx",
                output.getvalue(),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["imported"] == 1
    lead = client.get("/api/v1/local-leads?q=客户乙").json()[0]
    assert lead["conversion_status"] == "contacted"
    assert lead["notes"] == "等待回复"
