from __future__ import annotations

import csv
from datetime import date, datetime, time, timezone
from io import BytesIO, StringIO
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile, status
from openpyxl import Workbook, load_workbook
from pydantic import ValidationError
from sqlalchemy import or_, select

from app.api.deps import DBSession, OptionalCurrentLicense
from app.models import LocalLead
from app.schemas.local_lead import (
    LocalLeadCreate,
    LocalLeadImportResult,
    LocalLeadRead,
    LocalLeadStats,
    LocalLeadUpdate,
)
from app.services.crud import delete_record, get_record_or_404, persist_record, update_record


router = APIRouter(prefix="/local-leads", tags=["local-leads"])

EXPORT_COLUMNS = (
    ("客户名称", "lead_nickname"),
    ("联系方式", "contact_details"),
    ("来源", "source_platform"),
    ("跟进状态", "conversion_status"),
    ("负责人", "owner_name"),
    ("下次跟进时间", "next_follow_up_at"),
    ("最近沟通", "message_content"),
    ("备注", "notes"),
)

HEADER_ALIASES = {
    "客户名称": "lead_nickname",
    "客户名": "lead_nickname",
    "姓名": "lead_nickname",
    "lead_nickname": "lead_nickname",
    "name": "lead_nickname",
    "联系方式": "contact_details",
    "联系信息": "contact_details",
    "contact": "contact_details",
    "contact_details": "contact_details",
    "来源": "source_platform",
    "source": "source_platform",
    "source_platform": "source_platform",
    "跟进状态": "conversion_status",
    "状态": "conversion_status",
    "status": "conversion_status",
    "conversion_status": "conversion_status",
    "负责人": "owner_name",
    "owner": "owner_name",
    "owner_name": "owner_name",
    "下次跟进时间": "next_follow_up_at",
    "下次跟进": "next_follow_up_at",
    "next_follow_up_at": "next_follow_up_at",
    "最近沟通": "message_content",
    "沟通记录": "message_content",
    "message": "message_content",
    "message_content": "message_content",
    "备注": "notes",
    "notes": "notes",
}

STATUS_ALIASES = {
    "新线索": "new",
    "待联系": "new",
    "new": "new",
    "已联系": "contacted",
    "contacted": "contacted",
    "跟进中": "following_up",
    "following_up": "following_up",
    "follow_up": "following_up",
    "已成交": "won",
    "won": "won",
    "已放弃": "lost",
    "lost": "lost",
}


def _scoped_statement(current_license):
    statement = select(LocalLead)
    if current_license:
        statement = statement.where(LocalLead.license_id == current_license.id)
    return statement


def _serialize_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ", timespec="minutes")
    return str(value)


