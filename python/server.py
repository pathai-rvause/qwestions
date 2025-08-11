# Task Management API Challenge - Starter Code
# Complete the implementation of the /tasks endpoint

import uuid
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory storage for tasks (no database needed for this exercise)
tasks = [
    {
        "id": "1",
        "title": "Sample task",
        "description": "This is a sample task",
        "completed": False,
        "created_at": datetime.now().isoformat(),
    }
]


# GET /tasks - Return all tasks
@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify({"tasks": tasks, "count": len(tasks)}), 200


# POST /tasks - Create a new task
# Expected body: { "title": string, "description"?: string }
# Should validate that title is provided
@app.route("/tasks", methods=["POST"])
def create_task():
    try:
        data = request.get_json()

        if not data or not data.get("title") or not data["title"].strip():
            return jsonify({"error": "Title is required"}), 400

        new_task = {
            "id": str(uuid.uuid4()),
            "title": data["title"].strip(),
            "description": data.get("description", "").strip(),
            "completed": False,
            "created_at": datetime.now().isoformat(),
        }

        tasks.append(new_task)
        return jsonify({"message": "Task created", "task": new_task}), 201

    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400


# PUT /tasks/<task_id> - Update an existing task
# Should be able to update title, description, and completed status
@app.route("/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        # Find task by ID
        task = next((task for task in tasks if task["id"] == task_id), None)
        if not task:
            return jsonify({"error": "Task not found"}), 404

        # Update fields if provided
        if "title" in data:
            if not data["title"] or not data["title"].strip():
                return jsonify({"error": "Title cannot be empty"}), 400
            task["title"] = data["title"].strip()

        if "description" in data:
            task["description"] = data["description"].strip()

        if "completed" in data:
            task["completed"] = bool(data["completed"])

        return jsonify({"message": "Task updated", "task": task}), 200

    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400


# Error handling (optional but recommended)
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Task not found"}), 404


@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request"}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
