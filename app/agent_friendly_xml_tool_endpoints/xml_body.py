from xml.etree import ElementTree as ET


def parse_xml_child_tags(body: str) -> tuple[dict[str, str] | None, dict | None]:
    try:
        root = ET.fromstring(f"<root>{body or ''}</root>")
    except ET.ParseError as exc:
        return None, error("invalid_xml", str(exc))

    data = {}
    for child in root:
        if list(child):
            return None, error("invalid_xml", f"Nested tag not allowed: {child.tag}")
        data[child.tag.strip()] = (child.text or "").strip()
    return data, None


def error(code: str, message: str) -> dict:
    return {"ok": False, "error_code": code, "body": message}
