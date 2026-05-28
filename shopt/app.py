import json
import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8080
DB_FILE = os.path.join(os.path.dirname(__file__), "todos.json")

# Default todos if the JSON file doesn't exist
DEFAULT_TODOS = [
    {"id": 1, "text": "Buy groceries (milk, eggs, bread, fruits)", "completed": False, "priority": "high"},
    {"id": 2, "text": "Clean the kitchen and living room", "completed": False, "priority": "high"},
    {"id": 3, "text": "Prepare presentation slides for the team meeting", "completed": False, "priority": "high"},
    {"id": 4, "text": "Reply to pending emails", "completed": False, "priority": "medium"},
    {"id": 5, "text": "Schedule dentist appointment", "completed": False, "priority": "medium"},
    {"id": 6, "text": "Go for a run / workout (30 mins)", "completed": False, "priority": "medium"},
    {"id": 7, "text": "Read a chapter of the new book", "completed": False, "priority": "low"},
    {"id": 8, "text": "Organize workspace/desk", "completed": False, "priority": "low"},
    {"id": 9, "text": "Plan weekend activities", "completed": False, "priority": "low"}
]

def load_todos():
    if not os.path.exists(DB_FILE):
        save_todos(DEFAULT_TODOS)
        return DEFAULT_TODOS
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_TODOS

def save_todos(todos):
    with open(DB_FILE, "w") as f:
        json.dump(todos, f, indent=4)

class TodoRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            index_path = os.path.join(os.path.dirname(__file__), "index.html")
            with open(index_path, "r", encoding="utf-8") as f:
                self.wfile.write(f.read().encode("utf-8"))
        elif self.path == "/api/todos":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            todos = load_todos()
            self.wfile.write(json.dumps(todos).encode("utf-8"))
        else:
            self.send_error(404, "File Not Found")

    def do_POST(self):
        if self.path == "/api/todos":
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                todos = load_todos()
                new_id = max([t["id"] for t in todos], default=0) + 1
                new_todo = {
                    "id": new_id,
                    "text": data.get("text", "").strip(),
                    "completed": False,
                    "priority": data.get("priority", "medium")
                }
                if new_todo["text"]:
                    todos.append(new_todo)
                    save_todos(todos)
                    self.send_response(201)
                    self.send_header("Content-type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(new_todo).encode("utf-8"))
                else:
                    self.send_error(400, "Text is required")
            except Exception as e:
                self.send_error(500, str(e))
        else:
            self.send_error(404)

    def do_PUT(self):
        match = re.match(r"^/api/todos/(\d+)$", self.path)
        if match:
            todo_id = int(match.group(1))
            content_length = int(self.headers.get('Content-Length', 0))
            put_data = self.rfile.read(content_length)
            try:
                data = json.loads(put_data.decode('utf-8'))
                todos = load_todos()
                for t in todos:
                    if t["id"] == todo_id:
                        if "completed" in data:
                            t["completed"] = bool(data["completed"])
                        if "text" in data:
                            t["text"] = data["text"].strip()
                        if "priority" in data:
                            t["priority"] = data["priority"]
                        save_todos(todos)
                        self.send_response(200)
                        self.send_header("Content-type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps(t).encode("utf-8"))
                        return
                self.send_error(404, "Todo not found")
            except Exception as e:
                self.send_error(500, str(e))
        else:
            self.send_error(404)

    def do_DELETE(self):
        match = re.match(r"^/api/todos/(\d+)$", self.path)
        if match:
            todo_id = int(match.group(1))
            try:
                todos = load_todos()
                filtered_todos = [t for t in todos if t["id"] != todo_id]
                if len(filtered_todos) < len(todos):
                    save_todos(filtered_todos)
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": True}).encode("utf-8"))
                else:
                    self.send_error(404, "Todo not found")
            except Exception as e:
                self.send_error(500, str(e))
        else:
            self.send_error(404)

if __name__ == "__main__":
    print(f"Starting server on http://localhost:{PORT}...")
    server = HTTPServer(("0.0.0.0", PORT), TodoRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
