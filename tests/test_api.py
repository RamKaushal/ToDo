import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_todo():
    response = client.post("/api/todos", json={"title": "Buy groceries"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["completed"] is False
    assert "id" in data


def test_get_todos():
    client.post("/api/todos", json={"title": "Task 1"})
    client.post("/api/todos", json={"title": "Task 2"})
    response = client.get("/api/todos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_single_todo():
    create_resp = client.post("/api/todos", json={"title": "My task"})
    todo_id = create_resp.json()["id"]
    response = client.get(f"/api/todos/{todo_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "My task"


def test_get_todo_not_found():
    response = client.get("/api/todos/999")
    assert response.status_code == 404


def test_update_todo_complete():
    create_resp = client.post("/api/todos", json={"title": "Finish report"})
    todo_id = create_resp.json()["id"]
    response = client.patch(f"/api/todos/{todo_id}", json={"completed": True})
    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_update_todo_title():
    create_resp = client.post("/api/todos", json={"title": "Old title"})
    todo_id = create_resp.json()["id"]
    response = client.patch(f"/api/todos/{todo_id}", json={"title": "New title"})
    assert response.status_code == 200
    assert response.json()["title"] == "New title"


def test_delete_todo():
    create_resp = client.post("/api/todos", json={"title": "Delete me"})
    todo_id = create_resp.json()["id"]
    response = client.delete(f"/api/todos/{todo_id}")
    assert response.status_code == 204
    get_response = client.get(f"/api/todos/{todo_id}")
    assert get_response.status_code == 404


def test_delete_todo_not_found():
    response = client.delete("/api/todos/999")
    assert response.status_code == 404
