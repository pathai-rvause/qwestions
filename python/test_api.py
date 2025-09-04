# Test suite for Task Management API
# Run with: pytest test_api.py -v

import pytest
from server import app
from datetime import datetime


@pytest.fixture
def app_fixture():
    """Create and configure a test Flask app"""
    app.config.update({
        "TESTING": True,
    })
    yield app


@pytest.fixture(autouse=True)
def reset_tasks():
    """Reset the global tasks list before each test"""
    from server import tasks
    tasks.clear()
    tasks.append({
        "id": "1",
        "title": "Sample task",
        "description": "This is a sample task",
        "completed": False,
        "created_at": datetime.now().isoformat(),
    })


@pytest.fixture
def client(app_fixture):
    """Create a test client for the Flask app"""
    return app_fixture.test_client()


class TestGetTasks:
    """Test GET /tasks endpoint"""

    def test_get_all_tasks_success(self, client):
        """Should return all tasks with count"""
        response = client.get("/tasks")

        assert response.status_code == 200
        data = response.get_json()
        assert "tasks" in data
        assert "count" in data
        assert isinstance(data["tasks"], list)
        assert isinstance(data["count"], int)

    def test_get_tasks_returns_sample_task(self, client):
        """Should return the initial sample task"""
        response = client.get("/tasks")

        assert response.status_code == 200
        data = response.get_json()
        tasks = data["tasks"]

        # Find the sample task
        sample_task = next((task for task in tasks if task["id"] == "1"), None)
        assert sample_task is not None
        assert sample_task["title"] == "Sample task"
        assert sample_task["completed"] is False
        assert "created_at" in sample_task