def _parse_datetime(value: Any) -> datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time.min)
    normalized = str(value).strip().replace("/", "-")
    if not normalized:
        return None
    try:
        return datetime.fromisoformat(normalized.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("下次跟进时间格式应为 YYYY-MM-DD 或 YYYY-MM-DD HH:MM") from exc


def _normalize_import_row(raw_row: dict[str, Any]) -> LocalLeadCreate:
    normalized: dict[str, Any] = {}
    for raw_header, value in raw_row.items():
        header = str(raw_header or "").strip()
        field_name = HEADER_ALIASES.get(header, HEADER_ALIASES.get(header.lower()))
        if field_name:
            normalized[field_name] = value.strip() if isinstance(value, str) else value

    normalized["lead_nickname"] = str(normalized.get("lead_nickname") or "").strip()
    if not normalized["lead_nickname"]:
        raise ValueError("客户名称不能为空")
    normalized["source_platform"] = str(normalized.get("source_platform") or "manual").strip() or "manual"
    normalized["message_content"] = str(normalized.get("message_content") or "").strip()
    normalized["conversion_status"] = STATUS_ALIASES.get(
        str(normalized.get("conversion_status") or "new").strip().lower(),
        str(normalized.get("conversion_status") or "new").strip(),
    )
    normalized["next_follow_up_at"] = _parse_datetime(normalized.get("next_follow_up_at"))
    normalized["is_followed"] = normalized["conversion_status"] not in {"new", "lost"}
    return LocalLeadCreate.model_validate(normalized)


def _read_csv_rows(content: bytes) -> list[dict[str, Any]]:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("gb18030")
    return list(csv.DictReader(StringIO(text)))


def _read_xlsx_rows(content: bytes) -> list[dict[str, Any]]:
    workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    worksheet = workbook.active
    values = worksheet.iter_rows(values_only=True)
    headers = [str(value or "").strip() for value in next(values, ())]
    return [dict(zip(headers, row, strict=False)) for row in values if any(value not in (None, "") for value in row)]


@router.get("", response_model=list[LocalLeadRead])
def list_local_leads(
    db: DBSession,
    current_license: OptionalCurrentLicense,
    skip: int = 0,
    limit: int = Query(default=100, ge=1, le=500),
    q: str | None = None,
    account_id: int | None = None,
    conversion_status: str | None = None,
    owner_name: str | None = None,
):
    statement = _scoped_statement(current_license)
    if account_id is not None:
        statement = statement.where(LocalLead.account_id == account_id)
    if conversion_status:
        statement = statement.where(LocalLead.conversion_status == conversion_status)
    if owner_name:
        statement = statement.where(LocalLead.owner_name == owner_name)
    if q and q.strip():
        keyword = f"%{q.strip()}%"
        statement = statement.where(
            or_(
                LocalLead.lead_nickname.ilike(keyword),
                LocalLead.contact_details.ilike(keyword),
                LocalLead.message_content.ilike(keyword),
                LocalLead.notes.ilike(keyword),
            )
        )
    statement = statement.order_by(LocalLead.updated_at.desc(), LocalLead.id.desc()).offset(skip).limit(limit)
    return list(db.scalars(statement))


@router.get("/stats", response_model=LocalLeadStats)
def get_local_lead_stats(db: DBSession, current_license: OptionalCurrentLicense):
    leads = list(db.scalars(_scoped_statement(current_license)))
    now = datetime.now(timezone.utc)

    def is_overdue(lead: LocalLead) -> bool:
        if lead.next_follow_up_at is None or lead.conversion_status in {"won", "lost"}:
            return False
        value = lead.next_follow_up_at
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value < now

    return LocalLeadStats(
        total=len(leads),
        new=sum(lead.conversion_status == "new" for lead in leads),
        following_up=sum(lead.conversion_status in {"contacted", "following_up"} for lead in leads),
        won=sum(lead.conversion_status == "won" for lead in leads),
        overdue=sum(is_overdue(lead) for lead in leads),
    )


@router.post("/import", response_model=LocalLeadImportResult)
async def import_local_leads(
    db: DBSession,
    current_license: OptionalCurrentLicense,
    file: UploadFile = File(...),
):
    extension = Path(file.filename or "").suffix.lower()
    if extension not in {".csv", ".xlsx"}:
        raise HTTPException(status_code=400, detail="仅支持 CSV 或 XLSX 文件")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件不能超过 10 MB")

    try:
        rows = _read_csv_rows(content) if extension == ".csv" else _read_xlsx_rows(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"无法读取文件：{exc}") from exc

    result = LocalLeadImportResult()
    valid_payloads: list[LocalLeadCreate] = []
    for index, row in enumerate(rows, start=2):
        try:
            valid_payloads.append(_normalize_import_row(row))
        except (ValueError, ValidationError) as exc:
            result.skipped += 1
            result.errors.append(f"第 {index} 行：{exc}")
    for payload in valid_payloads:
        db.add(
            LocalLead(
                license_id=current_license.id if current_license else None,
                **payload.model_dump(),
            )
        )
    db.commit()
    result.imported = len(valid_payloads)
    return result


@router.get("/export")
def export_local_leads(
    db: DBSession,
    current_license: OptionalCurrentLicense,
    format: str = Query(default="xlsx", pattern="^(csv|xlsx)$"),
):
    leads = list(
        db.scalars(_scoped_statement(current_license).order_by(LocalLead.updated_at.desc(), LocalLead.id.desc()))
    )
    if format == "csv":
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow([label for label, _ in EXPORT_COLUMNS])
        for lead in leads:
            writer.writerow([_serialize_cell(getattr(lead, field)) for _, field in EXPORT_COLUMNS])
        content = "\ufeff" + output.getvalue()
        return Response(
            content=content.encode("utf-8"),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="lead-tracker-export.csv"'},
        )

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "客户线索"
    worksheet.append([label for label, _ in EXPORT_COLUMNS])
    for lead in leads:
        worksheet.append([_serialize_cell(getattr(lead, field)) for _, field in EXPORT_COLUMNS])
    output = BytesIO()
    workbook.save(output)
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="lead-tracker-export.xlsx"'},
    )


@router.post("", response_model=LocalLeadRead, status_code=status.HTTP_201_CREATED)
def create_local_lead(payload: LocalLeadCreate, db: DBSession, current_license: OptionalCurrentLicense):
    return persist_record(
        db,
        LocalLead(
            license_id=current_license.id if current_license else None,
            **payload.model_dump(),
        ),
    )


@router.get("/{lead_id}", response_model=LocalLeadRead)
def get_local_lead(lead_id: int, db: DBSession, current_license: OptionalCurrentLicense):
    return get_record_or_404(
        db,
        LocalLead,
        lead_id,
        license_id=current_license.id if current_license else None,
    )


@router.patch("/{lead_id}", response_model=LocalLeadRead)
def patch_local_lead(lead_id: int, payload: LocalLeadUpdate, db: DBSession, current_license: OptionalCurrentLicense):
    lead = get_record_or_404(
        db,
        LocalLead,
        lead_id,
        license_id=current_license.id if current_license else None,
    )
    return update_record(db, lead, payload.model_dump(exclude_unset=True))


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_local_lead(lead_id: int, db: DBSession, current_license: OptionalCurrentLicense):
    delete_record(
        db,
        get_record_or_404(
            db,
            LocalLead,
            lead_id,
            license_id=current_license.id if current_license else None,
        ),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
