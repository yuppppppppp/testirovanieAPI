from fastapi.testclient import TestClient
from main import app, tasks

client = TestClient(app)


def setup_function():
    tasks.clear()


def test_create_task():
    response = client.post("/tasks", json={"title": "Лабораторная"})
    assert response.status_code == 201
    assert response.json()["title"] == "Лабораторная"


def test_list_tasks():
    client.post("/tasks", json={"title": "Лабораторная"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_task():
    created = client.post("/tasks", json={"title": "Лабораторная"}).json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_update_task():
    created = client.post("/tasks", json={"title": "Черновик"}).json()
    response = client.put(
        f"/tasks/{created['id']}",
        json={"title": "Готово", "completed": True},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Готово"


def test_delete_task():
    created = client.post("/tasks", json={"title": "Удалить"}).json()
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert created["id"] not in tasks


def test_complete_task():
    created = client.post("/tasks", json={"title": "Сделать"}).json()
    response = client.patch(f"/tasks/{created['id']}/complete")
    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_set_priority():
    created = client.post("/tasks", json={"title": "Сделать"}).json()
    response = client.patch(
        f"/tasks/{created['id']}/priority",
        params={"priority": "высокая"},
    )
    assert response.status_code == 200
    assert response.json()["priority"] == "высокая"


def test_add_comment():
    created = client.post("/tasks", json={"title": "Сделать"}).json()
    response = client.post(
        f"/tasks/{created['id']}/comments",
        params={"comment": "Проверить результат"},
    )
    assert response.status_code == 200
    assert "Проверить результат" in response.json()["comments"]


def test_search_tasks():
    client.post("/tasks", json={"title": "Математика"})
    response = client.get("/tasks/search/матем")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_stats():
    client.post("/tasks", json={"title": "Первая"})
    created = client.post("/tasks", json={"title": "Вторая"}).json()
    client.patch(f"/tasks/{created['id']}/complete")

    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json() == {"total": 2, "completed": 1, "open": 1}