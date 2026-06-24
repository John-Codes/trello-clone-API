from xml.sax.saxutils import escape


def xml_result(data: dict) -> str:
    return "<trello_clone_result>\n" + nodes(data) + "</trello_clone_result>"


def ok(body) -> dict:
    return {"ok": True, "body": body}


def error(code: str, message: str) -> dict:
    return {"ok": False, "error_code": code, "body": message}


def status_error(status_code: int, message) -> dict:
    return {"ok": False, "status_code": status_code, "body": message}


def nodes(data) -> str:
    if isinstance(data, dict):
        return "".join(tag(key, value) for key, value in data.items())
    return tag("body", data)


def tag(key: str, value) -> str:
    if isinstance(value, dict):
        return f"  <{key}>\n{nodes(value)}  </{key}>\n"
    if isinstance(value, list):
        inner = "".join(tag("item", item) for item in value)
        return f"  <{key}>\n{inner}  </{key}>\n"
    text = "true" if value is True else "false" if value is False else value
    return f"  <{key}>{'' if text is None else escape(str(text))}</{key}>\n"