class TestCreateTasks:
    """Test POST /tasks endpoint"""

    def test_create_task_success(self, client):
        """Should create a new task successfully"""
        new_task = {"title": "Test task", "description": "This is a test task"}

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 201
        data = response.get_json()
        assert "message" in data
        assert "task" in data

        task = data["task"]
        assert task["title"] == "Test task"
        assert task["description"] == "This is a test task"
        assert task["completed"] is False
        assert "id" in task
        assert "created_at" in task

    def test_create_task_minimal_data(self, client):
        """Should create task with only title"""
        new_task = {"title": "Minimal task"}

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 201
        data = response.get_json()
        task = data["task"]
        assert task["title"] == "Minimal task"
        assert task["description"] == ""
        assert task["completed"] is False

    def test_create_task_missing_title(self, client):
        """Should fail when title is missing"""
        new_task = {"description": "Task without title"}

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_create_task_empty_title(self, client):
        """Should fail when title is empty"""
        new_task = {"title": "   ", "description": "Empty title"}

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_create_task_no_json_data(self, client):
        """Should fail when no JSON data provided"""
        response = client.post("/tasks")

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_create_task_invalid_json(self, client):
        """Should fail with malformed JSON"""
        response = client.post(
            "/tasks", data="invalid json", headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_create_task_trims_whitespace(self, client):
        """Should trim whitespace from title and description"""
        new_task = {
            "title": "  Trimmed Task  ",
            "description": "  Trimmed Description  ",
        }

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 201
        data = response.get_json()
        task = data["task"]
        assert task["title"] == "Trimmed Task"
        assert task["description"] == "Trimmed Description"


class TestUpdateTasks:
    """Test PUT /tasks/<task_id> endpoint"""

    @pytest.fixture
    def test_task(self, client):
        """Create a task for testing updates"""
        new_task = {"title": "Task for updating", "description": "Original description"}
        response = client.post("/tasks", json=new_task)
        data = response.get_json()
        return data["task"]["id"]

    def test_update_task_title(self, client, test_task):
        """Should update task title"""
        update_data = {"title": "Updated title"}

        response = client.put(f"/tasks/{test_task}", json=update_data)

        assert response.status_code == 200
        data = response.get_json()
        assert "message" in data
        assert data["task"]["title"] == "Updated title"
        assert data["task"]["description"] == "Original description"

    def test_update_task_description(self, client, test_task):
        """Should update task description"""
        update_data = {"description": "Updated description"}

        response = client.put(f"/tasks/{test_task}", json=update_data)

        assert response.status_code == 200
        data = response.get_json()
        assert data["task"]["description"] == "Updated description"

    def test_update_task_completed_status(self, client, test_task):
        """Should update completion status"""
        update_data = {"completed": True}

        response = client.put(f"/tasks/{test_task}", json=update_data)

        assert response.status_code == 200
        data = response.get_json()
        assert data["task"]["completed"] is True

    def test_update_multiple_fields(self, client, test_task):
        """Should update multiple fields at once"""
        update_data = {
            "title": "Fully updated task",
            "description": "Fully updated description",
            "completed": False,
        }

        response = client.put(f"/tasks/{test_task}", json=update_data)

        assert response.status_code == 200
        data = response.get_json()
        task = data["task"]
        assert task["title"] == "Fully updated task"
        assert task["description"] == "Fully updated description"
        assert task["completed"] is False

    def test_update_task_empty_title_fails(self, client, test_task):
        """Should fail when updating with empty title"""
        update_data = {"title": "   "}

        response = client.put(f"/tasks/{test_task}", json=update_data)

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_update_nonexistent_task(self, client):
        """Should fail when task not found"""
        update_data = {"title": "Updated"}

        response = client.put("/tasks/nonexistent", json=update_data)

        assert response.status_code == 404
        data = response.get_json()
        assert "error" in data

    def test_update_task_no_json_data(self, client, test_task):
        """Should fail when no JSON data provided"""
        response = client.put(f"/tasks/{test_task}")

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_update_task_invalid_json(self, client, test_task):
        """Should fail with malformed JSON"""
        response = client.put(
            f"/tasks/{test_task}", data="invalid json", headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_update_task_boolean_conversion(self, client, test_task):
        """Should handle boolean conversion for completed field"""
        # Test various truthy/falsy values
        test_cases = [
            (True, True),
            (False, False),
            (1, True),
            (0, False),
            ("true", True),
            ("false", True),  # Non-empty string is truthy
            ("", False),
            (None, False),
        ]

        for test_value, expected in test_cases:
            update_data = {"completed": test_value}
            response = client.put(f"/tasks/{test_task}", json=update_data)

            assert response.status_code == 200
            data = response.get_json()
            assert data["task"]["completed"] is expected


class TestErrorHandling:
    """Test error handling"""

    def test_unknown_endpoint_404(self, client):
        """Should return 404 for unknown endpoints"""
        response = client.get("/unknown")

        assert response.status_code == 404

    def test_unsupported_method_405(self, client):
        """Should return 405 for unsupported methods"""
        # Flask automatically handles method not allowed
        response = client.delete("/tasks")

        assert response.status_code == 405


class TestIntegration:
    """Integration tests for full workflows"""

    def test_full_crud_workflow(self, client):
        """Should complete full CRUD workflow"""
        # 1. Get initial tasks
        response = client.get("/tasks")
        data = response.get_json()
        initial_count = data["count"]

        # 2. Create new task
        new_task = {"title": "CRUD Test Task", "description": "Testing full workflow"}
        response = client.post("/tasks", json=new_task)
        assert response.status_code == 201
        data = response.get_json()
        new_task_id = data["task"]["id"]

        # 3. Verify task was created
        response = client.get("/tasks")
        data = response.get_json()
        assert data["count"] == initial_count + 1

        # 4. Update the task
        update_data = {"completed": True, "title": "CRUD Test Task - Completed"}
        response = client.put(f"/tasks/{new_task_id}", json=update_data)
        assert response.status_code == 200
        data = response.get_json()
        assert data["task"]["completed"] is True
        assert data["task"]["title"] == "CRUD Test Task - Completed"

        # 5. Verify the update persisted
        response = client.get("/tasks")
        data = response.get_json()
        tasks = data["tasks"]
        updated_task = next((task for task in tasks if task["id"] == new_task_id), None)

        assert updated_task is not None
        assert updated_task["completed"] is True
        assert updated_task["title"] == "CRUD Test Task - Completed"
        assert updated_task["description"] == "Testing full workflow"

    def test_concurrent_task_creation(self, client):
        """Should handle multiple task creation requests"""
        import threading

        results = []

        def create_task(i):
            new_task = {"title": f"Concurrent Task {i}"}
            response = client.post("/tasks", json=new_task)
            results.append(response)

        # Create 5 tasks concurrently
        threads = []
        for i in range(5):
            thread = threading.Thread(target=create_task, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify all tasks were created successfully
        assert len(results) == 5
        for result in results:
            assert result.status_code == 201
            data = result.get_json()
            assert "task" in data

        # Verify all tasks have unique IDs
        task_ids = [result.get_json()["task"]["id"] for result in results]
        assert len(set(task_ids)) == 5  # All IDs should be unique


class TestValidation:
    """Test input validation edge cases"""

    def test_extremely_long_title(self, client):
        """Should handle very long titles (basic test - no length limit implemented)"""
        long_title = "x" * 1000
        new_task = {"title": long_title}

        response = client.post("/tasks", json=new_task)

        assert response.status_code == 201
        data = response.get_json()
        assert data["task"]["title"] == long_title

    def test_special_characters_in_task_data(self, client):
        """Should handle special characters in task data"""
        special_task = {
            "title": "Task with special chars: !@#$%^&*()",
            "description": "Unicode test: 🚀 émojis and àccénts",
        }

        response = client.post("/tasks", json=special_task)

        assert response.status_code == 201
        data = response.get_json()
        task = data["task"]
        assert task["title"] == "Task with special chars: !@#$%^&*()"
        assert task["description"] == "Unicode test: 🚀 émojis and àccénts"

    def test_null_values_handling(self, client):
        """Should handle null values appropriately"""
        # Create a task first
        new_task = {"title": "Test task"}
        response = client.post("/tasks", json=new_task)
        data = response.get_json()
        task_id = data["task"]["id"]

        # Try updating with null values
        update_data = {"title": None, "description": None, "completed": None}

        response = client.put(f"/tasks/{task_id}", json=update_data)

        # Based on the implementation, None values should be handled
        # The exact behavior depends on how the server processes None values
        assert response.status_code in [200, 400]  # Either works or fails gracefully
