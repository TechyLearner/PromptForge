"""Integration tests for Prompt API endpoints."""

import json


class TestPromptEndpoints:
    def test_list_prompts_empty(self, client):
        resp = client.get("/api/prompts")
        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_create_prompt(self, client):
        resp = client.post("/api/prompts", json={
            "title": "API Test Prompt",
            "description": "Created via API",
            "template": "Hello {{name}}!",
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["title"] == "API Test Prompt"
        assert data["current_version"] == 1
        assert "name" in data["variables"]

    def test_create_prompt_validation(self, client):
        resp = client.post("/api/prompts", json={
            "description": "Missing title and template",
        })
        assert resp.status_code == 400

    def test_get_prompt(self, client):
        # Create first
        create_resp = client.post("/api/prompts", json={
            "title": "Get Test",
            "template": "{{var}}",
        })
        prompt_id = create_resp.get_json()["id"]

        resp = client.get(f"/api/prompts/{prompt_id}")
        assert resp.status_code == 200
        assert resp.get_json()["title"] == "Get Test"

    def test_get_prompt_not_found(self, client):
        resp = client.get("/api/prompts/9999")
        assert resp.status_code == 404

    def test_update_prompt_creates_version(self, client):
        # Create
        create_resp = client.post("/api/prompts", json={
            "title": "Version Test",
            "template": "v1 template",
        })
        prompt_id = create_resp.get_json()["id"]

        # Update template
        resp = client.put(f"/api/prompts/{prompt_id}", json={
            "template": "v2 template {{new_var}}",
            "change_note": "Added new variable",
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["current_version"] == 2
        assert "new_var" in data["variables"]

    def test_delete_prompt(self, client):
        create_resp = client.post("/api/prompts", json={
            "title": "Delete Me",
            "template": "goodbye",
        })
        prompt_id = create_resp.get_json()["id"]

        resp = client.delete(f"/api/prompts/{prompt_id}")
        assert resp.status_code == 204

        resp = client.get(f"/api/prompts/{prompt_id}")
        assert resp.status_code == 404

    def test_render_prompt(self, client):
        create_resp = client.post("/api/prompts", json={
            "title": "Render Test",
            "template": "Hello {{name}}, you are {{age}} years old!",
        })
        prompt_id = create_resp.get_json()["id"]

        resp = client.post(f"/api/prompts/{prompt_id}/render", json={
            "variables": {"name": "Alice", "age": "30"},
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["rendered"] == "Hello Alice, you are 30 years old!"

    def test_render_missing_variables(self, client):
        create_resp = client.post("/api/prompts", json={
            "title": "Render Fail",
            "template": "Hello {{name}} from {{place}}!",
        })
        prompt_id = create_resp.get_json()["id"]

        resp = client.post(f"/api/prompts/{prompt_id}/render", json={
            "variables": {"name": "Alice"},  # missing 'place'
        })
        assert resp.status_code == 400

    def test_get_versions(self, client):
        create_resp = client.post("/api/prompts", json={
            "title": "Versions Test",
            "template": "v1",
        })
        prompt_id = create_resp.get_json()["id"]

        # Create v2
        client.put(f"/api/prompts/{prompt_id}", json={"template": "v2"})

        resp = client.get(f"/api/prompts/{prompt_id}/versions")
        assert resp.status_code == 200
        versions = resp.get_json()
        assert len(versions) == 2

    def test_search_prompts(self, client):
        client.post("/api/prompts", json={
            "title": "Marketing Email",
            "template": "{{content}}",
        })
        client.post("/api/prompts", json={
            "title": "Code Review",
            "template": "{{code}}",
        })

        resp = client.get("/api/prompts?search=market")
        data = resp.get_json()
        assert len(data) == 1
        assert data[0]["title"] == "Marketing Email"

    def test_stats_endpoint(self, client):
        resp = client.get("/api/prompts/stats")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "total_prompts" in data
        assert "total_versions" in data


class TestCollectionEndpoints:
    def test_create_collection(self, client):
        resp = client.post("/api/collections", json={
            "name": "Test Collection",
            "description": "A test",
        })
        assert resp.status_code == 201
        assert resp.get_json()["name"] == "Test Collection"

    def test_list_collections(self, client):
        client.post("/api/collections", json={"name": "Col 1"})
        client.post("/api/collections", json={"name": "Col 2"})

        resp = client.get("/api/collections")
        assert resp.status_code == 200
        assert len(resp.get_json()) == 2

    def test_update_collection(self, client):
        create_resp = client.post("/api/collections", json={"name": "Old Name"})
        col_id = create_resp.get_json()["id"]

        resp = client.put(f"/api/collections/{col_id}", json={"name": "New Name"})
        assert resp.status_code == 200
        assert resp.get_json()["name"] == "New Name"

    def test_delete_collection(self, client):
        create_resp = client.post("/api/collections", json={"name": "Delete Me"})
        col_id = create_resp.get_json()["id"]

        resp = client.delete(f"/api/collections/{col_id}")
        assert resp.status_code == 204


class TestTagEndpoints:
    def test_create_tag(self, client):
        resp = client.post("/api/tags", json={"name": "python", "color": "#3b82f6"})
        assert resp.status_code == 201
        assert resp.get_json()["name"] == "python"

    def test_duplicate_tag_rejected(self, client):
        client.post("/api/tags", json={"name": "dupe"})
        resp = client.post("/api/tags", json={"name": "dupe"})
        assert resp.status_code == 409

    def test_list_tags(self, client):
        client.post("/api/tags", json={"name": "tag1"})
        client.post("/api/tags", json={"name": "tag2"})

        resp = client.get("/api/tags")
        assert resp.status_code == 200
        assert len(resp.get_json()) == 2

    def test_delete_tag(self, client):
        create_resp = client.post("/api/tags", json={"name": "delete-me"})
        tag_id = create_resp.get_json()["id"]

        resp = client.delete(f"/api/tags/{tag_id}")
        assert resp.status_code == 204


class TestHealthEndpoint:
    def test_health_check(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "healthy"
