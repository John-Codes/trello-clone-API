from app.agent_friendly_xml_tool_endpoints.install_examples import (
    ACTION_EXAMPLES,
    BASE_URL,
    PYTHON_CLIENT,
    REQUIRED_FIELDS,
    TOOL_PATH,
)


INSTALL_MARKDOWN = f"""# Trello Clone Agent-Friendly XML Install

Production URL:

```bash
{BASE_URL}
```

Discover:

```bash
curl -s {BASE_URL}{TOOL_PATH}
curl -s {BASE_URL}{TOOL_PATH}/install
```

Call the tool. Send XML child tags inside JSON field `body`:

```bash
curl -s {BASE_URL}{TOOL_PATH} \
  -H 'Content-Type: application/json' \
  -d '{{"body":"<action>health</action>"}}'
```

Python client:

```python
{PYTHON_CLIENT}
```

Agent rules:
- Use XML child tags only inside `body`.
- Store returned project_id, board_id, task_id, and todo_id.
- Create project first, then board, then task.
- Never delete unless the user asks. Delete actions require confirm_delete true.
- Response is always `<trello_clone_result><ok>true|false</ok>...</trello_clone_result>`.
"""


def install_instructions():
    return {
        "tool": "trello_clone_agent_friendly_xml",
        "base_url": BASE_URL,
        "install_markdown": INSTALL_MARKDOWN,
        "health": "GET /health",
        "catalog": "GET /tools/trello_clone_agent_friendly_xml",
        "execute": "POST /tools/trello_clone_agent_friendly_xml",
        "request_contract": {
            "method": "POST",
            "url": f"{BASE_URL}{TOOL_PATH}",
            "content_type": "application/json",
            "body": {"body": "<action>health</action>"},
            "xml_format": "flat XML child tags, no attributes required",
        },
        "response_contract": {
            "content_type": "text/plain",
            "success": "<trello_clone_result><ok>true</ok><body>...</body></trello_clone_result>",
            "failure": "<trello_clone_result><ok>false</ok><error_code>...</error_code><body>...</body></trello_clone_result>",
        },
        "required_fields_by_action": REQUIRED_FIELDS,
        "examples": ACTION_EXAMPLES,
        "llm_side_python_client": PYTHON_CLIENT,
        "what_agent_host_must_own": [
            "choose when to create projects, boards, tasks, and todos",
            "track active project_id, board_id, task_id, and todo_id",
            "send confirm_delete true only after the user asks to delete",
        ],
        "what_this_api_owns": [
            "REST JSON endpoints",
            "agent-friendly XML tool endpoint",
            "XML action parsing",
            "XML result formatting",
            "project, board, task, and todo persistence",
        ],
    }
