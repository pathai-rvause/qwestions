# Test suite for Task Management API
# Run with: pytest test_api.py -v

import threading
import time

import pytest
import requests
from server import app

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="module")
def server():
    """Start the Flask server in a separate thread for testing"""

    def run_server():
        app.run(host="localhost", port=5000, debug=False, use_reloader=False)

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    # Wait for server to start
    time.sleep(1)

    # Verify server is running
    for _ in range(10):
        try:
            requests.get(f"{BASE_URL}/tasks", timeout=1)
            break
        except requests.exceptions.RequestException:
            time.sleep(0.5)
    else:
        pytest.fail("Server failed to start")

    yield
    # Server will be cleaned up automatically due to daemon thread


def make_request(path, method="GET", json_data=None, headers=None):
    """Helper function to make HTTP requests"""
    if headers is None:
        headers = {"Content-Type": "application/json"}

    url = f"{BASE_URL}{path}"

    if method == "GET":
        response = requests.get(url, headers=headers)
    elif method == "POST":
        response = requests.post(url, json=json_data, headers=headers)
    elif method == "PUT":
        response = requests.put(url, json=json_data, headers=headers)
    elif method == "DELETE":
        response = requests.delete(url, headers=headers)
    else:
        raise ValueError(f"Unsupported HTTP method: {method}")

    try:
        data = response.json()
    except ValueError:
        data = response.text

    return {"status_code": response.status_code, "data": data}


class TestGetTasks:
    """Test GET /tasks endpoint"""

    def test_get_all_tasks_success(self, server):
        """Should return all tasks with count"""
        response = make_request("/tasks")

        assert response["status_code"] == 200
        assert "tasks" in response["data"]
        assert "count" in response["data"]
        assert isinstance(response["data"]["tasks"], list)
        assert isinstance(response["data"]["count"], int)

    def test_get_tasks_returns_sample_task(self, server):
        """Should return the initial sample task"""
        response = make_request("/tasks")

        assert response["status_code"] == 200
        tasks = response["data"]["tasks"]

        # Find the sample task
        sample_task = next((task for task in tasks if task["id"] == "1"), None)
        assert sample_task is not None
        assert sample_task["title"] == "Sample task"
        assert sample_task["completed"] is False
        assert "created_at" in sample_task


