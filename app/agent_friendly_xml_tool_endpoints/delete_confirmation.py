def require_confirm_delete(data: dict) -> None:
    if data.get("confirm_delete", "").lower() != "true":
        raise ValueError("Delete actions require <confirm_delete>true</confirm_delete>")
