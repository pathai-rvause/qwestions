# JavaScript API Challenge - 5-Minute Setup

## Quick Start (5 minutes)

### 1. Install Dependencies (1 minute)
```bash
npm install
```

### 2. Run Tests (1 minute)
```bash
npm test
```
✅ All tests should pass - you now have a working API!

### 3. Start the Server (1 minute)
```bash
npm start
```
Server runs at: http://localhost:3000

### 4. Test the API (1 minute)
```bash
# Get all tasks
curl http://localhost:3000/tasks

# Create a task
curl -X POST http://localhost:3000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"My first task","description":"Testing the API"}'

# Update a task (replace "1" with actual task ID)
curl -X PUT http://localhost:3000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

### 5. Start Coding! (1 minute)
✅ **Ready to code!** You now have a working base implementation.

---

## What You Have

### Working API Endpoints:
- `GET /tasks` - Returns all tasks
- `POST /tasks` - Creates a new task
- `PUT /tasks/:id` - Updates an existing task

### Features Included:
- ✅ Basic working implementations
- ✅ Input validation
- ✅ Error handling
- ✅ Comprehensive test suite
- ✅ Proper HTTP status codes

---

## Challenge Instructions

**Time:** 45 minutes

**Your Task:** Enhance and improve the existing API. Some ideas:
- Add more robust validation
- Implement DELETE endpoint
- Add filtering/search capabilities
- Improve error messages
- Add request logging
- Implement task priorities
- Add due dates

**Requirements:**
1. Keep all tests passing
2. Use proper HTTP status codes
3. Handle edge cases gracefully
4. Write clean, readable code

---

## Available Commands

```bash
npm start          # Start the server
npm run dev        # Start with file watching
npm test           # Run all tests
npm run test:watch # Run tests with file watching
```

---

## Testing

The test suite covers:
- All endpoint functionality
- Input validation
- Error handling
- Edge cases
- Integration workflows

Run tests independently of the server - they start their own test server.

---

## Tech Stack

- **Framework:** Hono.js (modern, fast web framework)
- **Runtime:** Node.js (ES modules)
- **Testing:** Node.js built-in test runner
- **UUID:** For unique task IDs

---

## Tips for Success

1. **Start simple** - the basic implementation works!
2. **Run tests frequently** - they'll guide your development
3. **Think about edge cases** - what could go wrong?
4. **Focus on user experience** - clear error messages matter
5. **Ask questions** - we're here to help!

---

## Need Help?

- Check existing tests to understand expected behavior
- Look at the basic solution for reference patterns
- Ask the interviewer questions - we want you to succeed!
- Use `console.log()` for debugging

**Good luck! 🚀**
