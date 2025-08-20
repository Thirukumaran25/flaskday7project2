from flask import Flask, request
from flask_restful import Resource, Api, abort

app = Flask(__name__)
api = Api(app)

# In-memory task store
tasks = {}
current_id = 1

def get_task_or_404(task_id):
    if task_id not in tasks:
        abort(404, message=f"Task {task_id} not found")
    return tasks[task_id]

# /tasks
class TaskList(Resource):
    def get(self):
        return list(tasks.values()), 200

    def post(self):
        global current_id
        data = request.get_json()
        if not data or not data.get("title"):
            abort(400, message="Task title is required")

        task = {
            "id": current_id,
            "title": data["title"],
            "status": False  # default status is not done
        }
        tasks[current_id] = task
        current_id += 1
        return task, 201

# /tasks/<id>
class Task(Resource):
    def put(self, id):
        task = get_task_or_404(id)
        data = request.get_json()

        # Update title if provided
        if "title" in data:
            task["title"] = data["title"]

        # Toggle status if requested
        if "status" in data:
            if isinstance(data["status"], bool):
                task["status"] = data["status"]
            else:
                abort(400, message="Status must be boolean")

        return task, 200

    def delete(self, id):
        task = get_task_or_404(id)
        del tasks[id]
        return {"message": f"Task {id} deleted"}, 200


api.add_resource(TaskList, "/tasks")
api.add_resource(Task, "/tasks/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)
