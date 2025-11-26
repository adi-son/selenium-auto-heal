import pytest
from framework.api_client import ApiClient
from jsonschema import validate

@pytest.mark.api
class TestApi:
    def setup_class(self):
        self.client = ApiClient()

    def test_get_users(self):
        response = self.client.get("/users?page=2")
        assert response.status_code == 200

        schema = {
            "type": "object",
            "properties": {
                "page": {"type": "number"},
                "per_page": {"type": "number"},
                "total": {"type": "number"},
                "total_pages": {"type": "number"},
                "data": {"type": "array"}
            },
            "required": ["page", "per_page", "total", "total_pages", "data"]
        }

        validate(instance=response.json(), schema=schema)
