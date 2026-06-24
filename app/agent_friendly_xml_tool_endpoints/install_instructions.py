INSTALL_MARKDOWN = """# Trello Clone Agent-Friendly XML Install

Run the API:

```bash
cd "/home/aisurvivor/trello clone API"
.venv/bin/python main.py
```

Agent hosts can discover and call the XML tool:

```bash
curl -s http://127.0.0.1:8003/tools/trello_clone_agent_friendly_xml
curl -s http://127.0.0.1:8003/tools/trello_clone_agent_friendly_xml/install
```

POST XML child tags in a JSON body:

```bash
curl -s http://127.0.0.1:8003/tools/trello_clone_agent_friendly_xml \
  -H 'Content-Type: application/json' \
  -d '{"body":"<action>health</action>"}'
```
"""


def install_instructions():
    return {
        "tool": "trello_clone_agent_friendly_xml",
        "install_markdown": INSTALL_MARKDOWN,
        "health": "GET /health",
        "catalog": "GET /tools/trello_clone_agent_friendly_xml",
        "execute": "POST /tools/trello_clone_agent_friendly_xml",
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
