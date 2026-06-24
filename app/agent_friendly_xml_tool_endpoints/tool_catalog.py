from app.agent_friendly_xml_tool_endpoints.install_instructions import install_instructions

TOOL_NAME = "trello_clone_agent_friendly_xml"

ACTION_NAMES = [
    "menu",
    "health",
    "list_projects",
    "create_project",
    "get_project",
    "update_project",
    "delete_project",
    "list_boards",
    "create_board",
    "get_board",
    "update_board",
    "delete_board",
    "list_tasks",
    "create_task",
    "get_task",
    "update_task",
    "delete_task",
    "add_todo",
    "update_todo",
    "delete_todo",
]

MENU = """Trello Clone agent-friendly XML tool

Use XML child tags only. Do not send JSON to this tool.

Health:
<action>health</action>

Create a task:
<action>create_task</action>
<board_id>board id here</board_id>
<title>Task title</title>
<priority>3</priority>

List tasks:
<action>list_tasks</action>
<board_id>board id here</board_id>

Delete actions require:
<confirm_delete>true</confirm_delete>

Actions: menu, health, list_projects, create_project, get_project, update_project,
delete_project, list_boards, create_board, get_board, update_board, delete_board,
list_tasks, create_task, get_task, update_task, delete_task, add_todo,
update_todo, delete_todo.
"""


def tool_catalog():
    install = install_instructions()
    return {
        "name": TOOL_NAME,
        "format": "xml_child_tags",
        "actions": ACTION_NAMES,
        "instructions": MENU,
        "execute": f"/tools/{TOOL_NAME}",
        "install": f"/tools/{TOOL_NAME}/install",
        "what_agent_host_must_own": install["what_agent_host_must_own"],
        "what_this_api_owns": install["what_this_api_owns"],
    }
