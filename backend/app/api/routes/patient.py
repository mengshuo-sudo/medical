from io import BytesIO
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Query, Request, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from openpyxl import Workbook

from app.core.config import settings
from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_admin, require_doctor_or_admin
from app.core.exceptions import AppException
from app.core.response import success_response
from app.schemas.patient import (
    PatientCreate,
    PatientDetail,
    PatientHistoryCaseCreate,
    PatientHistoryCaseOut,
    PatientHistoryCaseUpdate,
    PatientHistoryFileOut,
    PatientHistoryOut,
    PatientHistoryUpsert,
    PatientOut,
    PatientUpdate,
)
from app.services import patient_archive_service, patient_service
from app.services.permission_service import get_doctor_id_by_user

router = APIRouter(prefix="/patient", tags=["患者管理"])


@router.get("")
def list_patients(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    keyword: str | None = Query(default=None),
    name: str | None = Query(default=None),
    phone: str | None = Query(default=None),
    id_card: str | None = Query(default=None),
):
    doctor_id = get_doctor_id_by_user(db, user)
    total, items = patient_service.list_patients(
        db=db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
        doctor_id=doctor_id,
    )
    data = {
        "total": total,
        "list": [PatientOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.post("")
def create_patient(
    payload: PatientCreate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        patient = patient_service.create_patient(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(data=PatientOut.model_validate(patient).model_dump())


@router.put("/{patient_id}")
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    current_doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        patient = patient_service.update_patient(
            db=db,
            patient_id=patient_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            current_doctor_id=current_doctor_id,
        )
    return success_response(data=PatientOut.model_validate(patient).model_dump())


@router.delete("/{patient_id}")
def delete_patient(
    patient_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        patient_service.delete_patient(
            db=db,
            patient_id=patient_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="删除成功")


@router.post("/history")
def upsert_patient_history(
    payload: PatientHistoryUpsert,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        history = patient_service.upsert_history(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=PatientHistoryOut.model_validate(history).model_dump())


@router.get("/export")
def export_patients(
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
    keyword: str | None = Query(default=None),
    name: str | None = Query(default=None),
    phone: str | None = Query(default=None),
    id_card: str | None = Query(default=None),
):
    doctor_id = get_doctor_id_by_user(db, user)
    items = patient_service.export_patients(
        db=db,
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
        doctor_id=doctor_id,
    )
    wb = Workbook()
    ws = wb.active
    ws.title = "patients"
    ws.append(["ID", "姓名", "年龄", "性别", "身份证号", "手机号", "住址", "责任医生", "责任科室", "创建时间", "更新时间"])
    for item in items:
        ws.append(
            [
                item.id,
                item.name,
                item.age,
                item.gender,
                item.id_card,
                item.phone,
                item.address,
                getattr(item, "responsible_doctor_name", "") or "",
                getattr(item, "responsible_doctor_department", "") or "",
                str(item.create_time),
                str(item.update_time),
            ]
        )
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    headers = {"Content-Disposition": "attachment; filename*=UTF-8''patients.xlsx"}
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )


@router.get("/history-case")
def list_history_cases(
    user: CurrentUser,
    db=Depends(get_db),
    patient_id: int = Query(ge=1),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    keyword: str | None = Query(default=None),
):
    doctor_id = get_doctor_id_by_user(db, user)
    total, items = patient_archive_service.list_history_cases(
        db=db,
        patient_id=patient_id,
        page=page,
        page_size=page_size,
        keyword=keyword,
        doctor_id=doctor_id,
    )
    data = {
        "total": total,
        "list": [PatientHistoryCaseOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.post("/history-case")
def create_history_case(
    payload: PatientHistoryCaseCreate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        item = patient_archive_service.create_history_case(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(data=PatientHistoryCaseOut.model_validate(item).model_dump())


@router.put("/history-case/{case_id}")
def update_history_case(
    case_id: int,
    payload: PatientHistoryCaseUpdate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        item = patient_archive_service.update_history_case(
            db=db,
            case_id=case_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(data=PatientHistoryCaseOut.model_validate(item).model_dump())


@router.delete("/history-case/{case_id}")
def delete_history_case(
    case_id: int,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        patient_archive_service.delete_history_case(
            db=db,
            case_id=case_id,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(msg="删除成功")


@router.get("/history-file")
def list_history_files(
    user: CurrentUser,
    db=Depends(get_db),
    patient_id: int = Query(ge=1),
):
    doctor_id = get_doctor_id_by_user(db, user)
    items = patient_archive_service.list_history_files(db=db, patient_id=patient_id, doctor_id=doctor_id)
    data = [PatientHistoryFileOut.model_validate(item).model_dump() for item in items]
    return success_response(data=data)


@router.post("/history-file")
def upload_history_file(
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
    patient_id: int = Form(ge=1),
    category: str = Form(default=""),
    remark: str = Form(default=""),
    file: UploadFile = File(...),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        item = patient_archive_service.upload_history_file(
            db=db,
            patient_id=patient_id,
            file=file,
            category=category,
            remark=remark,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(data=PatientHistoryFileOut.model_validate(item).model_dump())


@router.get("/history-file/{file_id}/download")
def download_history_file(file_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_id = get_doctor_id_by_user(db, user)
    item = patient_archive_service.get_history_file(db=db, file_id=file_id, doctor_id=doctor_id)
    path = Path(settings.upload_dir) / item.stored_name
    filename = item.original_name
    if not path.exists():
        raise AppException("文件不存在")
    return FileResponse(
        path=path,
        filename=filename,
        media_type=item.content_type or "application/octet-stream",
    )


@router.delete("/history-file/{file_id}")
def delete_history_file(
    file_id: int,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        patient_archive_service.delete_history_file(
            db=db,
            file_id=file_id,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_id,
        )
    return success_response(msg="删除成功")


@router.get("/{patient_id}")
def get_patient(patient_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_id = get_doctor_id_by_user(db, user)
    patient, history = patient_service.get_patient_detail_for_doctor(
        db=db,
        patient_id=patient_id,
        doctor_id=doctor_id,
    )
    detail = PatientDetail(
        patient=PatientOut.model_validate(patient),
        history=PatientHistoryOut.model_validate(history) if history else None,
    )
    return success_response(data=detail.model_dump())
