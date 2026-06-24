BASE_URL = "https://safe-prevent-trello-clone-api-dev.onrender.com"
TOOL_PATH = "/tools/trello_clone_agent_friendly_xml"

PYTHON_CLIENT = """import requests

TRELLO_TOOL_URL = "https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml"


def call_trello_xml(xml_body: str) -> str:
    response = requests.post(
        TRELLO_TOOL_URL,
        json={"body": xml_body},
        timeout=60,
    )
    response.raise_for_status()
    return response.text
"""

ACTION_EXAMPLES = {
    "health": "<action>health</action>",
    "create_project": (
        "<action>create_project</action>\n"
        "<name>My Project</name>\n"
        "<description>Optional description</description>"
    ),
    "create_board": (
        "<action>create_board</action>\n"
        "<project_id>PROJECT_ID_HERE</project_id>\n"
        "<name>Backlog</name>"
    ),
    "create_task": (
        "<action>create_task</action>\n"
        "<board_id>BOARD_ID_HERE</board_id>\n"
        "<title>Ship MVP</title>\n"
        "<description>Smallest useful version</description>\n"
        "<priority>3</priority>"
    ),
    "add_todo": (
        "<action>add_todo</action>\n"
        "<task_id>TASK_ID_HERE</task_id>\n"
        "<title>Verify deploy</title>"
    ),
    "delete_task": (
        "<action>delete_task</action>\n"
        "<task_id>TASK_ID_HERE</task_id>\n"
        "<confirm_delete>true</confirm_delete>"
    ),
}

REQUIRED_FIELDS = {
    "create_project": ["name"],
    "create_board": ["project_id", "name"],
    "create_task": ["board_id", "title"],
    "get_project": ["project_id"],
    "get_board": ["board_id"],
    "get_task": ["task_id"],
    "add_todo": ["task_id", "title"],
    "update_todo": ["task_id", "todo_id"],
    "delete_project": ["project_id", "confirm_delete=true"],
    "delete_board": ["board_id", "confirm_delete=true"],
    "delete_task": ["task_id", "confirm_delete=true"],
    "delete_todo": ["task_id", "todo_id", "confirm_delete=true"],
}
