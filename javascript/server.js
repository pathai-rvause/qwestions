// Task Management API Challenge - Starter Code (Hono.js)

import { Hono } from "hono";
import { serve } from "@hono/node-server";

const app = new Hono();
const port = 3000;

// In-memory storage for tasks (no database needed for this exercise)
let tasks = [
  {
    id: "1",
    title: "Sample task",
    description: "This is a sample task",
    completed: false,
    createdAt: new Date().toISOString(),
  },
];
let nextId = 2;

// GET /tasks - Return all tasks
app.get("/tasks", (c) => {
  return c.json({ tasks: tasks, count: tasks.length });
});

// POST /tasks - Create a new task
// Expected body: { title: string, description?: string }
// Should validate that title is provided
app.post("/tasks", async (c) => {
  try {
    const body = await c.req.json();

    if (!body.title || !body.title.trim()) {
      return c.json({ error: "Title is required" }, 400);
    }

    const newTask = {
      id: String(nextId++),
      title: body.title.trim(),
      description: body.description ? body.description.trim() : "",
      completed: false,
      createdAt: new Date().toISOString(),
    };

    tasks.push(newTask);
    return c.json({ message: "Task created", task: newTask }, 201);
  } catch (error) {
    return c.json({ error: "Invalid JSON" }, 400);
  }
});

// PUT /tasks/:id - Update an existing task
// Should be able to update title, description, and completed status
app.put("/tasks/:id", async (c) => {
  try {
    const id = c.req.param("id");
    const body = await c.req.json();

    const taskIndex = tasks.findIndex((task) => task.id === id);
    if (taskIndex === -1) {
      return c.json({ error: "Task not found" }, 404);
    }

    const task = tasks[taskIndex];

    if (body.title !== undefined) {
      if (!body.title.trim()) {
        return c.json({ error: "Title cannot be empty" }, 400);
      }
      task.title = body.title.trim();
    }

    if (body.description !== undefined) {
      task.description = body.description.trim();
    }

    if (body.completed !== undefined) {
      task.completed = Boolean(body.completed);
    }

    return c.json({ message: "Task updated", task });
  } catch (error) {
    return c.json({ error: "Invalid JSON" }, 400);
  }
});

// 404 handler for undefined routes
app.notFound((c) => {
  return c.json({ error: "Endpoint not found" }, 404);
});

// Error handling
app.onError((err, c) => {
  console.error(err);
  return c.json({ error: "Something went wrong!" }, 500);
});

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(`Task API server running on port ${port}`);
  serve({
    fetch: app.fetch,
    port,
  });
}

export default app;
