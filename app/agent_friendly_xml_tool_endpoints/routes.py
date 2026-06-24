from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from app.agent_friendly_xml_tool_endpoints.install_instructions import install_instructions
from app.agent_friendly_xml_tool_endpoints.request_models import AgentFriendlyXmlToolCall
from app.agent_friendly_xml_tool_endpoints.run_action import run_trello_clone_agent_friendly_xml
from app.agent_friendly_xml_tool_endpoints.tool_catalog import TOOL_NAME, tool_catalog


router = APIRouter(tags=["agent-friendly XML tools"])


@router.get("/tools")
async def list_agent_friendly_xml_tools():
    return {"tools": [tool_catalog()]}


@router.get(f"/tools/{TOOL_NAME}")
async def show_trello_clone_agent_friendly_xml_tool():
    return tool_catalog()


@router.get(f"/tools/{TOOL_NAME}/install")
async def show_trello_clone_agent_friendly_xml_install():
    return install_instructions()


@router.post(f"/tools/{TOOL_NAME}", response_class=PlainTextResponse)
async def run_trello_clone_agent_friendly_xml_tool(item: AgentFriendlyXmlToolCall):
    return await run_trello_clone_agent_friendly_xml(item.body)
