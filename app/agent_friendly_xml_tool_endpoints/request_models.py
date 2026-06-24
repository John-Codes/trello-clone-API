from pydantic import BaseModel


class AgentFriendlyXmlToolCall(BaseModel):
    body: str = ""
