from typing import Any

from fastapi import HTTPException

from app.constants import APP_NAME, SCHEMA_VERSION
from app.time import utc_now


def base_record(record_type: str) -> dict[str, Any]:
    stamp = utc_now()
    return {
        "workspace_id": "local",
        "app": APP_NAME,
        "record_type": record_type,
        "schema_version": SCHEMA_VERSION,
        "created_at": stamp,
        "updated_at": stamp,
    }


def update_record(data: dict[str, Any]) -> dict[str, Any]:
    clean = {key: value for key, value in data.items() if value is not None}
    if not clean:
        raise HTTPException(status_code=400, detail="No fields to update")
    clean["updated_at"] = utc_now()
    return clean


def require_app(record: dict[str, Any], record_type: str) -> dict[str, Any]:
    if record.get("app") != APP_NAME or record.get("record_type") != record_type:
        raise HTTPException(status_code=404, detail="Record not found")
    return record
