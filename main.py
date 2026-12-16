from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Study Tasks API")

tasks = {}
next_id = 1


class TaskInput(BaseModel):
    title: str
    description: str = ""
    completed: bool = False


'''POST /tasks — создать задачу.'''
@app.post("/tasks", status_code=201)
def create_task(data: TaskInput):
    global next_id
    task = {"id": next_id, **data.model_dump(), "comments": [], "priority": "обычная"}
    tasks[next_id] = task
    next_id += 1
    return task


'''GET /tasks — получить список.'''
@app.get("/tasks")
def list_tasks():
    return list(tasks.values())


'''GET /tasks/{task_id} — получить задачу.'''
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return tasks[task_id]


'''PUT /tasks/{task_id} — изменить задачу.'''
@app.put("/tasks/{task_id}")
def update_task(task_id: int, data: TaskInput):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    tasks[task_id].update(data.model_dump())
    return tasks[task_id]


'''DELETE /tasks/{task_id} — удалить задачу.'''
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return tasks.pop(task_id)


'''PATCH /tasks/{task_id}/complete — отметить выполненной.'''
@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    tasks[task_id]["completed"] = True
    return tasks[task_id]


'''PATCH /tasks/{task_id}/priority — изменить приоритет.'''
@app.patch("/tasks/{task_id}/priority")
def set_priority(task_id: int, priority: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    tasks[task_id]["priority"] = priority
    return tasks[task_id]


'''POST /tasks/{task_id}/comments — добавить комментарий.'''
@app.post("/tasks/{task_id}/comments")
def add_comment(task_id: int, comment: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    tasks[task_id]["comments"].append(comment)
    return tasks[task_id]


'''GET /tasks/search/{word} — найти по слову в названии.'''
@app.get("/tasks/search/{word}")
def search_tasks(word: str):
    return [
        task for task in tasks.values()
        if word.lower() in task["title"].lower()
    ]


'''GET /stats — получить статистику.'''
@app.get("/stats")
def get_stats():
    all_tasks = list(tasks.values())
    return {
        "total": len(all_tasks),
        "completed": sum(task["completed"] for task in all_tasks),
        "open": sum(not task["completed"] for task in all_tasks),
    }