class TestCreateTasks:
    """Test POST /tasks endpoint"""

    def test_create_task_success(self, server):
        """Should create a new task successfully"""
        new_task = {"title": "Test task", "description": "This is a test task"}

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 201
        assert "message" in response["data"]
        assert "task" in response["data"]

        task = response["data"]["task"]
        assert task["title"] == "Test task"
        assert task["description"] == "This is a test task"
        assert task["completed"] is False
        assert "id" in task
        assert "created_at" in task

    def test_create_task_minimal_data(self, server):
        """Should create task with only title"""
        new_task = {"title": "Minimal task"}

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 201
        task = response["data"]["task"]
        assert task["title"] == "Minimal task"
        assert task["description"] == ""
        assert task["completed"] is False

    def test_create_task_missing_title(self, server):
        """Should fail when title is missing"""
        new_task = {"description": "Task without title"}

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 400
        assert "error" in response["data"]

    def test_create_task_empty_title(self, server):
        """Should fail when title is empty"""
        new_task = {"title": "   ", "description": "Empty title"}

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 400
        assert "error" in response["data"]

    def test_create_task_no_json_data(self, server):
        """Should fail when no JSON data provided"""
        response = make_request("/tasks", method="POST", json_data=None)

        assert response["status_code"] == 400
        assert "error" in response["data"]

    def test_create_task_invalid_json(self, server):
        """Should fail with malformed JSON"""
        url = f"{BASE_URL}/tasks"
        response = requests.post(
            url, data="invalid json", headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 400
        data = response.json()
        assert "error" in data

    def test_create_task_trims_whitespace(self, server):
        """Should trim whitespace from title and description"""
        new_task = {
            "title": "  Trimmed Task  ",
            "description": "  Trimmed Description  ",
        }

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 201
        task = response["data"]["task"]
        assert task["title"] == "Trimmed Task"
        assert task["description"] == "Trimmed Description"


class TestUpdateTasks:
    """Test PUT /tasks/<task_id> endpoint"""

    @pytest.fixture
    def test_task(self, server):
        """Create a task for testing updates"""
        new_task = {"title": "Task for updating", "description": "Original description"}
        response = make_request("/tasks", method="POST", json_data=new_task)
        return response["data"]["task"]["id"]

    def test_update_task_title(self, server, test_task):
        """Should update task title"""
        update_data = {"title": "Updated title"}

        response = make_request(
            f"/tasks/{test_task}", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 200
        assert "message" in response["data"]
        assert response["data"]["task"]["title"] == "Updated title"
        assert response["data"]["task"]["description"] == "Original description"

    def test_update_task_description(self, server, test_task):
        """Should update task description"""
        update_data = {"description": "Updated description"}

        response = make_request(
            f"/tasks/{test_task}", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 200
        assert response["data"]["task"]["description"] == "Updated description"

    def test_update_task_completed_status(self, server, test_task):
        """Should update completion status"""
        update_data = {"completed": True}

        response = make_request(
            f"/tasks/{test_task}", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 200
        assert response["data"]["task"]["completed"] is True

    def test_update_multiple_fields(self, server, test_task):
        """Should update multiple fields at once"""
        update_data = {
            "title": "Fully updated task",
            "description": "Fully updated description",
            "completed": False,
        }

        response = make_request(
            f"/tasks/{test_task}", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 200
        task = response["data"]["task"]
        assert task["title"] == "Fully updated task"
        assert task["description"] == "Fully updated description"
        assert task["completed"] is False

    def test_update_task_empty_title_fails(self, server, test_task):
        """Should fail when updating with empty title"""
        update_data = {"title": "   "}

        response = make_request(
            f"/tasks/{test_task}", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 400
        assert "error" in response["data"]

    def test_update_nonexistent_task(self, server):
        """Should fail when task not found"""
        update_data = {"title": "Updated"}

        response = make_request(
            "/tasks/nonexistent", method="PUT", json_data=update_data
        )

        assert response["status_code"] == 404
        assert "error" in response["data"]

    def test_update_task_no_json_data(self, server, test_task):
        """Should fail when no JSON data provided"""
        response = make_request(f"/tasks/{test_task}", method="PUT", json_data=None)

        assert response["status_code"] == 400
        assert "error" in response["data"]

    def test_update_task_invalid_json(self, server, test_task):
        """Should fail with malformed JSON"""
        url = f"{BASE_URL}/tasks/{test_task}"
        response = requests.put(
            url, data="invalid json", headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 400
        data = response.json()
        assert "error" in data

    def test_update_task_boolean_conversion(self, server, test_task):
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
            response = make_request(
                f"/tasks/{test_task}", method="PUT", json_data=update_data
            )

            assert response["status_code"] == 200
            assert response["data"]["task"]["completed"] is expected


class TestErrorHandling:
    """Test error handling"""

    def test_unknown_endpoint_404(self, server):
        """Should return 404 for unknown endpoints"""
        response = make_request("/unknown")

        assert response["status_code"] == 404

    def test_unsupported_method_405(self, server):
        """Should return 405 for unsupported methods"""
        # Flask automatically handles method not allowed
        response = make_request("/tasks", method="DELETE")

        assert response["status_code"] == 405


class TestIntegration:
    """Integration tests for full workflows"""

    def test_full_crud_workflow(self, server):
        """Should complete full CRUD workflow"""
        # 1. Get initial tasks
        response = make_request("/tasks")
        initial_count = response["data"]["count"]

        # 2. Create new task
        new_task = {"title": "CRUD Test Task", "description": "Testing full workflow"}
        response = make_request("/tasks", method="POST", json_data=new_task)
        assert response["status_code"] == 201
        new_task_id = response["data"]["task"]["id"]

        # 3. Verify task was created
        response = make_request("/tasks")
        assert response["data"]["count"] == initial_count + 1

        # 4. Update the task
        update_data = {"completed": True, "title": "CRUD Test Task - Completed"}
        response = make_request(
            f"/tasks/{new_task_id}", method="PUT", json_data=update_data
        )
        assert response["status_code"] == 200
        assert response["data"]["task"]["completed"] is True
        assert response["data"]["task"]["title"] == "CRUD Test Task - Completed"

        # 5. Verify the update persisted
        response = make_request("/tasks")
        tasks = response["data"]["tasks"]
        updated_task = next((task for task in tasks if task["id"] == new_task_id), None)

        assert updated_task is not None
        assert updated_task["completed"] is True
        assert updated_task["title"] == "CRUD Test Task - Completed"
        assert updated_task["description"] == "Testing full workflow"

    def test_concurrent_task_creation(self, server):
        """Should handle multiple task creation requests"""
        import threading

        results = []

        def create_task(i):
            new_task = {"title": f"Concurrent Task {i}"}
            response = make_request("/tasks", method="POST", json_data=new_task)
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
            assert result["status_code"] == 201
            assert "task" in result["data"]

        # Verify all tasks have unique IDs
        task_ids = [result["data"]["task"]["id"] for result in results]
        assert len(set(task_ids)) == 5  # All IDs should be unique


class TestValidation:
    """Test input validation edge cases"""

    def test_extremely_long_title(self, server):
        """Should handle very long titles (basic test - no length limit implemented)"""
        long_title = "x" * 1000
        new_task = {"title": long_title}

        response = make_request("/tasks", method="POST", json_data=new_task)

        assert response["status_code"] == 201
        assert response["data"]["task"]["title"] == long_title

    def test_special_characters_in_task_data(self, server):
        """Should handle special characters in task data"""
        special_task = {
            "title": "Task with special chars: !@#$%^&*()",
            "description": "Unicode test: 🚀 émojis and àccénts",
        }

        response = make_request("/tasks", method="POST", json_data=special_task)

        assert response["status_code"] == 201
        task = response["data"]["task"]
        assert task["title"] == "Task with special chars: !@#$%^&*()"
        assert task["description"] == "Unicode test: 🚀 émojis and àccénts"

    def test_null_values_handling(self, server):
        """Should handle null values appropriately"""
        # Create a task first
        new_task = {"title": "Test task"}
        response = make_request("/tasks", method="POST", json_data=new_task)
        task_id = response["data"]["task"]["id"]

        # Try updating with null values
        update_data = {"title": None, "description": None, "completed": None}

        response = make_request(
            f"/tasks/{task_id}", method="PUT", json_data=update_data
        )

        # Based on the implementation, None values should be handled
        # The exact behavior depends on how the server processes None values
        assert response["status_code"] in [200, 400]  # Either works or fails gracefully
