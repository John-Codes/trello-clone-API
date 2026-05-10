import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from app.constants import APP_NAME, PROJECT_TYPE
from app.schemas.project import ProjectCreate
from app.services import projects


class ContractTests(unittest.TestCase):
    def test_openapi_has_domain_paths(self):
        from app.main import app

        paths = app.openapi()["paths"]

        self.assertIn("/projects", paths)
        self.assertIn("/boards", paths)
        self.assertIn("/tasks", paths)

    def test_project_create_namespaces_record(self):
        payload = ProjectCreate(name="Solo OS")

        async def run():
            with patch.object(projects.store, "create", AsyncMock()) as create:
                create.return_value = {"id": "1", "name": "Solo OS"}
                await projects.create(payload)
                return create.call_args.args[0]

        record = asyncio.run(run())

        self.assertEqual(record["app"], APP_NAME)
        self.assertEqual(record["record_type"], PROJECT_TYPE)
        self.assertEqual(record["schema_version"], 1)


if __name__ == "__main__":
    unittest.main()
