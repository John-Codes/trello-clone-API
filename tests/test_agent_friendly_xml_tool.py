import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app


class AgentFriendlyXmlToolTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def post_tool(self, body):
        return self.client.post(
            "/tools/trello_clone_agent_friendly_xml",
            json={"body": body},
        )

    def test_openapi_has_agent_friendly_xml_paths(self):
        paths = app.openapi()["paths"]

        self.assertIn("/tools", paths)
        self.assertIn("/tools/trello_clone_agent_friendly_xml", paths)
        self.assertIn("/tools/trello_clone_agent_friendly_xml/install", paths)

    def test_install_contract_is_agent_ready(self):
        response = self.client.get("/tools/trello_clone_agent_friendly_xml/install")
        body = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["request_contract"]["method"], "POST")
        self.assertIn("body", body["request_contract"]["body"])
        self.assertIn("create_task", body["examples"])
        self.assertIn("board_id", body["required_fields_by_action"]["create_task"])
        self.assertIn("call_trello_xml", body["llm_side_python_client"])

    def test_invalid_xml_returns_xml_error(self):
        response = self.post_tool("<action>health")

        self.assertEqual(response.status_code, 200)
        self.assertIn("<ok>false</ok>", response.text)
        self.assertIn("<error_code>invalid_xml</error_code>", response.text)

    def test_create_task_uses_existing_service_payload(self):
        body = """
        <action>create_task</action>
        <board_id>board1</board_id>
        <title>Ship XML tool</title>
        <priority>3</priority>
        <agent_model_name>local-model</agent_model_name>
        """

        with patch("app.services.tasks.create", AsyncMock()) as create:
            create.return_value = {"id": "task1", "title": "Ship XML tool"}
            response = self.post_tool(body)
            payload = create.await_args.args[0]

        self.assertIn("<ok>true</ok>", response.text)
        self.assertEqual(payload.board_id, "board1")
        self.assertEqual(payload.title, "Ship XML tool")
        self.assertEqual(payload.priority, 3)
        self.assertEqual(payload.agent_model_name, "local-model")

    def test_delete_project_requires_confirm_delete(self):
        body = "<action>delete_project</action><project_id>project1</project_id>"

        with patch("app.services.projects.delete", AsyncMock()) as delete:
            response = self.post_tool(body)

        delete.assert_not_called()
        self.assertIn("<ok>false</ok>", response.text)
        self.assertIn("confirm_delete", response.text)


if __name__ == "__main__":
    unittest.main()
