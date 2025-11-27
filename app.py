# app.py - Main Flask application
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app)  # Allow your Replit frontend to connect

# Simple file-based storage (we'll upgrade to database later)
TASKS_FILE = 'tasks.json'

def load_tasks():
    """Load tasks from JSON file"""
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    """Save tasks to JSON file"""
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Loop Backend is running!"})

# Get all tasks
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = load_tasks()
    return jsonify({"tasks": tasks, "count": len(tasks)})

# Create a new task
@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.json
    tasks = load_tasks()
    
    # Generate new task ID
    task_id = max([t['id'] for t in tasks], default=0) + 1
    
    new_task = {
        "id": task_id,
        "title": data.get("title"),
        "description": data.get("description"),
        "payment": float(data.get("payment", 0)),
        "poster": data.get("poster"),
        "posterEmail": data.get("posterEmail"),
        "status": "open",
        "acceptedBy": None,
        "createdAt": datetime.now().isoformat(),
        "completedAt": None
    }
    
    tasks.append(new_task)
    save_tasks(tasks)
    
    return jsonify({"message": "Task created successfully!", "task": new_task}), 201

# Get a specific task
@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    tasks = load_tasks()
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if task:
        return jsonify({"task": task})
    return jsonify({"error": "Task not found"}), 404

# Accept/claim a task
@app.route('/api/tasks/<int:task_id>/accept', methods=['POST'])
def accept_task(task_id):
    data = request.json
    tasks = load_tasks()
    
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({"error": "Task not found"}), 404
    
    if task['status'] != 'open':
        return jsonify({"error": "Task is not available"}), 400
    
    task['status'] = 'in_progress'
    task['acceptedBy'] = data.get("acceptedBy")
    task['acceptedByEmail'] = data.get("acceptedByEmail")
    
    save_tasks(tasks)
    
    return jsonify({"message": "Task accepted!", "task": task})

# Mark task as completed
@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    tasks = load_tasks()
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({"error": "Task not found"}), 404
    
    if task['status'] != 'in_progress':
        return jsonify({"error": "Task must be in progress"}), 400
    
    task['status'] = 'completed'
    task['completedAt'] = datetime.now().isoformat()
    
    save_tasks(tasks)
    
    return jsonify({"message": "Task marked as completed!", "task": task})

# Delete a task (poster only)
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    tasks = load_tasks()
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({"error": "Task not found"}), 404
    
    tasks = [t for t in tasks if t['id'] != task_id]
    save_tasks(tasks)
    
    return jsonify({"message": "Task deleted successfully!"})

if __name__ == '__main__':
    # Use PORT environment variable (Render provides this)
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
