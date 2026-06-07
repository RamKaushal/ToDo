import pytest
import subprocess
import time
import os
import signal
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def server():
    """Start the FastAPI server for E2E tests."""
    # Remove existing test db
    db_path = os.path.join(os.path.dirname(__file__), "..", "todos.db")
    if os.path.exists(db_path):
        os.remove(db_path)

    proc = subprocess.Popen(
        ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=os.path.join(os.path.dirname(__file__), ".."),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=os.setsid,
    )
    time.sleep(2)
    yield proc
    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    proc.wait()


@pytest.fixture()
def page(server):
    """Create a Playwright browser page."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        pg = context.new_page()
        pg.goto(BASE_URL)
        yield pg
        browser.close()


def test_page_loads(page):
    """Test that the Todo App page loads."""
    assert page.title() or page.locator("h1").text_content() == "Todo App"


def test_add_task(page):
    """Test adding a new task."""
    page.fill('[data-testid="task-input"]', "Buy milk")
    page.click('[data-testid="add-btn"]')
    page.wait_for_selector("text=Buy milk")
    assert page.locator("text=Buy milk").is_visible()


def test_complete_task(page):
    """Test marking a task as complete."""
    # Add a task first
    page.fill('[data-testid="task-input"]', "Exercise")
    page.click('[data-testid="add-btn"]')
    page.wait_for_selector("text=Exercise")

    # Check the checkbox
    checkbox = page.locator('input[type="checkbox"]').first
    checkbox.click()
    page.wait_for_timeout(500)

    # Verify it has the completed class
    todo_item = page.locator(".todo-item").first
    assert "completed" in todo_item.get_attribute("class")


def test_delete_task(page):
    """Test deleting a task."""
    # Add a task
    page.fill('[data-testid="task-input"]', "Temporary task")
    page.click('[data-testid="add-btn"]')
    page.wait_for_selector("text=Temporary task")

    # Count tasks before delete
    count_before = page.locator(".todo-item").count()

    # Delete the last one (the one we just added)
    page.locator(".delete-btn").last.click()

    # Wait for item count to decrease
    page.wait_for_function(f"document.querySelectorAll('.todo-item').length < {count_before}")

    # Verify count decreased
    assert page.locator(".todo-item").count() == count_before - 1
