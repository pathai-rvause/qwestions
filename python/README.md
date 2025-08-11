# Python API Challenge - 5-Minute Setup

## Quick Start (5 minutes)

### 1. Create Virtual Environment (1 minute)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Verify activation (optional)
which python  # Should show path with 'venv'
```

### 2. Install Dependencies (1 minute)
```bash
pip install -r requirements.txt
```

### 3. Run Tests (1 minute)
```bash
pytest test_api.py -v
```
✅ All tests should pass - you now have a working API!

### 4. Start the Server (1 minute)
```bash
python server.py
```
Server runs at: http://localhost:5000

### 5. Test the API (1 minute)
```bash
# Get all tasks
curl http://localhost:5000/tasks

# Create a task
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"My first task","description":"Testing the API"}'

# Update a task (replace "1" with actual task ID)
curl -X PUT http://localhost:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

### 6. Start Coding! (Remaining time)
✅ **Ready to code!** You now have a working base implementation.

---

## What You Have

### Working API Endpoints:
- `GET /tasks` - Returns all tasks
- `POST /tasks` - Creates a new task
- `PUT /tasks/<id>` - Updates an existing task

### Features Included:
- ✅ Basic working implementations
- ✅ Input validation with helper functions
- ✅ Comprehensive error handling
- ✅ Complete test suite with pytest
- ✅ Proper HTTP status codes
- ✅ Custom error handlers

---

## Challenge Instructions

**Time:** 45 minutes

**Your Task:** Enhance and improve the existing API. Some ideas:
- Add more sophisticated validation
- Implement DELETE endpoint
- Add filtering/search capabilities
- Improve error messages and logging
- Add task categories or tags
- Implement task priorities
- Add due dates with validation
- Add pagination for large task lists

**Requirements:**
1. Keep all tests passing
2. Use proper HTTP status codes
3. Handle edge cases gracefully
4. Write clean, readable code with docstrings
5. Follow Python/Flask best practices

---

## Available Commands

**Note:** Make sure your virtual environment is activated before running these commands!

```bash
# Start the server
python server.py

# Run tests
pytest test_api.py            # Run all tests
pytest test_api.py -v         # Run tests with verbose output
pytest test_api.py -s         # Run tests with print output
pytest test_api.py::TestClass # Run specific test class

# Virtual environment management
source venv/bin/activate      # Activate (macOS/Linux)
venv\Scripts\activate         # Activate (Windows)
deactivate                    # Deactivate virtual environment
```

---

## Testing

The test suite covers:
- All endpoint functionality
- Input validation and edge cases
- Error handling scenarios
- Integration workflows
- Concurrent request handling
- Special characters and Unicode

Tests run independently of the server - they start their own test server using threading.

---

## Tech Stack

- **Framework:** Flask (lightweight, flexible web framework)
- **Testing:** pytest (powerful testing framework)
- **HTTP Client:** requests (for testing)
- **UUID:** Built-in Python module for unique IDs
- **DateTime:** Built-in Python module for timestamps

---

## Tips for Success

1. **Start simple** - the basic implementation works!
2. **Run tests frequently** - `pytest test_api.py -v`
3. **Use docstrings** - document your functions
4. **Think about edge cases** - what inputs could break things?
5. **Focus on user experience** - clear error messages
6. **Use Flask patterns** - error handlers, blueprints, etc.
7. **Ask questions** - we're here to help!

---

## Common Python/Flask Patterns

```python
# Validation helper
def validate_input(data, required_fields):
    errors = []
    for field in required_fields:
        if not data.get(field):
            errors.append(f"{field} is required")
    return errors

# Error handling
@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request"}), 400

# Route with validation
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    # ... rest of implementation
```

---

## Debugging Tips

- Use `print()` statements for debugging
- Check `request.get_json()` returns expected data
- Verify JSON is valid with online validators
- Use `curl -v` for detailed HTTP information
- Check Flask debug mode is enabled for detailed errors

---

## Virtual Environment Guide

### Why Use Virtual Environments?
- **Isolation**: Keeps project dependencies separate from system Python
- **Consistency**: Ensures everyone has the same package versions
- **Clean**: Prevents conflicts between different projects
- **Best Practice**: Standard in professional Python development

### Commands Reference:
```bash
# Create new virtual environment
python -m venv venv

# Activate (must do this each time you open a new terminal)
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Check if activated (should show venv path)
which python             # macOS/Linux
where python             # Windows

# Install packages (only after activation)
pip install -r requirements.txt

# Deactivate when done
deactivate
```

### Troubleshooting:
- **Command not found:** Make sure Python 3 is installed
- **Permission errors:** Don't use `sudo` with virtual environments
- **Wrong Python version:** Check `python --version` after activation
- **Packages not found:** Ensure virtual environment is activated before `pip install`

---

## Need Help?

- Check existing tests to understand expected behavior
- Look at the basic solution for reference patterns
- Review Flask documentation: https://flask.palletsprojects.com/
- Ask the interviewer questions - we want you to succeed!

**Good luck! 🐍**
