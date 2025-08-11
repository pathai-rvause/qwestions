// Test suite for Task Management API
// Uses Node.js built-in test runner (Node.js 18+)
// Run with: npm test

import { test, describe, before, after } from 'node:test'
import assert from 'node:assert'
import app from './server.js'

const BASE_URL = 'http://localhost:3000'
let server

// Helper function to make HTTP requests
async function makeRequest(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    ...options
  })
  
  let data
  try {
    data = await response.json()
  } catch (e) {
    data = await response.text()
  }
  
  return {
    status: response.status,
    data
  }
}

describe('Task Management API Tests', () => {
  before(async () => {
    // Start server for testing
    const { serve } = await import('@hono/node-server')
    server = serve({
      fetch: app.fetch,
      port: 3000
    })
    
    // Wait a moment for server to start
    await new Promise(resolve => setTimeout(resolve, 100))
  })

  after(async () => {
    // Clean up server
    if (server) {
      server.close()
    }
  })

  describe('GET /tasks', () => {
    test('should return all tasks with count', async () => {
      const response = await makeRequest('/tasks', { method: 'GET' })
      
      assert.strictEqual(response.status, 200)
      assert(response.data.tasks)
      assert(typeof response.data.count === 'number')
      assert(Array.isArray(response.data.tasks))
    })

    test('should return initial sample task', async () => {
      const response = await makeRequest('/tasks', { method: 'GET' })
      
      assert.strictEqual(response.status, 200)
      assert(response.data.tasks.length >= 1)
      
      const sampleTask = response.data.tasks.find(task => task.id === '1')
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
      
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask)
      })
      
      assert.strictEqual(response.status, 201)
      assert(response.data.message)
      assert(response.data.task)
      assert.strictEqual(response.data.task.title, 'Test task')
      assert.strictEqual(response.data.task.description, 'This is a test task')
      assert.strictEqual(response.data.task.completed, false)
      assert(response.data.task.id)
      assert(response.data.task.createdAt)
    })

    test('should create task with minimal data (title only)', async () => {
      const newTask = { title: 'Minimal task' }
      
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask)
      })
      
      assert.strictEqual(response.status, 201)
      assert.strictEqual(response.data.task.title, 'Minimal task')
      assert.strictEqual(response.data.task.description, '')
      assert.strictEqual(response.data.task.completed, false)
    })

    test('should fail when title is missing', async () => {
      const newTask = { description: 'Task without title' }
      
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask)
      })
      
      assert.strictEqual(response.status, 400)
      assert(response.data.error)
    })

    test('should fail when title is empty string', async () => {
      const newTask = { title: '   ', description: 'Empty title' }
      
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask)
      })
      
      assert.strictEqual(response.status, 400)
      assert(response.data.error)
    })

    test('should fail with invalid JSON', async () => {
      const response = await fetch(`${BASE_URL}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: 'invalid json'
      })
      
      assert.strictEqual(response.status, 400)
      const data = await response.json()
      assert(data.error)
    })

    test('should trim whitespace from title and description', async () => {
      const newTask = {
        title: '  Trimmed Task  ',
        description: '  Trimmed Description  '
      }
      
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify(newTask)
      })
      
      assert.strictEqual(response.status, 201)
      assert.strictEqual(response.data.task.title, 'Trimmed Task')
      assert.strictEqual(response.data.task.description, 'Trimmed Description')
    })
  })

  describe('PUT /tasks/:id', () => {
    let taskId

    before(async () => {
      // Create a task for testing updates
      const response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify({ title: 'Task for updating', description: 'Original description' })
      })
      taskId = response.data.task.id
    })

    test('should update task title', async () => {
      const updateData = { title: 'Updated title' }
      
      const response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 200)
      assert(response.data.message)
      assert.strictEqual(response.data.task.title, 'Updated title')
      assert.strictEqual(response.data.task.description, 'Original description') // unchanged
    })

    test('should update task description', async () => {
      const updateData = { description: 'Updated description' }
      
      const response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.description, 'Updated description')
    })

    test('should update completion status', async () => {
      const updateData = { completed: true }
      
      const response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.completed, true)
    })

    test('should update multiple fields at once', async () => {
      const updateData = {
        title: 'Fully updated task',
        description: 'Fully updated description',
        completed: false
      }
      
      const response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.title, 'Fully updated task')
      assert.strictEqual(response.data.task.description, 'Fully updated description')
      assert.strictEqual(response.data.task.completed, false)
    })

    test('should fail when updating with empty title', async () => {
      const updateData = { title: '   ' }
      
      const response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 400)
      assert(response.data.error)
    })

    test('should fail when task not found', async () => {
      const updateData = { title: 'Updated' }
      
      const response = await makeRequest('/tasks/nonexistent', {
        method: 'PUT',
        body: JSON.stringify(updateData)
      })
      
      assert.strictEqual(response.status, 404)
      assert(response.data.error)
    })

    test('should fail with invalid JSON', async () => {
      const response = await fetch(`${BASE_URL}/tasks/${taskId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: 'invalid json'
      })
      
      assert.strictEqual(response.status, 400)
      const data = await response.json()
      assert(data.error)
    })

    test('should handle boolean conversion for completed field', async () => {
      // Test truthy values
      let response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: 'true' })
      })
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.completed, true)

      // Test falsy values
      response = await makeRequest(`/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: 0 })
      })
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.completed, false)
    })
  })

  describe('Error Handling', () => {
    test('should return 404 for unknown endpoints', async () => {
      const response = await makeRequest('/unknown', { method: 'GET' })
      
      assert.strictEqual(response.status, 404)
      assert(response.data.error)
    })

    test('should return 404 for unsupported methods on /tasks', async () => {
      const response = await makeRequest('/tasks', { method: 'DELETE' })
      
      assert.strictEqual(response.status, 404)
      assert(response.data.error)
    })
  })

  describe('Integration Tests', () => {
    test('should complete full CRUD workflow', async () => {
      // 1. Get initial tasks
      let response = await makeRequest('/tasks', { method: 'GET' })
      const initialCount = response.data.count
      
      // 2. Create new task
      response = await makeRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify({ title: 'CRUD Test Task', description: 'Testing full workflow' })
      })
      const newTaskId = response.data.task.id
      
      // 3. Verify task was created
      response = await makeRequest('/tasks', { method: 'GET' })
      assert.strictEqual(response.data.count, initialCount + 1)
      
      // 4. Update the task
      response = await makeRequest(`/tasks/${newTaskId}`, {
        method: 'PUT',
        body: JSON.stringify({ completed: true, title: 'CRUD Test Task - Completed' })
      })
      assert.strictEqual(response.status, 200)
      assert.strictEqual(response.data.task.completed, true)
      assert.strictEqual(response.data.task.title, 'CRUD Test Task - Completed')
      
      // 5. Verify the update
      response = await makeRequest('/tasks', { method: 'GET' })
      const updatedTask = response.data.tasks.find(task => task.id === newTaskId)
      assert(updatedTask)
      assert.strictEqual(updatedTask.completed, true)
      assert.strictEqual(updatedTask.title, 'CRUD Test Task - Completed')
    })
  })
})