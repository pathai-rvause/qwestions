// Test suite for Task Management API
// Uses Node.js built-in test runner (Node.js 18+)
// Run with: npm test

import { test, describe, before } from 'node:test'
import assert from 'node:assert'
import app from './server.js'


describe('Task Management API Tests', () => {

  describe('GET /tasks', () => {
    test('should return all tasks with count', async () => {
      const response = await app.request('/tasks', { method: 'GET' })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert(data.tasks)
      assert(typeof data.count === 'number')
      assert(Array.isArray(data.tasks))
    })

    test('should return initial sample task', async () => {
      const response = await app.request('/tasks', { method: 'GET' })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert(data.tasks.length >= 1)
      
      const sampleTask = data.tasks.find(task => task.id === '1')
      assert(sampleTask)
      assert.strictEqual(sampleTask.title, 'Sample task')
      assert.strictEqual(sampleTask.completed, false)
    })
  })

  describe('POST /tasks', () => {
    test('should create a new task successfully', async () => {
      const newTask = {
        title: 'Test task',
        description: 'This is a test task'
      }
      
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 201)
      assert(data.message)
      assert(data.task)
      assert.strictEqual(data.task.title, 'Test task')
      assert.strictEqual(data.task.description, 'This is a test task')
      assert.strictEqual(data.task.completed, false)
      assert(data.task.id)
      assert(data.task.createdAt)
    })

    test('should create task with minimal data (title only)', async () => {
      const newTask = { title: 'Minimal task' }
      
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 201)
      assert.strictEqual(data.task.title, 'Minimal task')
      assert.strictEqual(data.task.description, '')
      assert.strictEqual(data.task.completed, false)
    })

    test('should fail when title is missing', async () => {
      const newTask = { description: 'Task without title' }
      
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 400)
      assert(data.error)
    })

    test('should fail when title is empty string', async () => {
      const newTask = { title: '   ', description: 'Empty title' }
      
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 400)
      assert(data.error)
    })

    test('should fail with invalid JSON', async () => {
      const response = await app.request('/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: 'invalid json'
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 400)
      assert(data.error)
    })

    test('should trim whitespace from title and description', async () => {
      const newTask = {
        title: '  Trimmed Task  ',
        description: '  Trimmed Description  '
      }
      
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 201)
      assert.strictEqual(data.task.title, 'Trimmed Task')
      assert.strictEqual(data.task.description, 'Trimmed Description')
    })
  })

  describe('PUT /tasks/:id', () => {
    let taskId

    before(async () => {
      // Create a task for testing updates
      const response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify({ title: 'Task for updating', description: 'Original description' }),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      taskId = data.task.id
    })

    test('should update task title', async () => {
      const updateData = { title: 'Updated title' }
      
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert(data.message)
      assert.strictEqual(data.task.title, 'Updated title')
      assert.strictEqual(data.task.description, 'Original description') // unchanged
    })

    test('should update task description', async () => {
      const updateData = { description: 'Updated description' }
      
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.description, 'Updated description')
    })

    test('should update completion status', async () => {
      const updateData = { completed: true }
      
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.completed, true)
    })

    test('should update multiple fields at once', async () => {
      const updateData = {
        title: 'Fully updated task',
        description: 'Fully updated description',
        completed: false
      }
      
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.title, 'Fully updated task')
      assert.strictEqual(data.task.description, 'Fully updated description')
      assert.strictEqual(data.task.completed, false)
    })

    test('should fail when updating with empty title', async () => {
      const updateData = { title: '   ' }
      
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 400)
      assert(data.error)
    })

    test('should fail when task not found', async () => {
      const updateData = { title: 'Updated' }
      
      const response = await app.request('/tasks/nonexistent', {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 404)
      assert(data.error)
    })

    test('should fail with invalid JSON', async () => {
      const response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: 'invalid json'
      })
      const data = await response.json()
      
      assert.strictEqual(response.status, 400)
      assert(data.error)
    })

    test('should handle boolean conversion for completed field', async () => {
      // Test truthy values
      let response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: 'true' }),
        headers: { 'Content-Type': 'application/json' }
      })
      let data = await response.json()
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.completed, true)

      // Test falsy values
      response = await app.request(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: 0 }),
        headers: { 'Content-Type': 'application/json' }
      })
      data = await response.json()
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.completed, false)
    })
  })

  describe('Error Handling', () => {
    test('should return 404 for unknown endpoints', async () => {
      const response = await app.request('/unknown', { method: 'GET' })
      const data = await response.json()
      
      assert.strictEqual(response.status, 404)
      assert(data.error)
    })

    test('should return 404 for unsupported methods on /tasks', async () => {
      const response = await app.request('/tasks', { method: 'DELETE' })
      const data = await response.json()
      
      assert.strictEqual(response.status, 404)
      assert(data.error)
    })
  })

  describe('Integration Tests', () => {
    test('should complete full CRUD workflow', async () => {
      // 1. Get initial tasks
      let response = await app.request('/tasks', { method: 'GET' })
      let data = await response.json()
      const initialCount = data.count
      
      // 2. Create new task
      response = await app.request('/tasks', {
        method: 'POST',
        body: JSON.stringify({ title: 'CRUD Test Task', description: 'Testing full workflow' }),
        headers: { 'Content-Type': 'application/json' }
      })
      data = await response.json()
      const newTaskId = data.task.id
      
      // 3. Verify task was created
      response = await app.request('/tasks', { method: 'GET' })
      data = await response.json()
      assert.strictEqual(data.count, initialCount + 1)
      
      // 4. Update the task
      response = await app.request(`/tasks/${newTaskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: true, title: 'CRUD Test Task - Completed' }),
        headers: { 'Content-Type': 'application/json' }
      })
      data = await response.json()
      assert.strictEqual(response.status, 200)
      assert.strictEqual(data.task.completed, true)
      assert.strictEqual(data.task.title, 'CRUD Test Task - Completed')
      
      // 5. Verify the update
      response = await app.request('/tasks', { method: 'GET' })
      data = await response.json()
      const updatedTask = data.tasks.find(task => task.id === newTaskId)
      assert(updatedTask)
      assert.strictEqual(updatedTask.completed, true)
      assert.strictEqual(updatedTask.title, 'CRUD Test Task - Completed')
    })
  })
})